from django.db import transaction
from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from .models import Building, Unit, Membership

from billings.serializers import ListBillsSerializer

class BuildingSerializer(serializers.ModelSerializer):
    building = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Membership
        fields = ("building", "role")

    def get_building(self, obj):
        result = {
            "name":obj.building.name,
            "plaque":obj.building.plaque,
            "number_of_units":obj.building.number_of_units
        }
        return result

class DetailBuildingSerializer(serializers.ModelSerializer):
    residents_building = serializers.SerializerMethodField()
    bills = serializers.SerializerMethodField()
    
    class Meta:
        model = Building
        fields = "__all__"

    def get_residents_building(self, obj):
        user = self.context["request"].user
        residents = obj.building_member_ships.exclude(user=user, role=Membership.Role.Manager)
        return ShowResidents(instance=residents, many=True).data

    def get_bills(self, obj):
        bills = obj.bills.all()
        return ListBillsSerializer(instance=bills, many=True).data

class JoinBuildingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Building
        fields = ["name", "address", "plaque", "number_of_units"]

class CreateBuildingSerializer(serializers.ModelSerializer):
    number = serializers.CharField(required=False, allow_blank=True)
    floor = serializers.IntegerField(required=False, allow_null=True)
    number_of_people = serializers.IntegerField(required=False, allow_null=True)

    class Meta:
        model = Building
        fields = ["name", "address", "plaque", "number_of_units", "merchant_code", "number", "floor", "number_of_people"]
        validators=[
            UniqueTogetherValidator(
                queryset=Building.objects.all(),
                fields=["name", "address", "plaque"],
                message="A building with this name, address, and number has already been registered.",
            )
        ]

    @transaction.atomic
    def create(self, validated_data):
        user = self.context["request"].user
        number = validated_data.pop("number", None)
        floor = validated_data.pop("floor", None)
        number_of_people = validated_data.pop("number_of_people", None)

        building = Building.objects.create(**validated_data)

        membership = Membership.objects.create(
            user=user,
            building=building,
            role="manager",
        )

        if number:
            unit = Unit.objects.create(
                building=building,
                number=number,
                floor=floor,
                number_of_people=number_of_people,
            )

            membership.unit = unit
            membership.save()

        return building

class UpdateBuildingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Building
        fields = ["name", "address", "plaque", "number_of_units", "merchant_code"]

class CreateUnitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit
        fields = ("number", "floor", "number_of_people")

    def validate(self, attrs):
        building = self.context["building"]
        number = attrs["number"]

        if Unit.objects.filter(building=building, number=number).exists():
            raise serializers.ValidationError("This unit number has already been registered.")

        return attrs

class UpdateUnitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit
        fields = ("number", "floor", "number_of_people")

class JoinResidentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit
        fields = ("number", "floor", "number_of_people")

    def validate(self, attrs):
        building = self.context["building"]
        number = attrs["number"]

        if Unit.objects.filter(building=building, number=number).exists():
            raise serializers.ValidationError("This unit number has already been registered.")
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        user = self.context["request"].user
        building = self.context["building"]

        unit = Unit.objects.create(**validated_data)
        membership = Membership.objects.create(
            user=user,
            building=building,
            unit=unit,
            role="resident"
        )

        membership.unit = unit
        membership.save()

        return unit

class MyMembershipSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField(read_only=True)
    building = serializers.SerializerMethodField(read_only=True)
    unit = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Membership
        fields = "__all__"

    def get_user(self, obj):
        result = {
            "first_name":obj.user.first_name,
            "last_name":obj.user.last_name,
        }
        return result

    def get_building(self, obj):
        result = {
            "name":obj.building.name,
            "plaque":obj.building.plaque,
            "number_of_units":obj.building.number_of_units,
        }
        return result

    def get_unit(self, obj):
        result = {
            "number":obj.unit.number,
            "floor":obj.unit.floor,
        }
        return result

class ShowResidents(serializers.ModelSerializer):
    class Meta:
        model = Membership
        fields = ("user", "unit")

    user = serializers.SerializerMethodField(read_only=True)
    unit = serializers.SerializerMethodField(read_only=True)
    

    def get_user(self, obj):
        result = {
            "first_name":obj.user.first_name,
            "last_name":obj.user.last_name,
        }
        return result

    def get_unit(self, obj):
        result = {
            "number":obj.unit.number,
            "floor":obj.unit.floor,
        }
        return result

class DetailMembershipSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField(read_only=True)
    building = serializers.SerializerMethodField(read_only=True)
    unit = serializers.SerializerMethodField(read_only=True)
    residents = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Membership
        fields = "__all__"

    def get_user(self, obj):
        result = {
            "first_name":obj.user.first_name,
            "last_name":obj.user.last_name,
            "phone":obj.user.phone,
        }
        return result

    def get_building(self, obj):
        result = {
            "name":obj.building.name,
            "address":obj.building.address,
            "plaque":obj.building.plaque,
            "number_of_units":obj.building.number_of_units,
            "invite_token":obj.building.invite_token,
        }
        return result

    def get_unit(self, obj):
        result = {
            "number":obj.unit.number,
            "floor":obj.unit.floor,
        }
        return result

    def get_residents(self, obj):
        residents = Membership.objects.filter(building=obj.building).select_related("user").exclude(user=self.context["request"].user)
        result = {
            "residents":ShowResidents(instance = residents, many=True).data
        }

        return result
        