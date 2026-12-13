from django.db import models
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db.models import Sum

from django_jalali.db import models as jmodels

from buildings.models import Building, Membership, Unit
# Create your models here.


User = get_user_model()


class Bill(models.Model):
    class Kind(models.TextChoices):
        CHARGE ="charge", "شارژ"
        WATER ="water", "آب"
        GAS ="gas", "گاز"
        ELECTRICITY ="electricity", "برق"
        OTHER ="other", "موارد متفرقه"

    class PaymentType(models.TextChoices):
        PERUNIT ="perunit", "به ازای هر واحد", 
        PERRESIDENT ="perresident", "به ازای هر ساکن"

    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name="bills")
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name="bills")
    kind = models.CharField(max_length=17, choices=Kind.choices)
    payment_type = models.CharField(max_length=15, choices=PaymentType.choices)
    title = models.CharField(max_length=120)
    content = models.TextField(max_length=256, null=True, blank=True)
    total_amount = models.BigIntegerField(validators=[MinValueValidator(100000)])

    objects = jmodels.jManager()
    date = jmodels.jDateField()

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created"]
        indexes = [
            models.Index(fields=["building", "date"]),
        ]

    def clean(self):
        if self.user.id and self.building.id:
            if not Membership.objects.filter(user=self.user, building=self.building, role=Membership.Role.Manager).exists():
                raise ValidationError("The user is not a member of this building or does not have the necessary access.")

    def __str__(self):
        return self.title
          
class BillPayment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "درانتظار پرداخت"
        PAID = "paid", "پرداخت موفق"
        FAILED = "failed", "ناموفق"
        REFUNDED = "refunded", "بازگردانده شده"

    bill = models.ForeignKey(Bill, on_delete=models.CASCADE, related_name="bill_payments")
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name="payment_bills")
    unit = models.ForeignKey(Unit, on_delete=models.PROTECT, related_name="unit_payments")
    amount = models.BigIntegerField(validators=[MinValueValidator(100000)], null=True, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)

    paid_at = jmodels.jDateTimeField(null=True, blank=True)
    gateway_ref = models.CharField(max_length=128, blank=True, default="")

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
