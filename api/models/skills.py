from django.db import models
from api.models.category import Category


class Skill(models.Model):
    name = models.CharField(
        max_length=100, 
        unique=True
        )
    description = models.TextField(
        blank=True, 
        null=True
        )
    category = models.ForeignKey(
            Category,
            on_delete=models.CASCADE,
            related_name="skills_for_category"
    )

    def __str__(self):
        return self.name