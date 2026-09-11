from django.db import models
from django.conf import settings


class Notifications(models.Model):
    class Status(models.TextChoices):
        READ = "read", "Read"
        UNREAD = "unread", "Unread"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="notification_user"
        )
    title = models.CharField(
        max_length=300, 
        default="", 
        blank=True
        )
    content = models.TextField(
        default="", 
        blank=True
        )
    link = models.URLField(
        default="", 
        blank=True
        )
    status = models.CharField(
        choices=Status.choices, 
        default=Status.UNREAD
        )
    created_at = models.DateTimeField(
        auto_now_add=True
        )

    def __str__(self) -> str:
        return f"Notifications de {self.user}"
    



