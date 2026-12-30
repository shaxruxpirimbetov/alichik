from django.urls import path

from . import views

urlpatterns = [path("", views.TrackListAPIView.as_view())]
