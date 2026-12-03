from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import validate_integer

from .managers import UserManager
from .validators import validate_iranian_phone



class User(AbstractUser):

    phone = models.CharField(
        max_length=11,
        unique=True,
        validators=[validate_integer, validate_iranian_phone]
    )
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    email = None
    username = None

    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    objects = UserManager()

    def __str__(self):
        return f"{self.first_name} {self.last_name}"
    


