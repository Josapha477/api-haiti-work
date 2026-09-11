from datetime import date
from rest_framework import serializers
from api.models.category import Category
from api.models.project import Project
from account.serializers import UserSerializer
from api.models.proposals import Proposals
from api.models.skills import Skill
from api.serializers.category import CategorySerializer
from api.serializers.skills import SkillSerializer



class ProjectSerializer(serializers.ModelSerializer):
    client = UserSerializer(read_only=True)
    skills = SkillSerializer(many=True, read_only=True)
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        write_only=True,
        source="category"
    )
    skills_ids = serializers.PrimaryKeyRelatedField(
        queryset=Skill.objects.all(),
        many=True,
        write_only=True,
        source="skills"
    )
    class Meta:
        model = Project
        fields = [
            "id", "client", "title", 
            "description", "category", "category_id",
            "type", "budget_min", "budget_max", 
            "hourly_rate", "deadline", "skills", "skills_ids",
            "file", "status", "created_at", 
            "updated_at",
        ]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        proposals = Proposals.objects.filter(project=instance)

        data["proposals"] = [{
            "freelance": {
                "id": proposal.freelance.id,
                "username": proposal.freelance.username,
                },
            "id": proposal.pk,
            "message": proposal.message,
            "price": proposal.price,
            "deadline": proposal.deadline,
            "created_at": proposal.created_at,
            "updated_at": proposal.updated_at,
        } for proposal in proposals]

        return data


    def validate_title(self, value):
        if not value or len(value.strip()) < 10:
            raise serializers.ValidationError("Le titre doit contenir au moins 10 caractères.")
        return value

    def validate_description(self, value):
        leng_value_mininum = 10
        if not value or len(value.strip()) < leng_value_mininum:
            raise serializers.ValidationError(f"La description doit contenir au moins {leng_value_mininum} caractères.")
        return value

    def validate_deadline(self, value):
        if value < date.today():
            raise serializers.ValidationError("La date limite doit être dans le futur.")
        return value

    def validate_skills(self, value):
        if not value or len(value) == 0:
            raise serializers.ValidationError("Veuillez sélectionner au moins une compétence.")
        return value

    def validate(self, attrs):

        budget_min = attrs.get('budget_min')
        budget_max = attrs.get('budget_max')

        if budget_min is None or budget_max is None:
            raise serializers.ValidationError(
                    "Le budget minimum et maximum sont requis pour un projet à prix fixe."
            )
        
        if budget_min > budget_max:
            raise serializers.ValidationError(
                    {'budget_max': "Le budget maximum doit être supérieur au minimum."}
            )

        return attrs

