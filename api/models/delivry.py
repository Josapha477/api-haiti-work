from django.db import models
from api.models.contract import Contract
from api.models.project import Project
from django.conf import settings


class Delivry(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Brouillon"
        PENDING = "pending", "En cours"
        APPROVED = "approved", "Approuver"
        REJECTED = "rejected", "Rejeter"
        REVISION_REQUESTED = "revision_requested", "Demande de revision"

    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name="delivery"
    )
    contract = models.ForeignKey(
        Contract,
        on_delete=models.CASCADE,
        related_name="delivery_contract",
    )
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="delivery_client"
    )
    freelance = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="delivery_freelance"
    )
    title = models.CharField(
        max_length=200,
        default=""
    )
    description = models.TextField(
        blank=True,
        help_text="Notes sur la livraison",
    )
    file = models.FileField(
        upload_to="delivry/%Y/%m/%d",
        blank=True,
        null=True
    )
    url = models.URLField(
        blank=True, 
        help_text="Lien vers un depots (Github, Drive, etc... )", 
        default=""
        )
    status = models.CharField(
        max_length=20, 
        choices=Status.choices, 
        default=Status.PENDING
        )
    client_feeback = models.TextField(
        blank=True, 
        help_text="Retour du client", 
        default="",
        )
    created_at = models.DateTimeField(
        auto_now_add=True
        )
    reviewed_at = models.DateTimeField(
        null=True, 
        blank=True
        )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.title} - Status : {self.status}"
    
