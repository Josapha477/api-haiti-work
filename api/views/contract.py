from rest_framework import views, status, permissions, response
from account.models import CustomUser
from api.models.contract import Contract
from api.models.project import Project
from api.models.proposals_negociation import ProposalsNegociation
from api.models.proposals import Proposals
from django.shortcuts import get_object_or_404
from api.serializers.contract import ContractSerializer
from api.permissions.permission_actions import PermissionAction



class ContractView(views.APIView):
    CLASS_MAP = {
        "proposals": Proposals,
        "proposals_negociation": ProposalsNegociation,
    }

    permission_classes = [permissions.IsAuthenticated, PermissionAction]


    def post(self, request, proposals_id):
        if proposals_id == None:
            return response.Response({
                "detail": "pk proposals is required",
            },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        models = self.CLASS_MAP[request.data.get("proposal_type")]

        is_freelance = request.user.role == CustomUser.Roles.FREELANCE

        if is_freelance:
            proposal = get_object_or_404(models, freelance=request.user, pk=proposals_id)
        else:
            proposal = get_object_or_404(models, client=request.user, pk=proposals_id)

        if is_freelance and proposal.freelance != request.user:
            return response.Response({
                "detail": "Non autoriser",
            },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        elif not is_freelance and proposal.client != request.user:
            return response.Response({
                "detail": "Non autoriser",
            },
                status=status.HTTP_400_BAD_REQUEST
            )

        contract = Contract.objects.create(
            project=proposal.project,
            client=proposal.client if is_freelance else request.user,
            freelance=request.user if is_freelance else proposal.freelance,
            ammount=proposal.ammount,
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
    
    def get(self, request, pk=None):
        is_freelance = request.user.role == CustomUser.Roles.FREELANCE
        if pk is not None:  
            if is_freelance:
                contract = get_object_or_404(Contract, freelance=request.user, pk=pk)
            else:
                contract = get_object_or_404(Contract, client=request.user, pk=pk)
        elif is_freelance:
            contract = Contract.objects.filter(freelance=request.user)
        else:
            contract = Contract.objects.filter(client=request.user)
        return response.Response(ContractSerializer(contract, many=True if pk == None else False).data, status=status.HTTP_200_OK)



    def patch(self, request, pk):
        return 