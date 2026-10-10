from rest_framework import serializers
from api.models.contract_progress import ContractProgress


class ContractProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContractProgress
        fields = [
            "freelance", 
            "client", 
            "description", 
            "link", 
            "seen_by_client", 
            "seen_at", 
            "status",
            "client_comment",
            "freelance_read_at",
            "created_at",
            "updated_at",
            ]

    def validate_description(self, value):
        return value