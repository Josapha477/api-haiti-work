from django.db import models
from api.models.category import Category
from api.models.skills import Skill
from django.conf import settings




class Project(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "bouillont"
        OPEN = "open", "Ouvert"
        IN_PROGRESS = "in_progress", "En cours"
        COMPLETED = "completed", "Terminer"
        CANCELLED = "cancelled", "Annuler"

    class Type(models.TextChoices):
        FIXED = "fixed", "Prix fixe"
        HOURLY = "hourly", "Taux horaire"

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        related_name="project_for_client", 
        on_delete=models.CASCADE
        )
    title = models.CharField(
        max_length=255, 
        default=""
        )
    description = models.TextField(
        max_length=30000,
        help_text="Description du projet"
    )
    category = models.ForeignKey(
        Category, 
        related_name="category_for_project", 
        on_delete=models.SET_NULL, 
        null=True
        )
    type = models.CharField(
        max_length=20, 
        choices=Type.choices, 
        default=Type.FIXED
        )
    budget_min = models.DecimalField(
        max_digits=10, 
        decimal_places=2
        )
    budget_max = models.DecimalField(
        max_digits=10, 
        decimal_places=2
        )
    hourly_rate = models.DecimalField(
        max_digits=8, 
        decimal_places=2, 
        null=True, 
        blank=True
        )
    deadline = models.DateField(
        blank=True, 
        null=True,
        help_text="La date de livraison du projet"
        )
    skills = models.ManyToManyField(
        Skill, 
        related_name="skills_for_project", 
        blank=True
        )
    file = models.FileField(
        upload_to="file/%Y/%m/%d", 
        blank=True
        )
    status = models.CharField(
        max_length=25, 
        choices=Status.choices, 
        default=Status.OPEN
        )
    created_at = models.DateTimeField(
        auto_now_add=True
        )
    updated_at = models.DateTimeField(
        auto_now=True
        )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title}"