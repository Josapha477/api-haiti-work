from django.shortcuts import get_object_or_404
from rest_framework import views, status, permissions, response
from account.models import CustomUser
from api.models.project import Project
from api.models.proposals_negociation import ProposalsNegotiation
from api.serializers.proposals_negotiation import ProposalsNegotiationSerializer
from api.models.proposals import Proposals
from api.tasks import create_notification_after_send_negotiation_for_proposals_task



class ProposalsNegotiationView(views.APIView):

    permission_classes = [permissions.IsAuthenticated]
    LIMITE_NEGOTIATION = 6
   
    def can_user_create_negociation(self, user, obj_proposals):
        is_freelance = user.role == CustomUser.Roles.FREELANCE
        negociation = ProposalsNegotiation.objects.filter(
            project=obj_proposals.project,
            proposals=obj_proposals,
            freelance=obj_proposals.freelance,
            client=obj_proposals.client,
        ).count()
        if is_freelance and negociation % 2 != 0 and negociation + 1 <= self.LIMITE_NEGOTIATION:
            return True
        elif not is_freelance and negociation % 2 == 0 and negociation + 1 <= self.LIMITE_NEGOTIATION:
            return True
        return False

        
    def post(self, request, project_id, proposals_id):
        is_freelance = request.user.role == CustomUser.Roles.FREELANCE
        if is_freelance:
            proposals = get_object_or_404(
                Proposals, 
                freelance=request.user, 
                pk=proposals_id, 
                project=project_id,
                status=Proposals.Status.PENDING
            )
        else:
            proposals = get_object_or_404(
                Proposals, 
                client=request.user, 
                pk=proposals_id, 
                project=project_id,
                status=Proposals.Status.PENDING
            )

        if not self.can_user_create_negociation(request.user, proposals):
            return response.Response(
                {"detail": "impossible de negocier."}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        if proposals.project.status != Project.Status.OPEN:
            return response.Response({
                "detail": "impossible de negocier sur ce project."}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        serializer = ProposalsNegotiationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        proposals_negotiation = serializer.save(
            project=proposals.project,
            proposals=proposals,
            freelance=request.user if is_freelance else proposals.freelance,
            client=proposals.client if is_freelance else request.user,
            sender=request.user,
        )
        recipient = None
        if proposals_negotiation.sender != proposals_negotiation.client: # type: ignore
            recipient = proposals_negotiation.client # type: ignore
        else:
            recipient = proposals_negotiation.freelance # type: ignore
        create_notification_after_send_negotiation_for_proposals_task.delay(negotiation_id=proposals_negotiation.pk, sender_id=request.user.pk, recipient_id=recipient.pk) # type: ignore
        return response.Response(
            ProposalsNegotiationSerializer(proposals_negotiation).data, 
            status=status.HTTP_201_CREATED
        )
    

    def get(self, request, project_id, proposals_id, proposals_negociation_id=None):
        is_freelance = request.user.role == CustomUser.Roles.FREELANCE
        if proposals_negociation_id is not None:
            if is_freelance:
                negociation = get_object_or_404(
                    Proposals, 
                    freelance=request.user, 
                    pk=proposals_negociation_id, 
                    project_id=project_id, 
                    proposals_id=proposals_id,
                )
            else:
                negociation = get_object_or_404(
                    Proposals, 
                    client=request.user, 
                    pk=proposals_negociation_id, 
                    project_id=project_id, 
                    proposals_id=proposals_id,
                )

        elif is_freelance:
            negociation = ProposalsNegotiation.objects.filter(
            project=project_id,
            proposals=proposals_id,
            freelance=request.user,
        ).select_related(
            "project", "client", "freelance", "sender", "proposals"
        )
        else:
            negociation = ProposalsNegotiation.objects.filter(
                project=project_id,
                proposals=proposals_id,
                client=request.user,
        ).select_related(
            "project", "client", "freelance", "sender", "proposals"
        )
            
        return response.Response(
            ProposalsNegotiationSerializer(negociation, many=True if proposals_negociation_id is None else False).data,
            status=status.HTTP_200_OK,
        )
    
    def put(self, request, project_id, proposals_id, proposals_negociation_id):
        is_freelance = request.user.role == CustomUser.Roles.FREELANCE
        if is_freelance:
            negociation = get_object_or_404(
                ProposalsNegotiation, 
                freelance=request.user, 
                project_id=project_id, 
                proposals_id=proposals_id, 
                pk=proposals_negociation_id
            )
        else:
            negociation = get_object_or_404(
                ProposalsNegotiation, 
                client=request.user, 
                project_id=project_id, 
                proposals_id=proposals_id, 
                pk=proposals_negociation_id
            )
        if negociation.status != ProposalsNegotiation.Status.PENDING:
            return response.Response(
                {"detail": "Impossible de modifier cette negociation."}, 
                status=status.HTTP_409_CONFLICT
                )
        serializer = ProposalsNegotiationSerializer(
            negociation, 
            data=request.data, 
            partial=True
            )
        serializer.is_valid(raise_exception=True)
        negociation_updated = serializer.save()
        return response.Response(
            ProposalsNegotiationSerializer(negociation_updated).data,
            status=status.HTTP_200_OK
        )

    def delete(self, request, project_id, proposals_id, proposals_negociation_id):
        is_freelance = request.user.role == CustomUser.Roles.FREELANCE
        if is_freelance:
            negociation = get_object_or_404(
                ProposalsNegotiation, 
                freelance=request.user, 
                project_id=project_id, 
                proposals_id=proposals_id, 
                pk=proposals_negociation_id
            )
        else:
            negociation = get_object_or_404(
                ProposalsNegotiation, 
                client=request.user, 
                project_id=project_id, 
                proposals_id=proposals_id, 
                pk=proposals_negociation_id
            )
        if negociation.status != ProposalsNegotiation.Status.PENDING:
            return response.Response(
                {"detail": "Impossible de supprimer cette negociation."}, 
                status=status.HTTP_409_CONFLICT
                )
        negociation.delete()
        return response.Response(
            {"message": f"{negociation.message[:20]}"},
            status=status.HTTP_204_NO_CONTENT,
        )
    
