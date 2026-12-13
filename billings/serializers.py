from rest_framework import serializers

from .models import Bill, BillPayment

from buildings.models import Building
from buildings.models import Unit, Membership


class DetailBuildingInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Building
        fields = ("name", "address", "plaque", "number_of_units")

class DetailUnitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit
        exclude = ("created", "updated", "building")

class ListBillsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bill
        fields = ("title", "kind", "date", "total_amount")

class DetailBillsSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Bill
        exclude = ("created", "updated", "building")

class MyBillPaymentsSerializer(serializers.ModelSerializer):
    bill = serializers.SerializerMethodField(read_only=True)
    user = serializers.StringRelatedField(read_only=True)
    unit = serializers.SerializerMethodField(read_only=True)
    building = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = BillPayment
        fields = ("amount", "status", "user", "unit", "bill", "id", "building")

    def get_building(self, obj):
        result = {
            "name":obj.bill.building.name,
        }
        return result

    def get_bill(self, obj):
        result = {
            "title":obj.bill.title,
            "total_amount":obj.bill.total_amount
        }
        return result

    def get_unit(self, obj):
        result = {
            "number":obj.unit.number,
            "floor":obj.unit.floor,
            "number_of_people":obj.unit.number_of_people,
        }
        return result

class DetailBillPaymentSerializer(serializers.ModelSerializer):
    bill = serializers.SerializerMethodField(read_only=True)
    user = serializers.StringRelatedField(read_only=True)
    unit = serializers.SerializerMethodField(read_only=True)
    building = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = BillPayment
        exclude = ("created", "updated")

    def get_building(self, obj):
        building = obj.bill.building
        return DetailBuildingInfoSerializer(instance=building).data

    def get_bill(self, obj):
        bill = obj.bill
        return DetailBillsSerializer(instance=bill).data

    def get_unit(self, obj):
        unit = obj.unit
        return DetailUnitSerializer(instance=unit).data

class CreateBillSerializer(serializers.ModelSerializer):
    building = serializers.PrimaryKeyRelatedField(queryset=Building.objects.none())

    class Meta:
        model = Bill
        fields = ("title", "kind", "payment_type", "content", "total_amount", "date", "building")

    def get_fields(self):
        fields = super().get_fields()

        user = self.context["request"].user

        if user and user.is_authenticated:
            fields["building"].queryset = Building.objects.filter(
                building_member_ships__user = user,
                building_member_ships__role = Membership.Role.Manager
            )
        return fields