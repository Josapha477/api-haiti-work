from rest_framework import serializers
from account.serializers import UserSerializer
from api.models.project import Project
from api.models.category import Category
from api.models.proposals import Proposals
from api.models.skills import Skill
from api.serializers.category import CategorySerializer
from api.serializers.skills import SkillSerializer
from account.models import ClientProfile, CustomUser
from account.serializers import ClientProfileSerializer



class MarketplaceProjectSerializer(serializers.ModelSerializer):
    skills = SkillSerializer(many=True)
    class Meta:
        model = Project
        fields = [
            "id", "client", "title", "description", 
            "skills", "budget_min", "budget_max", "deadline",
             "created_at", "updated_at"
            ]
        read_only_fields = [
            "client", "title", 
            "description", "skills", 
            "budget_min", "budget_max"
            ]
        
    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['proposals_count'] = instance.project_for_proposal.all().count()
        return data




class MarketplaceProjectsSerializerDetail(serializers.ModelSerializer):
    client = UserSerializer(read_only=True)
    skills = SkillSerializer(read_only=True, many=True)
    category = CategorySerializer(read_only=True)
    class Meta:
        model = Project
        fields = [
            "id", "client", "title", "description", "category",
            "budget_min", "budget_max", "hourly_rate", "skills",
            "deadline", "file", "created_at", "updated_at", "type",
        ]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        profile = ClientProfile.objects.get(user=instance.client.id)

        data['profile'] = {
            "first_name": profile.first_name
        }

        data['proposals_count'] = instance.project_for_proposal.all().count()
        data["already_applied"] = self.get_proposals_freelance(instance, self.context.get("request"))
        return data
    
    def get_proposals_freelance(self, queryset, request):
        if not request.user.is_authenticated or request.user.role == CustomUser.Roles.CLIENT:
            return None
        return Proposals.objects.filter(project=queryset, freelance=request.user).exists()