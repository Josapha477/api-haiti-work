from django.conf import settings
from django.db import models
from api.models.project import Project
from api.models.proposals import Proposals


class ProposalsNegociation(models.Model):
    class Role(models.TextChoices):
        CLIENT = "client", "Client"
        FREELANCE= "freelance", "Freelance"

    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        ACCEPTED = "accepted", "Accepter"
        REJECTED = "rejected", "Refuser"

    project = models.ForeignKey(
        Project, 
        on_delete=models.CASCADE, 
        related_name="project_for_proposals_negotiation"
        )
    proposals = models.ForeignKey(
        Proposals, 
        on_delete=models.CASCADE, 
        related_name="proposals_for_negociation"
        )
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="client_proposals_negotiation"
        )
    freelance = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="freelance_proposals_negotiation"
        )
    message = models.TextField(
        help_text="message pour la negociation"
    )
    role = models.CharField(
        choices=Role.choices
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
