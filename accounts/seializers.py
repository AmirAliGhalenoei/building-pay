from rest_framework import serializers
from django.core.validators import validate_integer

from .models import User
from .validators import validate_iranian_phone



class UserRegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("phone", "first_name", "last_name")
        extra_kwargs = {
            "phone":{"validators":[validate_integer, validate_iranian_phone]}
        }

    def validate_phone(self, value):
        if User.objects.filter(phone=value).exists():
            raise serializers.ValidationError("This phone number is already registered.")
        return value

class VerifyCodeSerializer(serializers.Serializer):
    code = serializers.CharField()

class UserLoginSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("phone",)
        extra_kwargs = {
            "phone":{"validators":[validate_integer, validate_iranian_phone]}
        }

class UserLogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()
    