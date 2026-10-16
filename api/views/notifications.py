from django.shortcuts import get_object_or_404
from rest_framework import response, status, permissions, views
from api.models.notifications import Notifications
from api.serializers.notifications import NotificationSerializer
from api.permissions.permission_actions import PermissionAction




class NotificationView(views.APIView):
    permission_classes  = [permissions.IsAuthenticated, PermissionAction]

    def get(self, request, notification_id=None):
        if notification_id is not None:
            notifications = get_object_or_404(Notifications, user=request.user, pk=notification_id)
        else:
            notifications = Notifications.objects.filter(user=request.user)
        return response.Response(
            NotificationSerializer(notifications, many=True if not notification_id else False).data, 
            status=status.HTTP_200_OK
        )


