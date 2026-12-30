from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.http import HttpResponseNotAllowed, HttpResponseRedirect
from django.urls import path, reverse
from django.utils.html import format_html

from . import services
from .models import ChessMatch


@admin.register(ChessMatch)
class ChessMatchAdmin(admin.ModelAdmin):
    list_display = ["challenger", "online", "buttons", "status", "created_at", "result"]
    actions = None
    list_filter = ["status"]
    list_display_links = None

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    @admin.display(description="Сейчас на сайте")
    def online(self, match):
        if match.status not in ChessMatch.OPEN:
            return "—"
        return "🟢 да" if match.is_online else "⚪ ушёл"

    @admin.display(description="Действия")
    def buttons(self, match):
        # formaction отправляет общую форму списка (с CSRF-токеном) на нужный адрес
        def button(action, label):
            url = reverse(f"admin:chess_{action}", args=[match.pk])
            return format_html('<button type="submit" formaction="{}" formnovalidate>{}</button>',
                               url, label)

        if match.status == ChessMatch.Status.PENDING:
            accept = button("accept", "Принять и играть") if match.is_online else ""
            return format_html("{} {}", accept, button("decline", "Отклонить"))
        if match.status == ChessMatch.Status.ACTIVE:
            return format_html('<a class="button" href="/#game={}">Открыть партию</a>', match.pk)
        return "—"

    def get_urls(self):
        view = self.admin_site.admin_view
        return [
            path("<int:pk>/accept/", view(self.accept_view), name="chess_accept"),
            path("<int:pk>/decline/", view(self.decline_view), name="chess_decline"),
        ] + super().get_urls()

    def _check(self, request):
        if not request.user.is_superuser:
            raise PermissionDenied

    def accept_view(self, request, pk):
        self._check(request)
        if request.method != "POST":
            return HttpResponseNotAllowed(["POST"])
        try:
            services.accept(pk, request.user)
        except (services.ChessError, ChessMatch.DoesNotExist) as error:
            messages.error(request, str(error))
            return HttpResponseRedirect(reverse("admin:chess_game_chessmatch_changelist"))
        # сразу открываем доску на сайте
        return HttpResponseRedirect(f"/#game={pk}")

    def decline_view(self, request, pk):
        self._check(request)
        if request.method != "POST":
            return HttpResponseNotAllowed(["POST"])
        ChessMatch.objects.filter(pk=pk, status=ChessMatch.Status.PENDING).update(
            status=ChessMatch.Status.DECLINED)
        return HttpResponseRedirect(reverse("admin:chess_game_chessmatch_changelist"))
