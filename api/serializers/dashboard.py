from rest_framework import serializers
from api.models.project import Project
from api.models.proposals import Proposals
from api.models.proposals_negociation import ProposalsNegotiation
from api.serializers.proposals import ProposalSerializer
from api.serializers.proposals_negotiation import ProposalsNegotiationSerializer


class DashboardSerializerNegotiation(serializers.ModelSerializer):
    class Meta:
        model = ProposalsNegotiation
        fields = ["id", "client", "freelance", "sender", "proposals", "project", "status", "message", "price", "deadline"]


class DashboardFreelanceStatsSerializer(serializers.ModelSerializer):
    negotiation = DashboardSerializerNegotiation(
        many=True,
        read_only=True
    )
    class Meta:
        model = Proposals
        fields = [
            "id", 
            "project", 
            "client", 
            "negotiation",
            "freelance",
            "message",
            "price", 
            "deadline",  
            "status", 
            "created_at", 
            "updated_at"
            ]
        


class DashboardClientStartSerializer(serializers.ModelSerializer):
   
    negotiation = DashboardSerializerNegotiation(
        many=True,
        read_only=True
    )
    class Meta:
        model = Proposals
        fields = [
            "id", 
            "project", 
            "client", 
            "negotiation",
            "freelance",
            "message",
            "price", 
            "deadline",  
            "status", 
            "created_at", 
            "updated_at"
            ]