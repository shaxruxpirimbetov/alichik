from rest_framework import generics

from .models import Track
from .serializers import TrackSerializer


class TrackListAPIView(generics.ListAPIView):
    """Только чтение: добавлять и менять можно лишь в админке."""
    queryset = Track.objects.all()
    serializer_class = TrackSerializer
    pagination_class = None
