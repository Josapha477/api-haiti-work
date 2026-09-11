from django.conf import settings
from django.db import models
from api.models.project import Project



class Proposals(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        ACCEPTED = "accepted", "Accepter"
        REJECTED = "rejected", "Refuser"

    project = models.ForeignKey(
        Project, 
        related_name="project_for_proposal", 
        on_delete=models.CASCADE
        )
    freelance = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        related_name="freelance_for_proposal", 
        on_delete=models.CASCADE
        )
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="proposal_for_client"
        )
    message = models.TextField(
        max_length=10000
        )
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2
        )
    deadline = models.DateField(
        blank=True, 
        null=True
        )
    status = models.CharField(
        max_length=20, 
        choices=Status.choices, 
        default=Status.PENDING
        )
    type = models.CharField(
        max_length=30, 
        default="proposals", 
        editable=False
        )
    created_at = models.DateTimeField(
        auto_now_add=True
        )
    updated_at = models.DateTimeField(
        auto_now=True
        )

    class Meta:
        ordering = ["-created_at"]
        unique_together = ("project", "freelance")

    def __str__(self):
        return f"Proposition de {self.freelance} sur {self.project}"