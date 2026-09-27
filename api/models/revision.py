from django.conf import settings
from django.db import models
from api.models.contract import Contract


class Revision(models.Model):

    class Status(models.TextChoices):
        REQUESTED = "requested", "Demandee"
        IN_PROGRESS = "in_progress", "En cours"
        SUBMITTED = "submitted", "Soumise"
        ACCEPTED = "accepted", "Acceptee"
        REJECTED = "rejected", "Refusee"

    contract = models.ForeignKey(
        Contract,
        on_delete=models.CASCADE,
        related_name="revision_contract"
    )
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="revision_client"
    )
    description = models.TextField(
        max_length=30000
    )
    status = models.CharField(
        choices=Status.choices,
        default=Status.REQUESTED
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


