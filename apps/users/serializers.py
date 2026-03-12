from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Address

User = get_user_model()


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = [
            "id", "full_name", "phone", "street",
            "city", "district", "postal_code", "is_default",
        ]


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["id", "first_name", "last_name", "email", "phone", "password"]

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class UserSerializer(serializers.ModelSerializer):
    addresses = AddressSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = [
            "id", "first_name", "last_name", "email",
            "phone", "role", "date_joined", "addresses",
        ]
        read_only_fields = ["role", "date_joined"]


class PublicUserSerializer(serializers.ModelSerializer):
    """Minimal user info — safe to embed in reviews, orders, etc."""
    class Meta:
        model = User
        fields = ["id", "first_name", "last_name"]
