from django.db import models
from api.models.project import Project
from django.conf import settings
class Contract(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Ouvert"
        IN_PROGRESS = "in_progress", "En cours"
        SUBMITTED = "sudmitted", "Travail soumis"
        REVISION = "revision", "En revision"
        COMPLETED = "completed", "Terminer"
        CANCELLED = "cancelled", "Annuler"
        DISPUTED = "disputed", "En litige"

    project = models.OneToOneField(
        Project, 
        related_name="contract_project", 
        on_delete=models.CASCADE
        )
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        related_name="contract_client", 
        on_delete=models.CASCADE
        )
    freelance = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        related_name="contract_freelance", 
        on_delete=models.CASCADE
        )
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2
        )
    title = models.CharField(
        max_length=300
        )
    description = models.TextField(
        max_length=10000
        )
    deadline = models.DateField(

    )
    deliverables = models.TextField(
        max_length=30000, 
        help_text="Description precise des livrable attendus", 
        default="",
        blank=True
        )
    condition = models.TextField(
        max_length=30000,
        default="", 
        blank=True, 
        help_text="les conditions de ce contract"
        )
    revision_limit = models.PositiveIntegerField(
        default=3
        )
    started_at = models.DateTimeField(
        null=True, 
        blank=True
        )
    submitted_at = models.DateTimeField(
        null=True, 
        blank=True
        )
    completed_at = models.DateTimeField(
        null=True, 
        blank=True
        )
    canceled_at = models.DateTimeField(
        null=True, 
        blank=True
        )
    cliend_accepted = models.BooleanField(
        default=False
        )
    freelance_accepted = models.BooleanField(
        default=False
        )
    status = models.CharField(
        choices=Status.choices, 
        default=Status.OPEN
        )
    created_at = models.DateTimeField(
        auto_now_add=True
        )
    updated_at = models.DateTimeField(
        auto_now=True
        )
    
    def __str__(self):
        return f"Contract {self.title} {self.client} <=> {self.freelance}"