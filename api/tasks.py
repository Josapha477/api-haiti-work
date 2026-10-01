from celery import shared_task
from api.models.project import Project
from api.models.proposals import Proposals
from api.models.proposals_negociation import ProposalsNegotiation


@shared_task
def perform_update_status_after_creation_contract(
    contract_id:int, 
    project_id:int, 
    proposals_items_id:int,  
    is_proposal:bool=False):
    update_project_status_after_creation_contract.delay(project_id) # type: ignore
    update_status_propopals_after_creation_contract.delay(project_id, proposals_items_id) # type: ignore
    if not is_proposal:
        update_status_proposals_negotiation_after_creation_contract.delay(project_id, proposals_items_id) # type: ignore
    


""" TASKS AFTER CREATION CREATION"""
@shared_task
def update_status_propopals_after_creation_contract(project_id, proposals_id):
    print("taches de proposition executer !")
    proposals_rejeted = Proposals.objects.filter(
        project=project_id
    ).exclude(
        pk=proposals_id
    ).update(status=Proposals.Status.REJECTED)

    proposals_accepted = Proposals.objects.filter(
        project_id=project_id,
        pk=proposals_id,
        ).update(
        status=Proposals.Status.ACCEPTED
        )
    return proposals_rejeted, proposals_accepted



@shared_task
def update_status_proposals_negotiation_after_creation_contract(project_id, proposals_id):
    print("taches de negociation executer !")
    negotiation_rejected = ProposalsNegotiation.objects.filter(
        project_id=project_id
    ).exclude(
        proposals_id=proposals_id
    ).update(
        status=ProposalsNegotiation.Status.REJECTED)

    negotiation_accepted = ProposalsNegotiation.objects.filter(
         project_id=project_id,
         proposals_id=proposals_id
        ).update(status=ProposalsNegotiation.Status.ACCEPTED)
    return negotiation_rejected, negotiation_accepted



@shared_task
def update_project_status_after_creation_contract(project_id):
    print("taches de project executer !")
    project_updated = Project.objects.filter(pk=project_id).update(status=Project.Status.IN_PROGRESS)
    return project_updated



@shared_task
def send_mail_after_creation_contract():
    pass

""" TASK FOR PROJECT AFTER CREATION """
