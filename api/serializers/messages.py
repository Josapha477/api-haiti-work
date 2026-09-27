from rest_framework import serializers
from account.serializers import UserSerializer
from api.models.contract import Contract
from api.models.messages import Message


class ContractMessage(serializers.ModelSerializer):
    
    class Meta:
        model = Contract
        fields = ["id"]



class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['contract', 'sender', 'recipient', 'status', 'content', 'created_at', 'updated_at']
        read_only_fields = ['contract', 'sender', 'recipient', 'status']

    def validate_content(self, value):
        if not value:
            raise ValueError({"detail": "le content est required"})
        return value
    

    
