from rest_framework.serializers import ModelSerializer
from account.serializers import UserSerializer
from api.models.messages import Message
from api.serializers.contract import ContractSerializer

class MessageSerializer(ModelSerializer):
    contract = ContractSerializer(read_only=True)
    sender = UserSerializer(read_only=True)
    recipient = UserSerializer(read_only=True)
    class Meta:
        model = Message
        fields = ['contract', 'sender', 'recipient', 'status', 'content', 'created_at', 'updated_at']
        read_only_fields = ['contract', 'sender', 'recipient', 'status']

    def validate_content(self, value):
        return value
    
