from rest_framework import views, permissions, response, status
from api.models.proposals import Proposals
from django.db import connection, reset_queries
from api.serializers.dashboard import DashboardClientStartSerializer, DashboardFreelanceStatsSerializer
from api.tasks import hello_world


class DashboardFreelanceView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        reset_queries()

        proposals = Proposals.objects.filter(
            freelance=request.user
            ).prefetch_related(
                "negotiation"
            ).only("negotiation__id", "negotiation__project__id", "negotiation__proposals_id", "negotiation__message")
        serializer = DashboardFreelanceStatsSerializer(proposals, many=True)
        data = serializer.data
        name = "Midley"
        hello_world.delay(name) # type: ignore
        return response.Response(
            data,
            status=status.HTTP_200_OK
        )


class DashboardClientView(views.APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        reset_queries()
        proposals = Proposals.objects.filter(
            client=request.user, 
            ).prefetch_related("negotiation")
        
        serializer = DashboardClientStartSerializer(proposals, many=True).data
        print(len(connection.queries))
        return response.Response(serializer, status=status.HTTP_200_OK)