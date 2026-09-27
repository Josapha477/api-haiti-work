from django.db import models
from django.conf import settings
from api.models.contract import Contract



class Payment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "En cours"
        ESCROW = "escrow", "Argent sequestrer"
        HELD = "held", "En attente de validation client"
        RELEASED = "released", "Debloquer par le client"
        PAID = "paid", "Payer au freelance"
        FAILED = "failed", "Echec du virement"
        REFUNDED = "refunded", "Rembourser au client"
        CANCELLED = "cancelled", "Contract annuler"


    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="payment_client"
        )
    contract = models.ForeignKey(
        Contract,
        on_delete=models.PROTECT,
        related_name="payment_contract"
        )
    amount = models.DecimalField(
        max_digits=10, 
        decimal_places=2
        )
    order_id = models.CharField(
            max_length=100,
            unique=True
        )
    transaction_id = models.CharField(
            max_length=200,
            unique=True,
            null=True,
            blank=True
        )
    paid_at = models.DateTimeField(
            null=True,
            blank=True
        )
    currency = models.CharField(
        max_length=10, 
        default="HTG"
        )
    status = models.CharField(
        max_length=50, 
        choices=Status.choices, 
        default=Status.PENDING
        )
    created_at = models.DateTimeField(
        auto_now_add=True
        )
    updated_at = models.DateTimeField(
        auto_now=True
        )

    def __str__(self):
        return f"{self.amount} {self.currency} - {self.status} payer par le client {self.client.username}"