from rest_framework import serializers
from account.serializers import UserSerializer
from api.models.litiges import Litiges, PieceJointe, MessageLitige
from api.serializers.contract import ContractSerializer



class Litigeserializer(serializers.ModelSerializer):
    opened_by = UserSerializer(read_only=True)
    contract = ContractSerializer(read_only=True)
    class Meta:
        model = Litiges
        fields = (
            "opened_by", "contract", "title", 
            "description", "status", "reason", 
            "client_accepted", "freelance_accepted",
            "created_at", "updated_at", "resolved_at"
                  )
        read_only_fields = ['opened_by', 'contract', 'status', 'resolved_at']

    def validate_title(self, value):
        return value
    
    def validate_description(self, value):
        return value
    
    def validate_reason(self, value):
        return value


class PieceJointeSerializer(serializers.ModelSerializer):
    litige = Litigeserializer(read_only=True)
    sender = UserSerializer(read_only=True)
    recipient = UserSerializer(read_only=True)
    class Meta:
        model = PieceJointe
        fields = ("litige", "sender", "recipient", "message", "created_at", "updated_at")
        read_only_fields = ['litige', 'sender', 'recipient']


    def validate_message(self, value):
        return value
    
    

class MessageLitigeSerializer(serializers.ModelSerializer):
    litige = Litigeserializer(read_only=True)
    send_by = UserSerializer(read_only=True)
    class Meta:
        model = MessageLitige
        fields = ("litige", "send_by", "file", "message", "upload_date", "updated_at")
        read_only_fields = ['litige', 'send_by']

    def validate_file(self, value):
        return value
    
    def validation_message(self, value):
        return value
    