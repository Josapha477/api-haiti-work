from decimal import Decimal
from django.db import models
import uuid
from django.contrib.auth.models import AbstractUser
from api.models.skills import Skill
from django.conf import settings
from api.models.category import Category
from django.utils import timezone

class CustomUser(AbstractUser):
    class Roles(models.TextChoices):
        FREELANCE = 'freelance', 'Freelance'
        CLIENT = 'client', 'Client'

    id = models.UUIDField(
        primary_key=True, 
        default=uuid.uuid4
        )
    username = models.CharField(
        max_length=150, 
        unique=True, 
        blank=True, 
        null=True
        )
    email = models.EmailField(
        unique=True
        )
    role = models.CharField(
        max_length=20, 
        choices=Roles.choices
        )
    email_verified = models.BooleanField(default=False)
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return f"({self.email}) - {self.role}"
    


class FreelanceProfile(models.Model):

    class Gender(models.TextChoices):
        MALE = "male", "masculin"
        FEMALE = "female", "feminin"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name="freelance_profile",
        help_text="l'autheur du profile"
        )
    avatar = models.ImageField(
        upload_to='freelance_profile_images/', 
        blank=True, 
        null=True
        )
    first_name = models.CharField(
        max_length=100, 
        null=True, 
        blank=True
        )
    last_name = models.CharField(
        max_length=100, 
        null=True, 
        blank=True
        )
    bio = models.TextField(
        blank=True, 
        null=True
        )
    gender = models.CharField(
        choices=Gender.choices, 
        null=True, 
        blank=True
        )
    rating = models.FloatField(
        default=0, 
        help_text="Notes du freelance par projet"
        )
    category = models.ForeignKey(
        Category, 
        on_delete=models.CASCADE, 
        related_name="profile",
        null=True,
        blank=True
        )
    hourly_rate = models.DecimalField(
        blank=True, 
        max_digits=10, 
        decimal_places=2, 
        default=Decimal(0.0)
        )
    year_experience = models.IntegerField(
        default=0
        )
    skills = models.ManyToManyField(
        Skill, 
        related_name='profile'
        )
    phone = models.CharField(
        max_length=30, 
        null=True, 
        blank=True
        )
    balance = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=Decimal(0), 
        blank=True
        )
    ammount_win_total = models.DecimalField(
        max_digits=10,
        default=Decimal(0),
        decimal_places=2,
        blank=True
        )
    completed_project = models.PositiveIntegerField(
        default=0, 
        blank=True
        )
    is_active = models.BooleanField(
        default=True
        )
    reviews = models.PositiveIntegerField(
        default=0, 
        blank=True
        )
    country = models.CharField(
        max_length=30, 
        default="HAITI"
        )
    is_profil_completed = models.BooleanField(
        default=False
        )
    created_at = models.DateTimeField(
        auto_now_add=True
        )
    updated_at = models.DateTimeField(
        auto_now=True
        )

    def __str__(self):
        return f"{self.user.username}'s Freelance Profile"
    


class ClientProfile(models.Model):

    class Gender(models.TextChoices):
        MALE = "male", "masculin"
        FEMALE = "female", "feminin"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name="client_profile"
        )
    avatar = models.ImageField(
        upload_to='client_profile_images/',
        blank=True, 
        null=True
        )
    first_name = models.CharField(
        max_length=100, 
        null=True, 
        blank=True
        )
    gender = models.CharField(
        choices=Gender.choices,
        null=True, 
        blank=True
        )
    last_name = models.CharField(
        max_length=100, 
        null=True, 
        blank=True
        )
    company_name = models.CharField(
        max_length=255, 
        blank=True, 
        null=True
        )
    phone = models.CharField(
        max_length=30, 
        default=""
        )
    project_publiched = models.PositiveIntegerField(
        default=0, 
        blank=True
        )
    depence_total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal(0), 
        blank=True
        )
    website = models.URLField(
        blank=True,
        null=True
        )
    bio = models.TextField(
        blank=True, 
        null=True
        )
    created_at = models.DateTimeField(
        auto_now_add=True
        )
    updated_at = models.DateTimeField(
        auto_now=True
        )

    def __str__(self):
        return self.user.username
    

class PortfolioItem(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name="portfolio"
        )
    title = models.CharField(
        max_length=255
        )
    description = models.TextField(
        max_length=10000
        )
    image = models.ImageField(
        upload_to='portfolio_images/'
        )
    link = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class BaseCode(models.Model):
    code_hash = models.CharField(
        max_length=130
        )
    attempts = models.PositiveSmallIntegerField(
        default=0
        )
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(
        default=timezone.now
        )
    class Meta:
        abstract = True


class VerifycationCode(BaseCode):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="email_verification"
        )
    def __str__(self):
        return f"Verification code by {self.user.username} role : {self.user.role}"



class ForgotPasswordCode(BaseCode):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="password_reset_code"
        )
    reset_token_hash = models.CharField(max_length=200,blank=True, null=True)
    def __str__(self):
        return f"Forgot password code by {self.user.username} role : {self.user.role}"




