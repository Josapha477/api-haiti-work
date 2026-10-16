from rest_framework import serializers
from api.models.reviews import Review
from account.models import CustomUser



class ReviewUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = [
            "id",
            "username",
            "role",
        ]


class ReviewSerializer(serializers.ModelSerializer):
    author = ReviewUserSerializer(read_only=True)
    recipient = ReviewUserSerializer(read_only=True)
    class Meta:
        model = Review
        fields = (
            "id", "author", "recipient", "contract", "note", "review", "created_at", "updated_at",
        )
        read_only_fields = ['author', 'recipient', 'contract']

    def validate_note(self, value):
        return value
    

    def validate_avis(self, value):
        return value




