from django.urls import path

from . import inquiry_views, views


app_name = "sit"

urlpatterns = [
    path("", views.home, name="home"),
    path("universities/", views.university_list, name="university_list"),
    path("universities/<slug:slug>/", views.university_detail, name="university_detail"),
    path("universities/<slug:slug>/inquiry/", inquiry_views.inquiry_create, name="inquiry_create"),
    path("inquiries/", inquiry_views.inquiry_list, name="inquiry_list"),
    path("inquiries/<uuid:public_id>/", inquiry_views.inquiry_detail, name="inquiry_detail"),
    path("guides/<slug:slug>/", views.knowledge_detail, name="knowledge_detail"),
]
