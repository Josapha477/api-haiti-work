from celery import shared_task
from account.models import CustomUser, VerifycationCode
from account.services.utils import generate_code, set_code
from .services.utils import send_mail_code, send_forgot_password_code


@shared_task
def send_email_verification(user_id):
        user = CustomUser.objects.get(pk=user_id)
        code = generate_code()
        code_hashe = set_code(raw_code=code)
        VerifycationCode.objects.create(user=user, code_hash=code_hashe)
        send_mail_code(user, code)
        return {"success": True}


@shared_task
def resend_email_code_verification(user_id, code):
    user = CustomUser.objects.get(pk=user_id)
    send_mail_code(user, code)
    return {"success": True}
        

@shared_task
def send_code_forgot_password(user_id, code):
    user = CustomUser.objects.get(pk=user_id)
    send_forgot_password_code(user, code)
    return {"success": True}