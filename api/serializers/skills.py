from rest_framework.serializers import ModelSerializer
from api.models.skills import Skill


class SkillSerializer(ModelSerializer):
    class Meta:
        model = Skill
        fields = ("id", "name", "description", "category")
        read_only_fields = ['category']

