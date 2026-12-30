from datetime import timedelta

from django.conf import settings
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.user.models import User

from .models import ChessMatch


class SiteTests(APITestCase):
    def setUp(self):
        cache.clear()  # счётчики лимитов запросов
        self.owner = User.objects.create_superuser("boss", password="Very-strong-123")
        self.guest = User.objects.create_user("guest", password="Very-strong-123")
        self.other = User.objects.create_user("other", password="Very-strong-123")

    def as_user(self, user):
        self.client.force_authenticate(user)

    def admin(self, path):
        return f"/{settings.ADMIN_URL}chess_game/chessmatch/{path}"

    def test_registration_cannot_create_superuser(self):
        response = self.client.post("/api/user/", {
            "username": "hacker", "password": "Very-strong-123",
            "is_superuser": True, "is_staff": True, "role": "SUPERADMIN"}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertNotIn("password", response.data)
        user = User.objects.get(username="hacker")
        self.assertFalse(user.is_superuser or user.is_staff)
        self.assertEqual(user.role, "USER")

    def test_username_unique_and_user_list_closed(self):
        response = self.client.post("/api/user/", {"username": "GUEST",
                                                   "password": "Very-strong-123"}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.get("/api/user/").status_code, 405)

    def test_admin_is_hidden(self):
        self.assertEqual(self.client.get("/admin/").status_code, 404)

    def test_content_is_read_only(self):
        self.as_user(self.guest)
        for url in ["/api/games/", "/api/tracks/", "/api/posts/", "/api/profile/"]:
            self.assertEqual(self.client.get(url).status_code, 200)
            self.assertEqual(self.client.post(url, {}).status_code, 405)

    def start_game(self):
        self.as_user(self.guest)
        pk = self.client.post("/api/chess/request/").data["id"]
        self.client.force_login(self.owner)
        response = self.client.post(self.admin(f"{pk}/accept/"))
        self.assertEqual(response["Location"], f"/#game={pk}")
        return ChessMatch.objects.get(pk=pk)

    def test_offline_player_cannot_be_accepted(self):
        self.as_user(self.guest)
        pk = self.client.post("/api/chess/request/").data["id"]
        ChessMatch.objects.update(last_seen=timezone.now() - timedelta(minutes=1))
        self.client.force_login(self.owner)
        self.client.post(self.admin(f"{pk}/accept/"))
        self.assertEqual(ChessMatch.objects.get(pk=pk).status, "pending")

    def test_only_owner_accepts(self):
        self.as_user(self.guest)
        pk = self.client.post("/api/chess/request/").data["id"]
        self.client.force_login(self.guest)
        self.client.post(self.admin(f"{pk}/accept/"))
        self.assertEqual(ChessMatch.objects.get(pk=pk).status, "pending")

    def test_changelist_opens(self):
        self.as_user(self.guest)
        self.client.post("/api/chess/request/")
        self.client.force_login(self.owner)
        self.assertContains(self.client.get(self.admin("")), "Принять и играть")

    def test_full_game_to_checkmate(self):
        match = self.start_game()
        white, black = ((self.guest, self.owner) if match.challenger_is_white
                        else (self.owner, self.guest))
        url = f"/api/chess/{match.pk}/"

        self.as_user(self.other)  # посторонний не видит чужую партию и не ходит за неё
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post(url + "move/", {"move": "f2f3"}, format="json").status_code, 404)

        self.as_user(black)  # не свой ход
        self.assertEqual(self.client.post(url + "move/", {"move": "e7e5"}, format="json").status_code, 400)
        self.as_user(white)  # ход не по правилам
        self.assertEqual(self.client.post(url + "move/", {"move": "e2e5"}, format="json").status_code, 400)

        for user, move in [(white, "f2f3"), (black, "e7e5"), (white, "g2g4"), (black, "d8h4")]:
            self.as_user(user)
            response = self.client.post(url + "move/", {"move": move}, format="json")
            self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "finished")
        self.assertEqual(response.data["result"], "Победили чёрные: мат")

    def test_media_range(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder, override_settings(MEDIA_ROOT=folder):
            with open(f"{folder}/a.mp3", "wb") as file:
                file.write(b"0123456789")
            response = self.client.get("/media/a.mp3", HTTP_RANGE="bytes=2-4")
            self.assertEqual(response.status_code, 206)
            self.assertEqual(b"".join(response.streaming_content), b"234")
            self.assertEqual(self.client.get("/media/../.env").status_code, 404)
