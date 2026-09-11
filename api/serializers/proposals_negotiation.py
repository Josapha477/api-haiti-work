from rest_framework import serializers
# from account.serializers import UserSerializer
from api.models.proposals_negociation import ProposalsNegociation
# from api.serializers.project import ProjectSerializer
# from api.serializers.proposals import ProposalSerializer



class ProposalsNegotiationSerializer(serializers.ModelSerializer):
    # project = ProjectSerializer(read_only=True)
    # proposals = ProposalSerializer(read_only=True)
    # freelance = UserSerializer(read_only=True)
    # client = UserSerializer(read_only=True)
    class Meta:
        model = ProposalsNegociation
        fields = [
            'id', 'project', 'proposals', 
            'freelance', 'client', 'message', 
            'role', 'type', 'price', 'status', 
            'deadline', 'created_at', 'updated_at'
            ]
        read_only_fields = [
            'project', 'proposals', 'freelance', 
            'client', 'role', 'type', 'status', 
            'created_at', 'updated_at'
            ]

    def validate_message(self, value):
        return value
    

    def validate_price(self, value):
        return value
    

    def validate_deadline(self, value):
        return value