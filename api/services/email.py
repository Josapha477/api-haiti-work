from django.core.mail import send_mail, EmailMultiAlternatives
from django.conf import settings
from django.template.loader import render_to_string


BASE_URL = "https://haitiworkpay.com"

def base_send_email(subject, text_message, to, html_message):
    email = EmailMultiAlternatives(
        subject=subject,
        body=text_message,
        from_email=settings.MAIL,
        to=to
    )
    email.attach_alternative(
        html_message,
        "text/html",
    )
    email.send()



def send_mail_after_creation_contract(user, contract):
    contract_url = f"{BASE_URL}/contract/{contract.id}/"
    subject = "Votre contract a ete cree"
    html_message = render_to_string(
    "mails/send_email_contract.html",
    {
        "user": user,
        "contract": contract,
        "contract_url": contract_url
    }
    )
    text_message = f"""
    Bonjour {user.username},
    Votre contract est creer avec success !,
    clicker pour voir en detail {contract_url}
    """
    return base_send_email(
        subject=subject, 
        text_message=text_message, 
        html_message=html_message,
        to=[contract.freelance, contract.client]
        )




