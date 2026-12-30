from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import AuthTokenView, frontend, media

admin.site.site_header = "Управление сайтом"
admin.site.site_title = "Админка"
admin.site.index_title = "Разделы"
admin.site.site_url = "/"

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),

    path("api/user/", include("apps.user.urls")),
    path("api/profile/", include("apps.profiles.urls")),
    path("api/games/", include("apps.games.urls")),
    path("api/tracks/", include("apps.music.urls")),
    path("api/posts/", include("apps.posts.urls")),
    path("api/chess/", include("apps.chess_game.urls")),

    path("api/token/", AuthTokenView.as_view()),
    path("api/refresh/", TokenRefreshView.as_view()),

    path("", frontend),
]

if not settings.USE_R2:
    urlpatterns.append(re_path(r"^media/(?P<path>.+)$", media))
