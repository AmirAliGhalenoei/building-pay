import secrets
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


def generate_invite_token():
    return secrets.token_urlsafe(64)

def generate_slug():
    return secrets.token_hex(8)


class Building(models.Model):
    name = models.CharField(max_length=80)
    address = models.TextField(max_length=256)
    plaque = models.CharField(max_length=80)
    number_of_units = models.IntegerField()

    merchant_code = models.CharField(max_length=64)
    invite_token = models.CharField(
        max_length=86,
        unique=True,
        editable=False,
        db_index=True,
        default=generate_invite_token
    )

    slug = models.SlugField(max_length=80, unique=True, default=generate_slug)

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["name", "address", "plaque"], name="unique_building_identity"),
        ]

class Membership(models.Model):

    class Role(models.TextChoices):
        Manager = "manager", "مدیر"
        Resident = "resident", "ساکن"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="member_ships")
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name="building_member_ships")
    unit = models.ForeignKey("Unit", on_delete=models.SET_NULL, related_name="unit_member_ships", null=True, blank=True)
    role = models.CharField(max_length=8, choices=Role.choices)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "unit", "role"],
                name="unique_membership_per_user_unit_role",
            )
        ]

    def __str__(self):
        return str(self.id)

class Unit(models.Model):
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name="building_units")
    number = models.CharField(max_length=80)
    floor = models.IntegerField(null=True, blank=True)
    number_of_people = models.IntegerField()

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("building", "number")
        ordering = ["building", "floor", "number"]

    def __str__(self):
        return f"{self.number} | {self.floor}"        