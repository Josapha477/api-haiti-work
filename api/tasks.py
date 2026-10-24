from celery import shared_task
from account.models import CustomUser
from api.models.contract import Contract
from api.models.project import Project
from api.models.proposals import Proposals
from api.models.proposals_negociation import ProposalsNegotiation
from api.models.notifications import Notifications
from api.services.send_email import send_mail_after_creation_contract


"""task for contract send email and create notification"""
@shared_task
def perform_send_mail_and_create_notification_after_creation_contract_task(contract_id):
    try:
        contract = Contract.objects.get(pk=contract_id)
    except Contract.DoesNotExist as e:
        return {"success": False}
    else:
        create_notication_after_create_contract_task(contract)
        send_mail_after_create_contract_task(contract)
    return {"success": True}



def create_notication_after_create_contract_task(contract):
    Notifications.objects.create(
            user=contract.freelance,
            title=contract.title,
            content=f"Un contrat vient de creer pour le project {contract.title}.",
            link=f"/contracts/{contract.pk}"
        )
    Notifications.objects.create(
            user=contract.client,
            title=contract.title,
            content=f"Un contrat vient de creer pour le project {contract.title}.",
            link=f"/contracts/{contract.pk}"
        )
    return {"success": True}


def send_mail_after_create_contract_task(contract):
    users = [contract.freelance, contract.client]
    for user in users:
        send_mail_after_creation_contract(user, contract)



""" TASK FOR PROJECT AFTER CREATION """


@shared_task
def create_notification_after_creation_project_task(project_id):
    try:
        project = Project.objects.get(pk=project_id)
    except Project.DoesNotExist as e:
        return {"success": False}
    else:
        Notifications.objects.create(
        user=project.client,
        title=project.title,
        content=f"Votre projet {project.title} est desormais public tout les freelances peuvent postuler dessus. Anlyser les freelance et choisi le meilleur pour votre projet.",
        link=f"/my-projects/{project.pk}",
    )
        return {"success": True}
    

@shared_task
def create_notification_after_send_proposals_for_project_task(proposal_id):
    try:
        proposal = Proposals.objects.get(pk=proposal_id)
    except Proposals.DoesNotExist as e:
        return {"success": False}
    else:
        Notifications.objects.create(
            user=proposal.client,
            title=proposal.message,
            content=f"Vous recevez un nouveau proposition sur le projet {proposal.project.title}, Veillez consulter cette proposition en detail.",
            link=f"/projects/{proposal.project.pk}/proposals/{proposal.pk}"
        )
        return {"success": True}


@shared_task
def create_notification_after_send_negotiation_for_proposals_task(negotiation_id, sender_id, recipient_id):
    try:
        negotiation = ProposalsNegotiation.objects.get(pk=negotiation_id)
        sender = CustomUser.objects.get(pk=sender_id)
        recipient = CustomUser.objects.get(pk=recipient_id)
    except ProposalsNegotiation.DoesNotExist as e:
        return {"success": False}
    except CustomUser.DoesNotExist as e:
        return {"success": False}
    except CustomUser.DoesNotExist as e:
        return {"success": False}
    else:
        Notifications.objects.create(
            user=recipient,
            title=negotiation.message,
            content=f"{sender.username} faire un nouveau negociation sur le projet {negotiation.project.title}.",
            link=f"/project/{negotiation.project.pk}/proposals/{negotiation_id}/negotiate",
        )
        return {"success": True}