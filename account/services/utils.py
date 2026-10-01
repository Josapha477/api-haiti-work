from datetime import timedelta
from django.utils import timezone
from django.contrib.auth.hashers import make_password, check_password
import secrets

EXPERIATION_MINUTES = 10


def generate_code():
    return str(secrets.randbelow(1_000_000)).zfill(6)



def set_code(raw_code):
    return make_password(raw_code)


def check_code(raw_code, code_hash, created_at, attempts):
    MAX_ATTEMPTS = 5
    if is_expired(created_at):
        return False, "Code expirer"
    if attempts >= MAX_ATTEMPTS:
        return False, "Trop de tentatives"
    if check_password(raw_code, code_hash):
        return True, "Code verifier"
    return False, "Code invalide !"
    

def is_expired(created_at):
    return timezone.now() > created_at + timedelta(minutes=EXPERIATION_MINUTES)

