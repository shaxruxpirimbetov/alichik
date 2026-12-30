from django.urls import path

from . import views

urlpatterns = [
    path("current/", views.CurrentAPIView.as_view()),
    path("request/", views.RequestAPIView.as_view()),
    path("<int:pk>/", views.DetailAPIView.as_view()),
    path("<int:pk>/cancel/", views.CancelAPIView.as_view()),
    path("<int:pk>/move/", views.MoveAPIView.as_view()),
    path("<int:pk>/resign/", views.ResignAPIView.as_view()),
]
