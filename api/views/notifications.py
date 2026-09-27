from django.shortcuts import get_object_or_404
from rest_framework import response, status, permissions, views
from api.models.notifications import Notifications
from api.serializers.notifications import NotificationSerializer
from api.permissions.permission_actions import PermissionAction


class NotificationProject:
    MESSAGE = {
        "publiched": "Votre projet est publier avec success attends"
        " les freelances qui vont faire leur proposition, interassigez avec "
        "les discuter, regarder leur profile pour trouver un bon freelance pour ton project.",
        "receive_proposals": f"Vous venez de recevoir une nouvelle proposition sur ton projet"   
    }

    def create_notification_project_publiched(self, project_title):
        pass


    def create_notification_project_receive_proposals(self, project_title, freelance_name, freelance_id):
        pass





class NotificationView(views.APIView):
    permission_classes  = [permissions.IsAuthenticated, PermissionAction]

    def get(self, request, pk=None):
        if pk is not None:
            notifications = get_object_or_404(Notifications, user=request.user, pk=pk)
        else:
            notifications = Notifications.objects.filter(user=request.user)
        return response.Response(
            NotificationSerializer(notifications, many=True if not pk else False).data, 
            status=status.HTTP_200_OK
            )



class NotificationCreate(views.APIView):
    permission_classes = [permissions.IsAuthenticated, PermissionAction]

    def get_object_for_notification(self):
        pass
    
