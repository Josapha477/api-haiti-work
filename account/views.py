from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import permissions, status
from .serializers import (
    ChangePasswordSerializer,
    ClientProfileSerializer,
    ForgotPasswordSerializer, 
    FreelanceProfileSerializer, 
    PortfolioItemSerializer,
    ProfilePublicClientSerializer,
    ProfilePublicFreenlanceSerializer, 
    RegisterSerializer,
    ResetPasswordSerializer, 
    UserSerializer,
    VerificationForgotPasswordCodeSerializer, 
    get_token_refresh
    )
from rest_framework_simplejwt.views import TokenObtainPairView
from .models import ClientProfile, CustomUser, FreelanceProfile, PortfolioItem, VerifycationCode, ForgotPasswordCode
from .serializers import CustomTokenObtainPairSerializer
from .services.utils import check_code, check_reset_token, generate_code, generate_token, set_code, is_expired, check_max_tentative
from django.utils import timezone
from .tasks import resend_email_code_verification, send_code_forgot_password
from django.db import transaction
from django.contrib.auth.hashers import make_password, check_password



class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = RegisterSerializer
    
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        tokens = get_token_refresh(user)
        return Response(
            {
                "user": RegisterSerializer(user).data, **tokens,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(TokenObtainPairView):
      serializer_class = CustomTokenObtainPairSerializer


class ClientProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        qs = get_object_or_404(ClientProfile, user=request.user)
        return Response(
            ClientProfileSerializer(qs).data,
            status=status.HTTP_200_OK,
        )

    def put(self, request):
        qs = get_object_or_404(ClientProfile, user=request.user)
        serializer = ClientProfileSerializer(qs, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    
class FreelanceProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        qs = get_object_or_404(FreelanceProfile, user=request.user)
        return Response(
            FreelanceProfileSerializer(qs, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )
    
    def put(self, request):
        qs = get_object_or_404(FreelanceProfile, user=request.user)
        serializer = FreelanceProfileSerializer(qs, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )


class PortfolioItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, pk=None):
        if pk is not None:
            portfolio = get_object_or_404(PortfolioItem, pk=pk, user=request.user)
        else: 
            portfolio = PortfolioItem.objects.filter(pk=pk, user=request.user)
        return Response(PortfolioItemSerializer(portfolio, many=True if not pk else False).data, status=status.HTTP_200_OK)
    

    def post(self, request):
        if request.user.role != CustomUser.Roles.FREELANCE:
            return Response({
            "detail": "Action reserver au freelance",
        }, status=status.HTTP_403_FORBIDDEN
        )
        
        serializer = PortfolioItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        portfolio = serializer.save(user=request.user)
        return Response(PortfolioItemSerializer(portfolio).data, status=status.HTTP_201_CREATED)
        
    

    def put(self, request, portfolio_id):
       porfolio = get_object_or_404(PortfolioItem, user=request.user, portfolio_id=portfolio_id)
       serializer = PortfolioItemSerializer(porfolio, data=request.data)
       serializer.is_valid(raise_exception=True)
       porfolio_updated = serializer.save()
       return Response(
           PortfolioItemSerializer(porfolio_updated).data,
           status=status.HTTP_200_OK
       )


    def delete(self, request, portfolio_id):
        portfolio = get_object_or_404(PortfolioItem, user=request.user, pk=portfolio_id)
        portfolio.delete()
        return Response(
            {"message": f"{portfolio.title} supprimer avec sucess"},
            status=status.HTTP_204_NO_CONTENT
        )


class Me(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        user = request.user
        return Response(UserSerializer(user).data, status=status.HTTP_200_OK)


class ProfileFreelancePublicView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, freelance_id):
        profile = get_object_or_404(FreelanceProfile,user=freelance_id)
        return Response(ProfilePublicFreenlanceSerializer(profile, context={"request": request}).data, status=status.HTTP_200_OK)
    

class ProfileClientPublicView(APIView):
   permission_classes = [permissions.IsAuthenticated]

   def get(self, request, client_id):
       profile = get_object_or_404(ClientProfile, user=client_id)
       return Response(ProfilePublicClientSerializer(
           profile, context={"request": request}).data, status=status.HTTP_200_OK)
   

class VerifyEmail(APIView):
    permission_classes = [permissions.IsAuthenticated]
    msg_status = {
        "invalide": "Code verification incorrect", 
        "expiration": "Code expirer", 
        "max_tentatives": "Trop de tentatives",
        "email_verified": "Votre email verifier avec success."
        }
    verification_code_status = {
        
    }
    def post(self, request):
        user = request.user
        if request.user.email_verified:
            return Response({"message": "Cette email est deja verifie"}, status=status.HTTP_200_OK)
        code = request.data.get("code")
        if not code:
            return Response({"error": "code manquant dans la requete"}, status=status.HTTP_400_BAD_REQUEST)
        if not code.isdigit() or len(code) != 6:
            return Response({"error": "Le code doit contenir 6 chiffres"}, status=status.HTTP_400_BAD_REQUEST)
        
        obj = get_object_or_404(
            VerifycationCode, 
            user=user
        )
        is_valide, status_verified = check_code(
            code, 
            obj.code_hash,
            obj.created_at, 
            obj.attempts
            )
        if is_valide:
            user.email_verified = True
            user.save(update_fields=["email_verified"])
            obj.used_at = timezone.now()
            obj.save(update_fields=["used_at"])
            return Response({"message": self.msg_status[status_verified]}, status=status.HTTP_200_OK)
        obj.attempts += 1
        obj.save(update_fields=["attempts"])
        return Response(
                {
                "error": self.msg_status[status_verified],
                "error_status": status_verified
              }, 
              status=status.HTTP_400_BAD_REQUEST
              )
    
    def get(self, request):
        user = request.user
        if user.email_verified:
            return Response({"email_verified": True}, status=status.HTTP_200_OK)
        try:
            verification_code = VerifycationCode.objects.get(user=user)
        except VerifycationCode.DoesNotExist:
            return Response({
                "code_exists": False,
                "can_resend": None,
                "max_tentative": None,
            }, status=status.HTTP_200_OK
            )
        else:
            return Response({
                "can_resend": True if is_expired(verification_code.created_at) else False,
                "code_expired": True if is_expired(verification_code.created_at) else False,
                "max_tentative": True if check_max_tentative(verification_code.attempts) else False
            }, status=status.HTTP_200_OK
            )
        

class ResendCodeEmailView(APIView):
    
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        if request.user.email_verified:
            return Response({"message": "Cette email est deja verifie"}, status=status.HTTP_200_OK)
        code = generate_code()
        code_hash = set_code(code)
        VerifycationCode.objects.update_or_create(
                user=user,
                defaults={
                    "code_hash": code_hash,
                    "attempts": 0,
                    "used_at": None,
                    "created_at": timezone.now(),
                }
        )
        resend_email_code_verification.delay(user.pk, code) # type: ignore
        return Response({"message": "Code envoyer vers ton gmail"}, status=status.HTTP_200_OK)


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
            is_valide, status_verified = check_code(
            code, 
            obj.code_hash,
            obj.created_at, 
            obj.attempts
            )
            if is_valide:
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
            return Response(
                {
                "error": "Code invalide ou code expirer"
              }, 
              status=status.HTTP_400_BAD_REQUEST
              ) 
 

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



class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def put(self, request):
        user = request.user
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        current_password = serializer.validated_data["current_password"]  # type: ignore
        new_password = serializer.validated_data["new_password"]  # type: ignore
        if check_password(current_password, user.password):
            user.password = make_password(new_password)
            user.save(update_fields=["password"])
            return Response({"message": "Action reussir."}, status=status.HTTP_200_OK)
        return Response({"error": "Ancien mot de passe incorrect."}, status=status.HTTP_400_BAD_REQUEST)
        
        


