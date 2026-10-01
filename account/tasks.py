from celery import shared_task
from account.models import CustomUser, VerifycationCode
from account.services.utils import generate_code, set_code
from django.core.mail import send_mail



def send_mail_code(user, code):
    send_mail(
        subject="Votre code de verification",
        message=f"Votre code est : {code}\nIl expire dans 10 minutes.",
        from_email=None,
        recipient_list=[user.email],
    )

@shared_task
def send_email_verification(email):
        print(email)
        user = CustomUser.objects.get(email=email)
        print(user)
        code = generate_code()
        code_hashe = set_code(raw_code=code)
        VerifycationCode.objects.create(user=user, code_hash=code_hashe)
        send_mail_code(user, code)
        return code

        
    