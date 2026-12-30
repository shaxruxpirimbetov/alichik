from django.contrib.auth import get_user_model
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .permissions import IsMe
from .serializers import UpdateUserSerializer, UserSerializer

User = get_user_model()


class RegisterAPIView(generics.CreateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"


class UserDetailAPIView(generics.RetrieveUpdateAPIView):
    queryset = User.objects.all()
    permission_classes = [IsMe]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return UserSerializer
        return UpdateUserSerializer


class MeAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data, status=200)
