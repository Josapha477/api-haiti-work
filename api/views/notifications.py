from django.shortcuts import get_object_or_404
from rest_framework import response, status, permissions, views
from api.models.notifications import Notifications
from api.serializers.notifications import NotificationSerializer
from api.permissions.permission_actions import PermissionAction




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
    
