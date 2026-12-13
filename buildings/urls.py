from django.urls import path
from .import views

urlpatterns = [
    path("",views.BuildingsView.as_view()),
    path("<slug:building_slug>/",views.DetailBuildingView.as_view()),
    path("memberships/",views.MyMembershipsView.as_view()),
    path("memberships/<int:member_id>/",views.DetailMembershipView.as_view()),
    path("create/",views.CreateBuildingView.as_view()),
    path("update/<slug:building_slug>/",views.UpdateBuildingView.as_view()),
    path("delete/<slug:building_slug>/",views.DeleteBuildingView.as_view()),
    path("create/unit/<int:building_id>/",views.CreateUnitManagerView.as_view()),
    path("update/unit/<int:unit_id>/",views.UpdateUnitView.as_view()),
    path("delete/unit/<int:unit_id>/",views.DeleteUnitView.as_view()),
    path("join/<str:invite_token>/",views.JoinResidentView.as_view()),
    path("kick/<int:member_id>/",views.KickMemberView.as_view()),
]
