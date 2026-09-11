from django.db import models
from api.models.contract import Contract
from django.conf import settings


class Message(models.Model):
    class Status(models.TextChoices):
        READ = "read", "Lire"
        UNREAD = "unread", "Pas encore lire"

    contract = models.ForeignKey(
        Contract, 
        on_delete=models.CASCADE, 
        related_name="message_for_contract"
        )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="sender_message"
        )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="recipient_message"
        )
    status = models.CharField(
        choices=Status.choices, 
        default=Status.UNREAD
        )
    content = models.TextField(
        default="", 
        max_length=10000
        )
    created_at = models.DateTimeField(
        auto_now_add=True
        )
    updated_at = models.DateTimeField(
        auto_now=True
        )


    def __str__(self):
        return f"Message de {self.sender} pour {self.recipient} le {self.created_at}"