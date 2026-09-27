from rest_framework import serializers 
from api.models.contract import Contract



class ContractSerializer(serializers.ModelSerializer):
     
    class Meta:
        model = Contract
        fields = (
            "id", "project", "client", "freelance", "price", "title", "description",
            "deadline", "deliverables", "condition", "revision_limit", "started_at", 
            "submitted_at", "completed_at", "canceled_at", "cliend_accepted", "freelance_accepted", "status", "created_at", 
            "updated_at"
          )
        read_only_fields = ['project', 'client', 'freelance', 'status', 'title', 'description', 'deadline']

        def valiate_title(self, value):
            return value
        

    