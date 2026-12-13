from django.db import transaction
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .permissions import IsManagerRole
from .models import Building, Unit, Membership
from .serializers import (
    CreateBuildingSerializer,
    CreateUnitSerializer,
    UpdateUnitSerializer,
    UpdateBuildingSerializer,
    BuildingSerializer,
    JoinBuildingSerializer,
    JoinResidentSerializer,
    MyMembershipSerializer,
    DetailMembershipSerializer,
    DetailBuildingSerializer
)



class BuildingsView(APIView):
    serializer_class = BuildingSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request):
        buildings = request.user.member_ships.filter(user=request.user, role=Membership.Role.Manager)
        serializer_data = self.serializer_class(instance=buildings, many=True)
        return Response(data=serializer_data.data, status=status.HTTP_200_OK)

class DetailBuildingView(APIView):
    serializer_class = DetailBuildingSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request, building_slug):
        try:
            building = Building.objects.get(slug=building_slug)
        except Building.DoesNotExist:
            return Response({"message":"Such a building does not exist."}, status=status.HTTP_404_NOT_FOUND)

        if not building.building_member_ships.filter(user=request.user, role="manager", building=building).exists():
            return Response({"message":"You do not have access to edit this information."}, status=status.HTTP_403_FORBIDDEN)
        
        serializer_data = self.serializer_class(instance=building, context={"request":request})
        return Response(data=serializer_data.data, status=status.HTTP_200_OK)

class CreateBuildingView(APIView):
    serializer_class = CreateBuildingSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer_data = self.serializer_class(data=request.data, context={"request":request})

        if serializer_data.is_valid():
            serializer_data.save()
            return Response(data=serializer_data.data, status=status.HTTP_201_CREATED)
        return Response(data=serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)

class UpdateBuildingView(APIView):
    serializer_class = UpdateBuildingSerializer
    permission_classes = [IsManagerRole]

    def patch(self, request, building_slug):
        try:
            building = Building.objects.get(slug=building_slug)

            if not building.building_member_ships.filter(user=request.user).exists():
                return Response({"message":"You do not have access to edit this information."}, status=status.HTTP_403_FORBIDDEN)
        except Building.DoesNotExist:
            return Response({"message":"Such a building does not exist."}, status=status.HTTP_404_NOT_FOUND)

        serializer_data = self.serializer_class(data=request.data, instance=building, partial=True)

        if serializer_data.is_valid():
            serializer_data.save()
            return Response(data=serializer_data.data, status=status.HTTP_200_OK)
        return Response(data=serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)

class DeleteBuildingView(APIView):
    permission_classes = [IsManagerRole]

    def delete(self, request, building_slug):
        try:
            building = Building.objects.get(slug=building_slug)

            if not building.building_member_ships.filter(building=building, user=request.user).exists():
                return Response({"message":"You do not have access to edit this information."}, status=status.HTTP_403_FORBIDDEN)

        except Building.DoesNotExist:
            return Response({"message":"Such a building does not exist."}, status=status.HTTP_200_OK)

        building.delete()
        return Response({"message":"The building was successfully deleted."}, status=status.HTTP_200_OK)

class CreateUnitManagerView(APIView):
    serializer_class = CreateUnitSerializer
    permission_classes = [IsManagerRole]

    def post(self, request, building_id):
        try:
            building = Building.objects.get(id = building_id)
            membership = Membership.objects.get(user=request.user, building=building)
        except Building.DoesNotExist:
            return Response({"message":"Such a building does not exist."}, status=status.HTTP_404_NOT_FOUND)

        serializer_data = self.serializer_class(data=request.data, context={"building":building})
        if serializer_data.is_valid():
            unit = serializer_data.save(building=building)
            if not membership.unit:
                membership.unit = unit
                membership.save()

            return Response(data=serializer_data.data, status=status.HTTP_201_CREATED)
        return Response(data=serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)

class UpdateUnitView(APIView):
    serializer_class = UpdateUnitSerializer
    permission_classes = [IsAuthenticated]

    def patch(self, request, unit_id):
        try:
            unit = Unit.objects.get(id=unit_id)

            if not unit.unit_member_ships.filter(user=request.user).exists():
                return Response({"message":"You do not have access to edit this information."}, status=status.HTTP_403_FORBIDDEN)
            
        except Unit.DoesNotExist:
            return Response({"message":"Such a unit does not exist."}, status=status.HTTP_404_NOT_FOUND)

        serializer_data = self.serializer_class(data=request.data, instance=unit, partial=True)

        if serializer_data.is_valid():
            serializer_data.save()
            return Response(data=serializer_data.data, status=status.HTTP_200_OK)
        return Response(data=serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)

class DeleteUnitView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, unit_id):
        user = request.user

        try:
            unit = Unit.objects.get(id=unit_id)
            membership = Membership.objects.get(unit=unit)

            if not unit.unit_member_ships.filter(user=user).exists():
                return Response({"message":"You do not have access to edit this information."}, status=status.HTTP_403_FORBIDDEN)

        except Unit.DoesNotExist:
            return Response({"message": "No such resident was found."}, status=status.HTTP_404_NOT_FOUND)

        unit.delete()
        if membership.user == user and membership.role != "manager":
            membership.delete()
            return Response({"message":"Unit and membership were successfully deleted."}, status=status.HTTP_200_OK)

        return Response({"message":"Unit were successfully deleted."}, status=status.HTTP_200_OK)

class JoinResidentView(APIView):
    serializer_class = JoinBuildingSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request, invite_token):
        user = request.user

        try:
            building = Building.objects.get(invite_token=invite_token)

            if building.building_member_ships.filter(user=user).exists():
                return Response({"message":"You are currently a member of this building."}, status=status.HTTP_400_BAD_REQUEST)
        except Building.DoesNotExist:
            return Response({"message":"No such building was found."}, status=status.HTTP_404_NOT_FOUND)

        serializer_data = self.serializer_class(instance=building)
        return Response(data=serializer_data.data, status=status.HTTP_200_OK)

    def post(self, request, invite_token):
        user = request.user

        try:
            building = Building.objects.get(invite_token=invite_token)
            members = building.building_member_ships.count()

            if members >= building.number_of_units:
                return Response({"message":"The building is at full capacity."}, status=status.HTTP_400_BAD_REQUEST)
            
            if building.building_member_ships.filter(user=user).exists():
                return Response({"message":"You are currently a member of this building."}, status=status.HTTP_400_BAD_REQUEST)
        except Building.DoesNotExist:
            return Response({"message":"No such building was found."}, status=status.HTTP_404_NOT_FOUND)

        serializer_data = JoinResidentSerializer(data=request.data, context={"building":building, "request":request})
        if serializer_data.is_valid():
            serializer_data.save(building=building)
            return Response(data=serializer_data.data, status=status.HTTP_201_CREATED)
        return Response(data=serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)

class KickMemberView(APIView):
    permission_classes = [IsManagerRole]

    def delete(self, request, member_id):
        try:
            membership = Membership.objects.select_related("building", "unit").get(id=member_id)
        except Membership.DoesNotExist:
            return Response({"message": "Such a member does not exist."}, status=status.HTTP_404_NOT_FOUND)

        if not Membership.objects.filter(
            user=request.user,
            building=membership.building,
            role=Membership.Role.Manager,
        ).exists():
            return Response(
                {"message": "You can only remove members from buildings you manage."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if membership.user.id == request.user.id:
            return Response(
                {"message": "You cannot remove yourself from the building."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        unit = membership.unit
        unit_id = unit.id if unit else None
        building = membership.building

        with transaction.atomic():
            membership.delete()

            if unit_id and not Membership.objects.filter(unit_id=unit_id).exists():
                Unit.objects.filter(id=unit_id).delete()
                return Response(
                    {"message": "The member and the unit were successfully removed."},
                    status=status.HTTP_200_OK,
                )

        return Response(
            {"message": "The member was successfully removed from the building."},
            status=status.HTTP_200_OK,
        )        

class MyMembershipsView(APIView):
    serializer_class = MyMembershipSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request):
        memberships = Membership.objects.filter(user = request.user, role=Membership.Role.Resident)
        serializer_data = self.serializer_class(instance=memberships, many=True)
        return Response(data=serializer_data.data, status=status.HTTP_200_OK)

class DetailMembershipView(APIView):
    serializer_class = DetailMembershipSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request, member_id):
        try:
            membership = Membership.objects.get(id=member_id)

            if membership.role == Membership.Role.Manager:
                return Response({"message":"Go to the My Buildings section."}, status=status.HTTP_400_BAD_REQUEST)

            if membership.user != request.user:
                return Response({"message":"You do not have access to edit this information."}, status=status.HTTP_403_FORBIDDEN)

        except Membership.DoesNotExist:
            return Response({"message":"Such a member does not exist."}, status=status.HTTP_404_NOT_FOUND)

        serializer_data = self.serializer_class(instance=membership, context={"request":request})
        return Response(data=serializer_data.data, status=status.HTTP_200_OK)
    

    

        

        

        





