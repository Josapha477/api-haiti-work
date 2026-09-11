from django.conf import settings
from django.db import models
from api.models.contract import Contract
from django.core.validators import MinValueValidator, MaxValueValidator



class Review(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="author_for_review"
    )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recipient_for_review"
    )
    contract = models.ForeignKey(
        Contract, on_delete=models.CASCADE,
        related_name="contract_for_review"
    )
    note = models.PositiveIntegerField(
       validators=[MinValueValidator(1), MaxValueValidator(5)],
       default=2
    )
    review = models.TextField(
        max_length=2000
        )
    created_at = models.DateTimeField(
        auto_now_add=True
        )
    updated_at = models.DateTimeField(
        auto_now=True
        )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["author", "contract"],
                name="unique_review_for_author_contract"
            )
        ]