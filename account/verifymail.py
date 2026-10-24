from django.utils import timezone
from django.shortcuts import get_object_or_404
from rest_framework import views, status, permissions
from rest_framework.response import Response
from account.models import CustomUser, VerifycationCode
from account.services.utils import (
    check_code, 
    check_max_tentative, 
    generate_code, 
    is_expired, 
    set_code,
    EXPERATION_MINUTES
    )
from account.serializers import VerifyEmailCodeSerializer
from datetime import timedelta
from .tasks import resend_email_code_verification

class VerifyCodeEmail(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        if self.check_user_is_verified(user):
            return Response({"message": "Cette email est deja verifie"}, status=status.HTTP_200_OK)
        
        serializer = VerifyEmailCodeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        code = serializer.validated_data["code"] # type: ignore
        obj = self.get_obj_verification_email(user)
        is_valide, status_verified = self.check_code_verification_email(obj, code)
        if is_valide:
            self.update_identity_user(user, obj)
            return Response({"message": f"{status_verified}"}, status=status.HTTP_200_OK)
        obj.attempts += 1
        obj.save(update_fields=["attempts"])
        return Response({"detail": f"{status_verified}"}, 
                         status=status.HTTP_400_BAD_REQUEST
                         )
    
    def check_user_is_verified(self, user: CustomUser):
        return user.email_verified

    def get_obj_verification_email(self, user: CustomUser):
        return get_object_or_404(
            VerifycationCode, 
            user=user
        )
    
    def check_code_verification_email(self, obj: VerifycationCode, code: int):
        return check_code(code, obj.code_hash, obj.created_at, obj.attempts )
    
    def update_identity_user(self, user: CustomUser, obj: VerifycationCode):
        user.email_verified = True
        user.save(update_fields=["email_verified"])
        obj.used_at = timezone.now()
        obj.save(update_fields=["used_at"])


        
        
class ResendCodeEmailView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        if request.user.email_verified:
            return Response({"message": "Cette email est deja verifie", "status": "already_verified"}, status=status.HTTP_200_OK)
        status_last_code = VerifycationCode.objects.filter(user=user).first()
        if not self.check_verification_code_is_valid(status_last_code):
            return Response({"message": "l'Ancien code n'est pas encore expirer", "status": "code_valid"})
        code = generate_code()
        code_hash = set_code(code)
        VerifycationCode.objects.update_or_create(user=user, defaults={
                    "code_hash": code_hash,
                    "attempts": 0,
                    "used_at": None,
                    "created_at": timezone.now(),
                }
        )
        resend_email_code_verification.delay(user.pk, code) # type: ignore
        return Response({"message": "Code envoyer vers ton gmail", "status": "code_sent"}, status=status.HTTP_200_OK)

    def check_verification_code_is_valid(self, status_last_code):
        return is_expired(status_last_code.created_at) and check_max_tentative(status_last_code.attempts)



class VerifycodeStatus(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.email_verified:
            return Response({"email_verified": True}, status=status.HTTP_200_OK)
        last_code = VerifycationCode.objects.filter(user=user).first()
        if last_code:
            status_data = self.get_last_code_status(last_code)
            return Response({"email_verified": False, **status_data}, status=status.HTTP_200_OK)
        else:
            return Response({"email_verified": False}, status=status.HTTP_200_OK)
    
    def get_last_code_status(self, last_code: VerifycationCode):
        status_data = {
            "code_active": False,
            "expires_in": None
        }
        if not is_expired(last_code.created_at) and not check_max_tentative(last_code.attempts):
            status_data["code_active"] = True
            status_data["expires_in"] = last_code.created_at - timedelta(microseconds=EXPERATION_MINUTES)

        return status_data
    

