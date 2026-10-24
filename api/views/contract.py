from rest_framework.exceptions import NotFound
from rest_framework import views, status, permissions, response
from account.models import CustomUser
from api.models.contract import Contract
from api.models.project import Project
from api.models.proposals_negociation import ProposalsNegotiation
from api.models.proposals import Proposals
from django.shortcuts import get_object_or_404
from api.serializers.contract import ContractSerializer
from api.permissions.permission_actions import PermissionAction
from api.services.contract import get_proposals_items, type_is_proposals, user_can_create_contract
from django.db import transaction


class ContractView(views.APIView):
    CLASS_MAP  = {
        "proposals": Proposals,
        "proposals_negotiation": ProposalsNegotiation,
    }
    permission_classes = [permissions.IsAuthenticated, PermissionAction]

    def post(self, request, project_id, proposals_id):
        with transaction.atomic():
            proposals_items_id = None
            is_proposal = type_is_proposals(request.data.get("proposal_type"))
            is_freelance = request.user.role == CustomUser.Roles.FREELANCE
            proposal = get_proposals_items(request, project_id, proposals_id, self.CLASS_MAP)
            
            if not user_can_create_contract(request, proposal, is_proposal):
                return NotFound("Message d'erreur a ajouter")
            if is_proposal:
                proposals_items_id = proposals_id
            else:
                proposals_items_id = proposal.proposals.pk  # type: ignore
            contract = Contract.objects.create(
                project=proposal.project,
                client=proposal.client if is_freelance else request.user,
                freelance=request.user if is_freelance else proposal.freelance,
                price=proposal.price,
                title=proposal.project.title,
                description=proposal.project.description,
                deadline=proposal.deadline,
            )
            self.perform_update_status_after_creation_contract(project_id, proposals_items_id, is_proposal)
            transaction.on_commit(
                lambda: print("send all gmail and create notification.")
                )
            return response.Response(ContractSerializer(contract).data, status=status.HTTP_201_CREATED)



    def perform_update_status_after_creation_contract(self, project_id, proposals_items_id:int, is_proposal:bool=False):
        self.update_project_status_after_creation_contract_task(project_id)
        self.update_status_propopals_after_creation_contract_task(project_id, proposals_items_id)
        if not is_proposal:
            self.update_status_proposals_negotiation_after_creation_contract_task(project_id, proposals_items_id)
        return {"success": True}

    
    def update_status_propopals_after_creation_contract_task(self, project_id, proposals_id) -> list:
        proposals_rejeted = Proposals.objects.filter(project=project_id).exclude(pk=proposals_id).update(status=Proposals.Status.REJECTED)
        proposals_accepted = Proposals.objects.filter(project_id=project_id, pk=proposals_id).update(status=Proposals.Status.ACCEPTED)
        return [proposals_rejeted, proposals_accepted]
    

    def update_status_proposals_negotiation_after_creation_contract_task(self, project_id, proposals_id):
        negotiation_rejected = ProposalsNegotiation.objects.filter(project_id=project_id).exclude(proposals_id=proposals_id).update(status=ProposalsNegotiation.Status.REJECTED)
        negotiation_accepted = ProposalsNegotiation.objects.filter(project_id=project_id, proposals_id=proposals_id).update(status=ProposalsNegotiation.Status.ACCEPTED)
        return negotiation_rejected, negotiation_accepted


    def update_project_status_after_creation_contract_task(self, project_id):
        project_updated = Project.objects.filter(pk=project_id).update(status=Project.Status.IN_PROGRESS)
        return project_updated
    
    
    def get(self, request, contract_id=None):
        is_freelance = request.user.role == CustomUser.Roles.FREELANCE
        if contract_id is not None:  
            if is_freelance:
                contract = get_object_or_404(Contract, freelance=request.user, pk=contract_id)
            else:
                contract = get_object_or_404(Contract, client=request.user, pk=contract_id)
        elif is_freelance:
            contract = Contract.objects.filter(freelance=request.user)
        else:
            contract = Contract.objects.filter(client=request.user)
        return response.Response(ContractSerializer(contract, many=True if contract_id is None else False).data, status=status.HTTP_200_OK)



    def put(self, request, pk):
        return 