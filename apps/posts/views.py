from rest_framework import generics

from .models import Post
from .serializers import PostSerializer


class PostListAPIView(generics.ListAPIView):
    """Только чтение: добавлять и менять можно лишь в админке."""
    queryset = Post.objects.all()
    serializer_class = PostSerializer
