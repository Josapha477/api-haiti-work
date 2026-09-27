from django.conf import settings
from django.db import models
from api.models.project import Project
from api.models.proposals import Proposals


class ProposalsNegotiation(models.Model):

    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        ACCEPTED = "accepted", "Accepter"
        REJECTED = "rejected", "Refuser"

    project = models.ForeignKey(
        Project, 
        on_delete=models.CASCADE, 
        related_name="proposals_negotiation_project"
        )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="proposals_negotiation_sender"
        )
    proposals = models.ForeignKey(
        Proposals, 
        on_delete=models.CASCADE, 
        related_name="negotiation"
        )
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="negociation_client"
        )
    freelance = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="negociation_freelance"
        )
    message = models.TextField(
        help_text="message pour la negociation"
    )
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2
        )
    status = models.CharField(
        max_length=30, 
        choices=Status.choices, 
        default=Status.PENDING
        )
    type = models.CharField(
        max_length=30, 
        default="proposals_negotiation", 
        editable=False
        )
    deadline = models.DateField(
        blank=True, 
        null=True
        )
    created_at = models.DateTimeField(
        auto_now_add=True
        )
    updated_at = models.DateTimeField(
        auto_now=True
        )


    def __str__(self):
        return f"Negociation {self.message} {self.freelance} <=> {self.client}"
