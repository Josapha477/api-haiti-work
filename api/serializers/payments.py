from rest_framework.serializers import ModelSerializer
from api.models.payments import Payment


class PaymentSerializer(ModelSerializer):
    class Meta:
        model = Payment
        fields = ("id", "client", "contract", "amount", "currency", "status", "created_at", "updated_at")
        read_only_fields = ['client', 'contract', 'status']

    def validate_amount(self, value):
        return value
    
