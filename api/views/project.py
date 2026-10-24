from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from  rest_framework import permissions, response, status
from account.models import CustomUser
from api.models.project import Project
from api.models.proposals import Proposals
from api.serializers.project import ProjectSerializer
from api.serializers.proposals import ProposalSerializer
from api.permissions.permission_actions import PermissionAction
from api.tasks import create_notification_after_creation_project_task



class MyProjectView(APIView):
    permission_classes = [permissions.IsAuthenticated, PermissionAction]
    def get(self, request, project_id=None):
        if project_id is not None:
            projects = get_object_or_404(Project, client=request.user, pk=project_id)
        else:
            projects = Project.objects.filter(client=request.user)
        return response.Response(
                ProjectSerializer(projects, many=True if not project_id else False).data,
                status=status.HTTP_200_OK,
        )


    def post(self, request):
        if request.user.role != CustomUser.Roles.CLIENT:
            return response.Response(
                {'detail': "Seuls les clients peuvent publier des projets."},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = ProjectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        project = serializer.save(client=request.user)
        create_notification_after_creation_project_task.delay(project.pk) # type: ignore
        return response.Response(ProjectSerializer(project).data, status=status.HTTP_201_CREATED)
    

    def put(self, request, project_id):
        project = get_object_or_404(Project, client=request.user, pk=project_id)
        if project.status != Project.Status.DRAFT or Project.Status.OPEN:
            return response.Response({"detail": "Vous ne pouvez pas mettre a jour ce projet."}, status=status.HTTP_409_CONFLICT)
        serializer = ProjectSerializer(project, data=request.data)
        serializer.is_valid(raise_exception=True)
        project_updated = serializer.save()
        return response.Response(ProjectSerializer(project_updated).data, status=status.HTTP_200_OK)


    def delete(self, request, project_id):
        project = get_object_or_404(Project, client=request.user, pk=project_id)
        if project.status != Project.Status.DRAFT or Project.Status.OPEN:
            return response.Response({"detail": "Vous ne pouvez pas supprimer ce projet."}, status=status.HTTP_409_CONFLICT)
        project.delete()
        return response.Response({"message": f"le project {project.title} supprimer avec success."})


class MyProjectProposalsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, project_id, proposals_id=None):
        
        if proposals_id is not None:
            proposals = get_object_or_404(
                Proposals.objects.select_related('project',).only(
                    "project__id",
                    "project__title"
                    ),
                client=request.user, 
                project=project_id, 
                pk=proposals_id
            )
        else:
            proposals = Proposals.objects.filter(client=request.user, project=project_id)
        return response.Response(
            ProposalSerializer(proposals, many=False if proposals_id is not None else True).data,
            status=status.HTTP_200_OK
        )   
