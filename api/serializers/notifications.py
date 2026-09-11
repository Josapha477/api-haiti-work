from rest_framework.serializers import ModelSerializer
from api.models.notifications import Notifications


class NotificationSerializer(ModelSerializer):

    class Meta:
        model = Notifications
        fields = ("id", "user", "title", "content", "link", "status", "created_at")
        read_only_fields = ['user', 'status']
        