import logging

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Bill, BillPayment
from buildings.models import Membership

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Bill, dispatch_uid="generate_billpayment_for_bill")
def generate_billpayment(sender, instance, created, **kwargs):
    if not created:
        return

    building = instance.building

    memberships = list(
        Membership.objects
        .filter(building=building, unit__isnull=False)
        .select_related("user", "unit")
    )

    if not memberships:
        logger.warning(
            "No memberships with unit found for building %s (bill %s)",
            building.pk, instance.pk,
        )
        return

    unit_ids = list({m.unit_id for m in memberships})

    if instance.payment_type == Bill.PaymentType.PERUNIT:
        n = len(unit_ids)
        if not n:
            raise ValidationError("The building has no units.")

        base = instance.total_amount // n
        remainder = instance.total_amount - base * n
        amounts = {
            uid: base + (1 if i < remainder else 0)
            for i, uid in enumerate(unit_ids)
        }

    elif instance.payment_type == Bill.PaymentType.PERRESIDENT:
        unit_people = {
            m.unit_id: (m.unit.number_of_people or 0)
            for m in memberships
        }
        total_people = sum(unit_people.values())
        if total_people == 0:
            raise ValidationError("The number of residents in the building is zero.")

        amounts = {}
        allocated = 0
        for uid, people in unit_people.items():
            share = (instance.total_amount * people) // total_people
            amounts[uid] = share
            allocated += share

        if allocated != instance.total_amount:
            biggest = max(amounts, key=amounts.get)
            amounts[biggest] += instance.total_amount - allocated

    else:
        raise ValidationError("The payment type is invalid.")

    payments = [
        BillPayment(
            bill=instance,
            user=m.user,
            unit=m.unit,
            amount=amounts[m.unit_id],
        )
        for m in memberships
    ]

    with transaction.atomic():
        BillPayment.objects.bulk_create(payments, ignore_conflicts=True)