from rest_framework.exceptions import NotFound
from rest_framework import views, status, permissions, response
from account.models import CustomUser
from api.models.contract import Contract
from api.models.proposals_negociation import ProposalsNegotiation
from api.models.proposals import Proposals
from django.shortcuts import get_object_or_404
from api.serializers.contract import ContractSerializer
from api.permissions.permission_actions import PermissionAction
from api.services.contract import get_proposals_items, type_is_proposals, user_can_create_contract
from django.db import transaction
from api.tasks import perform_update_status_after_creation_contract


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
                return NotFound("Message d'erreur a ajouter ")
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
            transaction.on_commit(
                lambda: perform_update_status_after_creation_contract.delay( # type: ignore
                    contract.pk, 
                    project_id, 
                    proposals_items_id,
                    is_proposal
                    ) 
                ) 
        return response.Response(ContractSerializer(contract).data, status=status.HTTP_201_CREATED)

    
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