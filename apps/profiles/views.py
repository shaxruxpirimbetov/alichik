from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Profile
from .serializers import ProfileSerializer


class ProfileAPIView(APIView):
    def get(self, request):
        profile = Profile.objects.prefetch_related("links").first()
        if not profile:
            return Response({"nickname": "", "photo": None, "about": "", "links": []})
        return Response(ProfileSerializer(profile, context={"request": request}).data)
