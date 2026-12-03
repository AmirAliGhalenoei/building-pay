from django.urls import path
from .import views
from rest_framework_simplejwt.views import (
    TokenRefreshView,
)

urlpatterns = [
    path("register/", views.UserRegisterView.as_view()),
    path("register/verify/", views.UserRegisterVerifyView.as_view()),
    path("login/", views.UserLoginView.as_view()),
    path("login/verify/", views.UserLoginVerifyView.as_view()),
    path("logout/", views.UserLogoutView.as_view()),
    path("resent-code/", views.ResentCodeView.as_view()),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]



