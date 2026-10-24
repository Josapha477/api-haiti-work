from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from api.models.category import Category
from api.models.skills import Skill
from api.serializers.category import CategorySerializer
from api.serializers.skills import SkillSerializer
from .models import CustomUser
from .models import ClientProfile
from .models import FreelanceProfile
from .models import PortfolioItem
from django.db import transaction
from .tasks import send_email_verification
from django.contrib.auth.password_validation import validate_password


def get_token_refresh(user):
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }



class ClientProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClientProfile
        fields = [
            "id", "user", "avatar", "first_name", 
            "last_name", "gender", "company_name", "phone", "project_publiched",
            "depence_total", "website", "bio", "created_at", "updated_at"
        ]



class FreelanceProfileSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    skills = SkillSerializer(read_only=True, many=True)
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
        model = FreelanceProfile
        fields = [
            "id", "first_name", 
            "last_name", "avatar",
            "bio", "gender", "rating",
            "category", "category_id", "hourly_rate",
            "year_experience", "skills","skills_ids",
            "phone", "balance", "ammount_win_total",
            "is_active", "country", "is_profil_completed",
            "created_at", "updated_at"
            ]
        read_only_fields = [
            "rating", "balance", 
            "ammount_win_total", 
            "is_profil_completed",
            "created_at", "updated_at"
            ]

class ClientProfileProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClientProfile
        fields = ["avatar", "first_name", "last_name", "company_name", "bio"]



class UserSerializer(serializers.ModelSerializer):
    client_profile = ClientProfileProjectSerializer(read_only=True)
    class Meta:
        model = CustomUser
        fields = ("id", "username", "role", "client_profile")



class RegisterSerializer(serializers.ModelSerializer):
    username = serializers.CharField()
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True, min_length=8)
    email_verified = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = CustomUser
        fields = ("id", "username", "email", "role", "email_verified", "password", "confirm_password")

    def validate_email(self, value):
        if CustomUser.objects.filter(email=value).exists():
            raise serializers.ValidationError({
                "email": "gmail non valide"
            })
        return value
    
    
    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({
                "confirm_password": "Les mot de passe ne correspond pas."
            })
        if not attrs["role"]:
            raise serializers.ValidationError({
                "role": "Il faut choisir un role pour enregistrer."
            })
        return attrs
    
    
    def create(self, validated_data):
        validated_data.pop("confirm_password")
        with transaction.atomic():
            user = CustomUser.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data['password'],
            role=validated_data["role"],
        )
            self.create_profile_user(user)
            transaction.on_commit(lambda:send_email_verification.delay(user.pk)) # type: ignore
            return user


    def create_profile_user(self, user):
        if user.role == CustomUser.Roles.FREELANCE:
            FreelanceProfile.objects.create(user=user)
        else:
            ClientProfile.objects.create(user=user)
        return user
    
    

class PortfolioItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = PortfolioItem
        fields = '__all__'




class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
      def validate(self, attrs):

        data = super().validate(attrs)
        data['user'] = { # type: ignore
	    "id": self.user.id, # type: ignore
        "username": self.user.username, # type: ignore
        "role": self.user.role,  # type: ignore
        "email": self.user.email, # type: ignore
        "email_verified": self.user.email_verified # type: ignore
   }
        return data



class ProfilePublicFreenlanceSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    skills = SkillSerializer(read_only=True, many=True)
    class Meta:
        model = FreelanceProfile
        fields = [
            "id", "first_name", 
            "last_name", "avatar",
            "bio", "gender", "rating",
            "category", "hourly_rate",
            "year_experience", "skills",
            "country", "created_at"
        ]
    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["reviews"] = 10
        data["completed_projects"] = 5
        return data


class ProfilePublicClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClientProfile
        fields = ["avatar", "first_name", "last_name", "company_name", "bio", "created_at", "updated_at"]



class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()


class VerificationForgotPasswordCodeSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField()

    def validate(self, attrs):
        if not attrs['code'].isdigit() or len(attrs["code"]) != 6:
            raise serializers.ValidationError({"code": "Le code doit contenir 6 chiffres"})
        return attrs



class ResetPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()
    reset_token = serializers.CharField()
    password = serializers.CharField()
    confirm_password = serializers.CharField()

    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError("Les mots de passes ne correspond pas.")
        validate_password(attrs["password"])
        return attrs
    

class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField()
    new_password = serializers.CharField()
    new_confirm_password = serializers.CharField()

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_confirm_password"]:
            raise serializers.ValidationError("Les mots de passe ne correspond pas.")
        validate_password(attrs["new_password"])
        return attrs


class VerifyEmailCodeSerializer(serializers.Serializer):
    code = serializers.CharField()

    def validate(self, attrs):
        if not attrs["code"].isdigit() or len(attrs["code"]) != 6:
            raise serializers.ValidationError({"code": "Envoyer un code valide."})
        return attrs