from datetime import timedelta
from django.utils import timezone
from django.contrib.auth.hashers import make_password, check_password
from django.core.mail import send_mail
import secrets

EXPERATION_MINUTES = 15
MAX_ATTEMPTS = 10



def send_mail_code(user, code):
    send_mail(
        subject="Votre code de verification",
        message=f"Votre code est : {code}\nIl expire dans {EXPERATION_MINUTES} minutes.",
        from_email=None,
        recipient_list=[user.email],
    )

def send_forgot_password_code(user, code):
    send_mail(
        subject="Votre code pour reset votre password",
        message=f"Votre code est {code}\nIl expire dans {EXPERATION_MINUTES} minutes.\nNe le partage pas !",
        from_email=None,
        recipient_list=[user.email]
    )


def generate_code():
    return str(secrets.randbelow(1_000_000)).zfill(6)



def generate_token():
    return secrets.token_hex(32)

def set_code(raw_code):
    return make_password(raw_code)


def check_code(raw_code, code_hash, created_at, attempts):
    if is_expired(created_at):
        return False, "code expirer, reessayer."
    if check_max_tentative(attempts):
        return False, "Trop de tentatives, reessayer."
    if check_password(raw_code, code_hash):
        return True, "Email Verifier avec success."
    return False, "Code invalide."
    

def is_expired(created_at):
    return timezone.now() > created_at + timedelta(minutes=EXPERATION_MINUTES)


def check_max_tentative(attempts):
    return attempts >= MAX_ATTEMPTS


def check_reset_token(raw_token: str, reset_token_hash: str):
    return check_password(raw_token, reset_token_hash)
