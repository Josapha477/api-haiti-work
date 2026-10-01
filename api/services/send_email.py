from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.template.loader import render_to_string


BASE_URL = "https://haitiworkpay.com"


def base_send_email(subject, text_message, to, html_message):
    """
    to : liste d'adresses email (str), PAS des instances de User/Profile.
    """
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
    contract_url = f"{BASE_URL}/contracts/{contract.id}/"
    subject = "Ton contrat a été créé"
    html_message = render_to_string(
        "mails/send_email_contract.html",
        {"user": user, "contract": contract, "contract_url": contract_url}
    )
    text_message = (
        f"Bonjour {user.username},\n"
        f"Ton contrat \"{contract.title}\" est créé avec succès.\n"
        f"Voir en détail : {contract_url}"
    )
    return base_send_email(
        subject=subject,
        text_message=text_message,
        html_message=html_message,
        to=[contract.freelance.email, contract.client.email],
    )


def send_mail_proposal_received(project, proposal):
    """À envoyer quand un freelance postule sur un projet (destinataire : le client)."""
    proposal_url = f"{BASE_URL}/projects/{project.id}/proposals/{proposal.id}/"
    subject = f"Nouvelle proposition sur \"{project.title}\""
    html_message = render_to_string(
        "mails/send_email_proposal_received.html",
        {
            "client": project.client,
            "freelance": proposal.freelance,
            "project": project,
            "proposal": proposal,
            "proposal_url": proposal_url,
        }
    )
    text_message = (
        f"Bonjour {project.client.username},\n"
        f"{proposal.freelance.username} a proposé ses services pour \"{project.title}\".\n"
        f"Voir : {proposal_url}"
    )
    return base_send_email(
        subject=subject,
        text_message=text_message,
        html_message=html_message,
        to=[project.client.email],
    )


def send_mail_proposal_accepted(project, freelance, client):
    """À envoyer quand une proposition est acceptée (destinataire : le freelance)."""
    project_url = f"{BASE_URL}/freelance/proposals/"
    subject = f"Ta proposition sur \"{project.title}\" a été acceptée"
    html_message = render_to_string(
        "mails/send_email_proposal_accepted.html",
        {"freelance": freelance, "client": client, "project": project, "project_url": project_url}
    )
    text_message = (
        f"Bonjour {freelance.username},\n"
        f"Ta proposition pour \"{project.title}\" a été acceptée par {client.username}.\n"
        f"Voir : {project_url}"
    )
    return base_send_email(
        subject=subject,
        text_message=text_message,
        html_message=html_message,
        to=[freelance.email],
    )


def send_mail_negotiation_update(recipient, sender, project, negotiation):
    """À envoyer à chaque nouvelle offre dans une négociation (destinataire : l'autre partie)."""
    negotiation_url = (
        f"{BASE_URL}/project/{project.id}/proposals/{negotiation.proposals_id}/negotiate/"
    )
    subject = f"Nouvelle contre-proposition sur \"{project.title}\""
    html_message = render_to_string(
        "mails/send_email_negotiation.html",
        {
            "recipient": recipient,
            "sender": sender,
            "project": project,
            "negotiation": negotiation,
            "negotiation_url": negotiation_url,
        }
    )
    text_message = (
        f"Bonjour {recipient.username},\n"
        f"{sender.username} propose {negotiation.price} HTG pour \"{project.title}\".\n"
        f"Voir : {negotiation_url}"
    )
    return base_send_email(
        subject=subject,
        text_message=text_message,
        html_message=html_message,
        to=[recipient.email],
    )


def send_mail_payment_confirmed(contract):
    """À envoyer quand le client paie (destinataire : le freelance)."""
    contract_url = f"{BASE_URL}/contracts/{contract.id}/"
    subject = f"Paiement confirmé pour \"{contract.title}\""
    html_message = render_to_string(
        "mails/send_email_payment_confirmed.html",
        {"freelance": contract.freelance, "contract": contract, "contract_url": contract_url}
    )
    text_message = (
        f"Bonjour {contract.freelance.username},\n"
        f"Le paiement de {contract.price} HTG pour \"{contract.title}\" est confirmé.\n"
        f"Voir : {contract_url}"
    )
    return base_send_email(
        subject=subject,
        text_message=text_message,
        html_message=html_message,
        to=[contract.freelance.email],
    )


def send_mail_delivery_submitted(contract):
    """À envoyer quand le freelance soumet une livraison (destinataire : le client)."""
    delivery_url = f"{BASE_URL}/contracts/{contract.id}/delivery/"
    subject = f"Nouvelle livraison pour \"{contract.title}\""
    html_message = render_to_string(
        "mails/send_email_delivery_submitted.html",
        {"client": contract.client, "freelance": contract.freelance, "contract": contract, "delivery_url": delivery_url}
    )
    text_message = (
        f"Bonjour {contract.client.username},\n"
        f"{contract.freelance.username} a soumis une livraison pour \"{contract.title}\".\n"
        f"Voir : {delivery_url}"
    )
    return base_send_email(
        subject=subject,
        text_message=text_message,
        html_message=html_message,
        to=[contract.client.email],
    )


def send_mail_dispute_opened(contract):
    """À envoyer aux deux parties quand un litige est ouvert."""
    dispute_url = f"{BASE_URL}/disputes/"
    subject = f"Litige ouvert sur \"{contract.title}\""
    for recipient in (contract.client, contract.freelance):
        html_message = render_to_string(
            "mails/send_email_dispute_opened.html",
            {"recipient": recipient, "contract": contract, "dispute_url": dispute_url}
        )
        text_message = (
            f"Bonjour {recipient.username},\n"
            f"Un litige a été ouvert sur le contrat \"{contract.title}\".\n"
            f"Voir : {dispute_url}"
        )
        base_send_email(
            subject=subject,
            text_message=text_message,
            html_message=html_message,
            to=[recipient.email],
        )
