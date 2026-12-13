from django.urls import path
from .import views

urlpatterns = [
    path("bills/", views.MyBillPaymentsView.as_view()),
    path("bills/<int:billpay_id>/", views.DetailBillPaymentView.as_view()),
    path("create/", views.CreateBillView.as_view()),
    path("delete/<int:bill_id>/", views.DeleteBillView.as_view()),
]
