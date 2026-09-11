from rest_framework import serializers
from api.models.revision import Revision
# from api.serializers.contract import ContractSerializer
# from account.serializers import UserSerializer


class RevisionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Revision
        fields = ["id", "contract", "client", "description", "status", "created_at", "updated_at"]
        read_only_fields = ["contract", "client", "status"]
    
    def validate_description(self, value):
        return value



