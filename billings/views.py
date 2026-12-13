from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from buildings.permissions import IsManagerRole
from buildings.models import Membership

from .serializers import (
    MyBillPaymentsSerializer,
    ListBillsSerializer,
    DetailBillPaymentSerializer,
    CreateBillSerializer
)
from .models import Bill, BillPayment



class MyBillPaymentsView(APIView):
    serializer_class = MyBillPaymentsSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request):
        bills = BillPayment.objects.filter(user = request.user)
        serializer_data = self.serializer_class(instance = bills, many=True)
        return Response(data=serializer_data.data, status=status.HTTP_200_OK)

class DetailBillPaymentView(APIView):
    serializer_class = DetailBillPaymentSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request, billpay_id):
        try:
            bill_payment = BillPayment.objects.get(user=request.user, id=billpay_id)
        except BillPayment.DoesNotExist:
            return Response({"message":"No bill found"}, status=status.HTTP_404_NOT_FOUND)

        if bill_payment.user.id != request.user.id:
            return Response({"message":"You do not have access to the information for this bill."}, status=status.HTTP_403_FORBIDDEN)

        serializer_data = self.serializer_class(instance=bill_payment)
        return Response(data=serializer_data.data, status=status.HTTP_200_OK)

class CreateBillView(APIView):
    serializer = CreateBillSerializer
    permission_classes = [IsManagerRole]

    def post(self, request):
        serializer_data = self.serializer(data=request.data, context={"request":request})

        if serializer_data.is_valid():
            building = serializer_data.validated_data.get("building")
            if not Membership.objects.filter(
                user=request.user,
                building=building,
                role=Membership.Role.Manager
            ).exists():
                return Response({"message":"You do not have access to this building."}, status=status.HTTP_403_FORBIDDEN)

            serializer_data.save(user=request.user)
            return Response(data=serializer_data.data, status=status.HTTP_201_CREATED)
        return Response(data=serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)

class DeleteBillView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, bill_id):
        try: 
            bill = Bill.objects.get(id= bill_id)
        except Bill.DoesNotExist:
            return Response({"message":"Such a bill does not exist."}, status=status.HTTP_404_NOT_FOUND)

        if bill.user.id != request.user.id:
            return Response({"message":"You do not have access to this billing."}, status=status.HTTP_403_FORBIDDEN)

        bill.delete()
        return Response({"message":"bill deleted successfuly"}, status=status.HTTP_200_OK)
