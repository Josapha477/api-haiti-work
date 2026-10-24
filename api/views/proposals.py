from rest_framework.views import APIView
from rest_framework import permissions, status, response
from account.models import CustomUser
from api.models.project import Project
from api.models.proposals import Proposals
from api.serializers.proposals import ProposalSerializer
from django.shortcuts import get_object_or_404
from api.permissions.permission_actions import PermissionAction
from api.tasks import create_notification_after_send_proposals_for_project_task


class ProposalsView(APIView):

    permission_classes = [permissions.IsAuthenticated, PermissionAction]
    serializer_class = ProposalSerializer

    def post(self, request, project_id):
        if request.user.role != CustomUser.Roles.FREELANCE:
            return response.Response({
                "detail": "Seul les freelance peuvent faire une proposition",
            },   status=status.HTTP_401_UNAUTHORIZED)
        
        proposals_exists = Proposals.objects.filter(freelance=request.user, project=project_id).exists()
        if proposals_exists:
            return response.Response({
                "detail": "Vous envoyez deja une proposition sur ce project"
                },  status=status.HTTP_403_FORBIDDEN)

        project = get_object_or_404(Project, pk=project_id)
        if project.status != Project.Status.OPEN:
            return response.Response({
            "detail": "impossible de faire une proposition sur ce projet",
        }, status=status.HTTP_403_FORBIDDEN)

        serializer = ProposalSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        proposals = serializer.save(
            project=project,
            freelance=request.user,
            client=project.client,
        )
        create_notification_after_send_proposals_for_project_task.delay(proposals.pk) # type: ignore
        return response.Response(
            ProposalSerializer(proposals).data,
            status=status.HTTP_201_CREATED
        )


    def get(self, request, proposals_id=None):
        if proposals_id is not None:
            proposals = get_object_or_404(
                Proposals,
                freelance=request.user, 
                pk=proposals_id
                )
        else:
            proposals = Proposals.objects.filter(freelance=request.user).select_related("project", "client", "freelance")
        return response.Response(ProposalSerializer(proposals, many=True if proposals_id is None else False).data, status=status.HTTP_200_OK)
    

    def put(self, request, proposals_id):
        proposal = get_object_or_404(Proposals, freelance=request.user, pk=proposals_id)
        if proposal.status != Proposals.Status.PENDING:
            return response.Response({"detail": "Vous ne pouvez pas mettre a jour cette propotion."})
        serializer = ProposalSerializer(proposal, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        proposal_updated = serializer.save()
        return response.Response(ProposalSerializer(proposal_updated).data, status=status.HTTP_200_OK)


    def delete(self, request, prpposals_id):
        proposal = get_object_or_404(Proposals, freelance=request.user, pk=prpposals_id)
        if proposal.status != Proposals.Status.PENDING:
            return response.Response({"detail": "Vous ne pouvez pas supprimer cette proposition."})
        proposal.delete
        return response.Response({
                "message": f"proposition {proposal.message[:20]}... suprimme avec success.",
                "status": status.HTTP_200_OK,
            })
        
        
class ProposalsRejectView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, proposals_id):
        proposal = get_object_or_404(Proposals, client=request.user, pk=proposals_id)
        proposal.status = Proposals.Status.REJECTED
        proposal.save()
        return response.Response(ProposalSerializer(proposal).data, status=status.HTTP_200_OK)