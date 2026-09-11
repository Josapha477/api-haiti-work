from django.shortcuts import get_object_or_404
from rest_framework import views, status, permissions, response
from account.models import CustomUser
from api.models.project import Project
from api.models.proposals_negociation import ProposalsNegociation
from api.serializers.proposals_negotiation import ProposalsNegotiationSerializer
from api.models.proposals import Proposals




class ProposalsNegotiationView(views.APIView):

    permission_classes = [permissions.IsAuthenticated]
    LIMITE_NEGOTIATION = 6
   

    def can_user_create_negociation(self, user, obj_proposals):
        is_freelance = user.role == CustomUser.Roles.FREELANCE
        negociation = ProposalsNegociation.objects.filter(
            project=obj_proposals.project,
            proposals=obj_proposals,
            freelance=obj_proposals.freelance,
            client=obj_proposals.client,
        ).count()
        if is_freelance and negociation % 2 != 0:
            return True
        elif not is_freelance and negociation % 2 == 0:
            return True
        return False

    def _perform_user_create_negociation_limit(self, obj_proposals):
        negocation = ProposalsNegociation.objects.filter(
            project=obj_proposals.project,
            proposals=obj_proposals,
            freelance=obj_proposals.freelance,
            client=obj_proposals.client,
        ).count()
        if negocation + 1 <= self.LIMITE_NEGOTIATION:
            return True
        return False

        
    def post(self, request, project_id, proposals_id):
        is_freelance = request.user.role == CustomUser.Roles.FREELANCE
        if is_freelance:
            proposals = get_object_or_404(
                Proposals, 
                freelance=request.user, 
                pk=proposals_id, 
                project=project_id
            )
        else:
            proposals = get_object_or_404(
                Proposals, 
                client=request.user, 
                pk=proposals_id, 
                project=project_id
            )

        if not self.can_user_create_negociation(request.user, proposals):
            return response.Response(
                {"detail": "Attend votre tour"}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        if not self._perform_user_create_negociation_limit(proposals):
            return response.Response(
                {"detail": "Vous avez atteinte votre limites de negotiation."},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        if proposals.project.status != Project.Status.OPEN:
            return response.Response({
                "detail": "impossible de negocier sur ce project"}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        serializer = ProposalsNegotiationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        proposals_negotiation = serializer.save(
            project=proposals.project,
            proposals=proposals,
            freelance=request.user if is_freelance else proposals.freelance,
            client=proposals.client if is_freelance else request.user,
        )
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
                    proposals_id=proposals_id
                )
            else:
                negociation = get_object_or_404(
                    Proposals, 
                    client=request.user, 
                    pk=proposals_negociation_id, 
                    project_id=project_id, 
                    proposals_id=proposals_id
                )

        elif is_freelance:
            negociation = ProposalsNegociation.objects.filter(
            project=project_id,
            proposals=proposals_id,
            freelance=request.user,
        )
        else:
            negociation = ProposalsNegociation.objects.filter(
                project=project_id,
                proposals=proposals_id,
                client=request.user,
        )

        return response.Response(
            ProposalsNegotiationSerializer(negociation, many=True).data,
            status=status.HTTP_200_OK,
        )
    
    def put(self, request, project_id, proposals_id, proposals_negociation_id):
        is_freelance = request.user.role == CustomUser.Roles.FREELANCE
        if is_freelance:
            negociation = get_object_or_404(
                ProposalsNegociation, 
                freelance=request.user, 
                project_id=project_id, 
                proposals_id=proposals_id, 
                pk=proposals_negociation_id
            )
        else:
            negociation = get_object_or_404(
                ProposalsNegociation, 
                client=request.user, 
                project_id=project_id, 
                proposals_id=proposals_id, 
                pk=proposals_negociation_id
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
                ProposalsNegociation, 
                freelance=request.user, 
                project_id=project_id, 
                proposals_id=proposals_id, 
                pk=proposals_negociation_id
            )
        else:
            negociation = get_object_or_404(
                ProposalsNegociation, 
                client=request.user, 
                project_id=project_id, 
                proposals_id=proposals_id, 
                pk=proposals_negociation_id
            )
        negociation.delete()
        return response.Response(
            {"message": f"{negociation.message[:20]}"},
            status=status.HTTP_204_NO_CONTENT,
        )