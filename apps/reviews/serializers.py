from rest_framework import serializers
from .models import Review
from apps.users.serializers import PublicUserSerializer


class ReviewSerializer(serializers.ModelSerializer):
    user = PublicUserSerializer(read_only=True)

    class Meta:
        model = Review
        fields = [
            "id", "user", "product", "rating", "comment",
            "is_verified_purchase", "created_at",
        ]
        read_only_fields = ["user", "is_verified_purchase", "created_at"]

    def validate_rating(self, value):
        if not 1 <= value <= 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value
