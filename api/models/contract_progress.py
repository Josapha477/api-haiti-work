from django.db import models
from django.conf import settings




class ContractProgress(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "brouillon"
        PUBLICHED = "publiched", "publier"

    freelance = models.ForeignKey(
            settings.AUTH_USER_MODEL,
            on_delete=models.CASCADE,
            related_name="contract_progress_freelance"
        )
    client = models.ForeignKey(
            settings.AUTH_USER_MODEL,
            on_delete=models.CASCADE,
            related_name="contract_progress_client"
        )
    description = models.TextField(
            max_length=5000,
            help_text="Ce qui a ete terminer"
        )
    status = models.CharField(
        choices=Status.choices, 
        default=Status.PUBLICHED
        )
    link = models.URLField(
        null=True, 
        blank=True
        )
    seen_by_client = models.BooleanField(
        default=False
        )
    seen_at = models.DateTimeField(
        null=True, 
        blank=True
        )
    client_comment = models.TextField(
        max_length=2000, 
        default="",
        blank=True
        )
    freelance_read_at = models.DateTimeField(
        null=True, 
        blank=True
        )
    created_at = models.DateTimeField(
        auto_now_add=True
        ) 

    class Meta:
        ordering = ["-created_at"]
