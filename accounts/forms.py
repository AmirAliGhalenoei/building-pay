from django import forms
from django.contrib.auth.forms import (
    UserCreationForm as BaseUserCreationForm,
    UserChangeForm as BaseUserChangeForm
)

from .models import User


class UserCreationForm(BaseUserCreationForm):
    class Meta:
        model = User
        fields = ("phone", "first_name", "last_name", "password1", "password2")

class UserChangeForm(BaseUserChangeForm):
    class Meta:
        model = User
        fields = "__all__"



