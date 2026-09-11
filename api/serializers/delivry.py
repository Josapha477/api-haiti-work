from account.serializers import UserSerializer
from api.models.delivry import Delivry
from rest_framework import serializers
from api.serializers.contract import ContractSerializer
from api.serializers.project import ProjectSerializer



class DelivrySerializer(serializers.ModelSerializer):
    contract = ContractSerializer(read_only=True)
    project = ProjectSerializer(read_only=True)
    client = UserSerializer(read_only=True)
    freelance = UserSerializer(read_only=True)
    class Meta:
        model = Delivry
        fields = (
            "id", "project", "contract", "client", "freelance", "title", "description", "file", "url",
            "status", "client_feedback", "created_at", "updated_at"
        )
        read_only_fields = ['contract', 'project', 'client', 'freelance', 'status']

        
    


