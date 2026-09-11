from decimal import Decimal
from django.db import models
from django.conf import settings
from api.models.contract import Contract 



class Litiges(models.Model):
    class Status(models.TextChoices):
        OPEN = "Open", "Ouvert"
        CLIENT_REFUSED = "client refused", "Refuse par le client"
        FREELANCE_REFUSED = "freelance refused", "Refuser par le freelance"
        ADMIN_INAPPCETED = "admin inaccepted", "Refuser par l'admin"
        ACCEPTED = "accepted", "accepter par les deux parties"
        ADMIN_RESOLVED = "admin resolved", "Resolu par l'admin"

    class Reason(models.TextChoices):
        NOT_DELIVERY = "not_delivery", "Pas de livraison"
        POOR_QUALITY = "poor_quality", "Qualite insuffisante"
        MISSED_DEADLINE = "mised_deadline", " Date de livraison depassee"
        PAYMENT_ISSUE = "payment_issue", "Probleme de paiement"
        CONTRACT_VIOLATION = "contract_violation", "Violation du contrat"
        OTHER = "other", "Autre"

    opened_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="litige_for_user"
        )
    contract = models.ForeignKey(
        Contract, 
        on_delete=models.CASCADE, 
        related_name="litige_for_contract"
        )
    title = models.CharField(
        default="", 
        null=True, 
        max_length=255
        )
    description = models.TextField(
        default="", 
        max_length=20000
        )
    status = models.CharField(
        choices=Status.choices, 
        default=Status.OPEN
        )
    reason = models.CharField(
        choices=Reason.choices, 
        default=Reason.OTHER, 
        max_length=100
        )
    client_accepted = models.BooleanField(
        default=False
        )
    freelance_accepted = models.BooleanField(
        default=False
        )
    resolved_at = models.DateTimeField(
        null=True, 
        blank=True
        )
    created_at = models.DateTimeField(
        auto_now_add=True
        )
    updated_at = models.DateTimeField(
        auto_now=True
        )

    def __str__(self):
        return f"Litige #{self.pk} - Contract #{self.contract.pk} ouvrir par {self.opened_by.username} role {self.opened_by.role}"

    

class MessageLitige(models.Model):
    litige = models.ForeignKey(
        Litiges, 
        on_delete=models.CASCADE, 
        related_name="litige_for_contract"
        )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="sender_message_litige"
        )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recipient_message_litige"
    )
    message = models.TextField(
        max_length=2000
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
        return f"{self.sender.username} envoie {self.message[:50]}... le {self.created_at}"



class PieceJointe(models.Model):
    litige = models.ForeignKey(
        Litiges, 
        on_delete=models.CASCADE, 
        related_name="piece_jointe_for_litige"
        )
    send_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="sender_file"
        )
    file = models.FileField(
        upload_to="litiges/%Y/%m/%d/"
        )
    message = models.TextField(
        max_length=500, 
        blank=True, 
        default=""
        )
    upload_date = models.DateTimeField(
        auto_now_add=True
        )
    updated_date = models.DateTimeField(
        auto_now=True
        )

    def __str__(self):
        return f"{self.file.name} envoie par {self.send_by.username} - role {self.send_by.role}"