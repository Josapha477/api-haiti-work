from rest_framework import serializers
from account.models import CustomUser
from api.models.proposals import Proposals
from api.serializers.project import ProjectSerializer


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'role']



class ProposalSerializer(serializers.ModelSerializer):
    freelance = UserSerializer(read_only=True)
    client = UserSerializer(read_only=True)
    project = ProjectSerializer(read_only=True)
    
    class Meta:
        model = Proposals
        fields = (
            'id', 'project', 'freelance',
            'client', 'message', 'price', "type",
            'deadline', 'status', 
            'created_at', 'updated_at'
            )
        read_only_fields = ('project', 'freelance', 'client', 'status', 'created_at', 'type')


    def validate_description(self, value):
        if not value or len(value.strip()) < 20:
            raise serializers.ValidationError("Le message doit contenir au moins 20 caractères.")
        return value
    

    def validate_price(self, value):
        if not value or value <= 0:
            raise serializers.ValidationError("Veuillez entrer un prix valide.")
        return value
    

    def validate_deadline(self, value):
        return value


class ProposalsSerializerDetail(serializers.ModelSerializer):
    class Meta:
        model = Proposals
        fields = [
            
        ]