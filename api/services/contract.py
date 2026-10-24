from django.shortcuts import get_object_or_404
from account.models import CustomUser
from api.models.project import Project
from api.models.proposals import Proposals
from api.models.proposals_negociation import ProposalsNegotiation


def user_can_create_contract(request, proposal:ProposalsNegotiation | Proposals, is_proposal:bool) -> bool:
    is_freelance = request.user.role == CustomUser.Roles.FREELANCE
    if is_freelance and proposal.freelance != request.user: 
        return False
    elif not is_freelance and proposal.client != request.user:
        return False
    if proposal.project.status != Project.Status.OPEN:
        return False
    if proposal.status != Proposals.Status.PENDING:
        return False
    if is_freelance and is_proposal:
        return False
    if not is_proposal and proposal.sender == request.user: # type: ignore
        return False
    return True


def type_is_proposals(proposals_type:str) -> bool:
    return proposals_type == "proposals"


def get_proposals_items(
        request, project_id:int, 
        proposals_id:int, 
        cls_class:dict) -> Proposals | ProposalsNegotiation:
    
    models = cls_class[request.data.get("proposal_type")]
    is_freelance = request.user.role == CustomUser.Roles.FREELANCE
    if is_freelance:
        proposal = get_object_or_404(
                    models.objects.select_related("project"), 
                    freelance=request.user, 
                    project=project_id, 
                    pk=proposals_id
                )
    else:
        proposal = get_object_or_404(
                    models.objects.select_related("project"), 
                    client=request.user, 
                    project=project_id, 
                    pk=proposals_id
                )
    return proposal
    
        