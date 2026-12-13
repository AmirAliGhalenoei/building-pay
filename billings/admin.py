from django.contrib import admin

from .models import Bill, BillPayment
# Register your models here.

@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = ["title", "building", "id"]

@admin.register(BillPayment)
class BillAdmin(admin.ModelAdmin):
    list_display = ["bill", "unit",  "status"]
