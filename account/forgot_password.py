from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import permissions, status
from .serializers import (
    ForgotPasswordSerializer, 
    ResetPasswordSerializer, 
    VerificationForgotPasswordCodeSerializer, 
    )
from .models import CustomUser, ForgotPasswordCode
from .services.utils import (
    check_code, 
    check_reset_token, 
    generate_code, 
    generate_token, 
    set_code, 
    is_expired, 
    check_max_tentative
    )
from django.utils import timezone
from .tasks import send_code_forgot_password
from django.db import transaction
from django.contrib.auth.hashers import make_password








class ForgotPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].lower()  # type: ignore

        user = CustomUser.objects.filter(email__iexact=email).first()
        if user:
            code = generate_code()
            code_hash = set_code(code)
            ForgotPasswordCode.objects.update_or_create(
                user=user,
                defaults={
                    "code_hash": code_hash,
                    "attempts": 0,
                    "used_at": None,
                    "reset_token_hash": None,
                    "created_at": timezone.now(),
                }
            )
            send_code_forgot_password.delay(user.pk, code) # type: ignore
        return Response({"message": "Si un compte existe, un code a été envoyé."}, status=status.HTTP_200_OK)
    

class VerifyCodeForgotPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = VerificationForgotPasswordCodeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].lower() # type: ignore
        code = serializer.validated_data["code"] # type: ignore
        
        user = CustomUser.objects.filter(email__iexact=email).first()
        if not user:
            return Response({"error": "code invalide ou code expirer"}, status=status.HTTP_400_BAD_REQUEST)
        with transaction.atomic():
            obj = get_object_or_404(
            ForgotPasswordCode, 
            user=user
        )
            is_valid, status_verified = check_code(
            code, 
            obj.code_hash,
            obj.created_at, 
            obj.attempts
            )
            if is_valid:
                raw_token = generate_token()
                token_hash = set_code(raw_token)
                obj.reset_token_hash = token_hash
                obj.save(update_fields=["reset_token_hash"])
                return Response(
                    {"message": "code otp valide", 
                    "reset_token": raw_token
                    }, 
                    status=status.HTTP_200_OK
                    )
            obj.attempts += 1
            obj.save(update_fields=["attempts"])
            return Response({"error": "Code invalide ou code expirer"},status=status.HTTP_400_BAD_REQUEST ) 
 

class ResetPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"] # type: ignore
        reset_token = serializer.validated_data["reset_token"] # type: ignore
        password = serializer.validated_data["password"] # type: ignore
        
        user = CustomUser.objects.filter(email__iexact=email).first()
        if not user:
            return Response({"error": "Token invalide ou expirer"}, status=status.HTTP_400_BAD_REQUEST)
        
        obj = get_object_or_404(ForgotPasswordCode, user=user)
        if check_reset_token(reset_token, obj.reset_token_hash): # type: ignore
            obj.used_at = timezone.now()
            obj.save(update_fields=["used_at"])
            user.password = make_password(password)
            user.save(update_fields=["password"])
            return Response({"message": "Mot de passe reinitialise"}, status=status.HTTP_200_OK)
        
        return Response({"error": "Token invalide ou expirer"}, status=status.HTTP_400_BAD_REQUEST)

    def check_state_object_code(self, obj:ForgotPasswordCode) -> bool:
        if obj.created_at or obj.attempts or obj.used_at:
            pass
        return True

