from rest_framework import views, permissions, response
from api.models.project import Project
from api.models.proposals import Proposals
from api.models.proposals_negociation import ProposalsNegociation
from api.models.contract import Contract



class DashboardFreelanceView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, format=None):
        return response.Response({

        })


class DashboardClientView(views.APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        draft = Project.Status.DRAFT
        open = Project.Status.OPEN
        in_progress = Project.Status.IN_PROGRESS

        projects = Project.objects.filter(client=request.user, status__in=[draft ,open , in_progress])
        
        data = [{
            "id": project.pk,
            "title": project.title,
            "description": project.description,
            "deadline": project.deadline,
            "category": project.category.name, # type: ignore
            "budget_min": project.budget_min,
            "budget_max": project.budget_max,
            "proposals": [{
                    "id": proposal.pk,
                    "title": proposal.message,
                    "negociation": [{"id": negociation.pk, 
                                     "message": negociation.message} 
                                     for negociation in ProposalsNegociation.objects.filter(proposals=proposal, client=request.user)
                                     ]
                }
                 for proposal in Proposals.objects.filter(project=project, client=request.user)
                ]

        } for project in projects]
        return response.Response(data)