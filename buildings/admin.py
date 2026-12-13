from django.contrib import admin

from .forms import BuildingChangeForm
from .models import Building, Membership, Unit

# Register your models here.


class MembershipInlines(admin.TabularInline):
    model = Membership

class UnitInlines(admin.TabularInline):
    model = Unit

@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    form = BuildingChangeForm

    inlines = [MembershipInlines, UnitInlines]
    list_display = ["name"]
    readonly_fields = ("invite_token","slug")

    fieldsets = (
        ("Building Info", {"fields":("name", "address", "plaque", "number_of_units", "slug")}),
        ("Invite & Merchant", {"fields":("merchant_code", "invite_token")}),
    )
