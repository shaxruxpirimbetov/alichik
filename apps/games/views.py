from rest_framework import generics

from .models import Game
from .serializers import GameSerializer


class GameListAPIView(generics.ListAPIView):
    """Только чтение: добавлять и менять можно лишь в админке."""
    queryset = Game.objects.all()
    serializer_class = GameSerializer
    pagination_class = None
