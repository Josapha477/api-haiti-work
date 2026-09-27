from rest_framework import views, status, permissions, response
from account.models import CustomUser
from api.models.contract import Contract
from api.models.project import Project
from api.models.proposals_negociation import ProposalsNegotiation
from api.models.proposals import Proposals
from django.shortcuts import get_object_or_404
from api.serializers.contract import ContractSerializer
from api.permissions.permission_actions import PermissionAction
from django.db import transaction



class ContractView(views.APIView):
    CLASS_MAP = {
        "proposals": Proposals,
        "proposals_negotiation": ProposalsNegotiation,
    }
    permission_classes = [permissions.IsAuthenticated, PermissionAction]

    @transaction.atomic()
    def post(self, request, project_id, proposals_id):
        models = self.CLASS_MAP[request.data.get("proposal_type")]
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
        if is_freelance and proposal.freelance != request.user:
            return response.Response( 
                status=status.HTTP_404_NOT_FOUND
            )
        elif not is_freelance and proposal.client != request.user:
            return response.Response(
                status=status.HTTP_404_NOT_FOUND
            )
        contract = Contract.objects.create(
            project=proposal.project,
            client=proposal.client if is_freelance else request.user,
            freelance=request.user if is_freelance else proposal.freelance,
            price=proposal.price,
            title=proposal.project.title,
            description=proposal.project.description,
            deadline=proposal.deadline,
            )
        proposal.status = Proposals.Status.ACCEPTED
        proposal.project.status = Project.Status.IN_PROGRESS
        proposal.save()
        proposal.project.save()
        return response.Response(
                ContractSerializer(contract).data,
                status=status.HTTP_201_CREATED
            )
    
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
        return response.Response(ContractSerializer(contract, many=True if contract_id == None else False).data, status=status.HTTP_200_OK)



    def put(self, request, pk):
        return 