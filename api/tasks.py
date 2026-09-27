from celery import shared_task
from api.models.contract import Contract
from api.models.project import Project
from api.models.proposals import Proposals
from api.models.proposals_negociation import ProposalsNegotiation


@shared_task
def hello_world(name):
    print(f"Bonjour {name},celery depuis django !")



""" TASKS AFTER CREATION CREATION"""
@shared_task
def update_propopals_project_after_creation_contract(project_id, proposal_id):
    proposals_rejeted = Proposals.objects.filter(
        project=project_id
    ).exclude(
        pk=proposal_id
    ).update(status=Proposals.Status.REJECTED)

    proposals_accepted = Proposals.objects.filter(
        project_id=project_id,
        pk=proposal_id,
        ).update(
        status=Proposals.Status.ACCEPTED
        )
    return proposals_rejeted, proposals_accepted



@shared_task
def update_proposals_negotiation_project_after_creation_contract(project_id, proposals_id):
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




""" TASK FOR PROJECT AFTER CREATION """
