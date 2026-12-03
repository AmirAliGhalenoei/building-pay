from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken

from .otp import OTPService
from .permissions import NotAuthenticated
from .seializers import (
    UserLoginSerializer,
    VerifyCodeSerializer,
    UserLogoutSerializer,
    UserRegisterSerializer,
)

User = get_user_model()


def generate_token_for_user(user):
    refresh = RefreshToken.for_user(user)
    return Response({
        "message": {"access_token":str(refresh.access_token), "refresh_token":str(refresh)}            
    })

class UserRegisterView(APIView):
    serializer_class = UserRegisterSerializer
    permission_classes = [NotAuthenticated]    

    def post(self, request):
        serializer_data = self.serializer_class(data = request.data)

        if serializer_data.is_valid():
            vd = serializer_data.validated_data
            request.session["user_register_info"] = {
                "phone":vd["phone"],
                "first_name":vd["first_name"],
                "last_name":vd["last_name"],
            }
            otp = OTPService.send_otp_for_user(vd["phone"])
            return Response({"message":otp}, status=status.HTTP_200_OK)
        return Response(data=serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)

class UserRegisterVerifyView(APIView):
    serializer_class = VerifyCodeSerializer
    permission_classes = [NotAuthenticated]

    def post(self, request):
        serializer_data = self.serializer_class(data=request.data)
        user_session = request.session.get("user_register_info")

        if not user_session:
            return Response(
                {"message": "This page is not available. Please start the process over from the beginning."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        
        if serializer_data.is_valid():
            code = serializer_data.validated_data.get("code")
            verify = OTPService.verify_otp(user_session.get("phone"), code)
            if verify:
                user = User.objects.create_user(
                    phone=user_session.get("phone"),
                    first_name=user_session.get("first_name"),
                    last_name=user_session.get("last_name"),
                )
                del request.session["user_register_info"]
                return generate_token_for_user(user)
            return Response({"message":"The code has expired or is incorrect."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(data=serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)

class UserLoginView(APIView):
    serializer_class = UserLoginSerializer
    permission_classes = [NotAuthenticated]

    def post(self, request):
        serializer_data =self.serializer_class(data=request.data)

        if serializer_data.is_valid():
            phone = serializer_data.validated_data.get("phone")
            request.session["user_login_info"] = {"phone":phone}
            otp = OTPService.send_otp_for_user(phone)
            return Response({"message":otp}, status=status.HTTP_200_OK)
        return Response(data=serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)

class UserLoginVerifyView(APIView):
    serializer_class = VerifyCodeSerializer
    permission_classes = [NotAuthenticated]

    def post(self, request):
        serializer_data = self.serializer_class(data=request.data)
        user_session = request.session.get("user_login_info")

        if not user_session:
            return Response(
                {"message": "This page is not available. Please start the process over from the beginning."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        
        if serializer_data.is_valid():
            code = serializer_data.validated_data.get("code")
            verify = OTPService.verify_otp(user_session.get("phone"), code)

            if verify:
                user = User.objects.filter(phone=user_session["phone"]).first()
                
                if not user:
                    return Response({"message":"User not found"}, status=status.HTTP_404_NOT_FOUND)
                
                del request.session["user_login_info"]
                return generate_token_for_user(user)
            return Response({"message":"The code has expired or is incorrect."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(data=serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)

class UserLogoutView(APIView):
    serializer_class = UserLogoutSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer_data = self.serializer_class(data=request.data)

        if serializer_data.is_valid():
            try:
                refresh_token = serializer_data.validated_data.get("refresh")
                token = RefreshToken(refresh_token)

                if str(token["user_id"]) != str(request.user.id):
                    return Response({"detail": "Token does not belong to this user."},status=status.HTTP_403_FORBIDDEN)
                
                token.blacklist()
                return Response({"message":"Deleted refresh_token successfuly."}, status=status.HTTP_200_OK)
            except:
                return Response({"message":"The token has already been deleted."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(data=serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)

class ResentCodeView(APIView):
    def get(self, request):
        user_session = (
            request.session.get("user_register_info") or request.session.get("user_login_info")
        )

        if not user_session:
            return Response(
                {"message": "This page is not available. Please start the process over from the beginning."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        phone = user_session["phone"]
        otp = OTPService.resent_code(phone)
        return Response({"message":otp})
            

