from datetime import timedelta

import chess
from django.conf import settings
from django.db import models
from django.utils import timezone

# Заявитель считается «на сайте», если его вкладка отзывалась не позже этого срока
ONLINE_WINDOW = timedelta(seconds=15)


class ChessMatch(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Ждёт ответа"
        ACTIVE = "active", "Идёт игра"
        FINISHED = "finished", "Закончена"
        CANCELLED = "cancelled", "Отменена"
        DECLINED = "declined", "Отклонена"

    OPEN = [Status.PENDING, Status.ACTIVE]

    challenger = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                   related_name="chess_requests", verbose_name="Кто кинул заявку")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                              blank=True, related_name="chess_accepted")
    status = models.CharField("Статус", max_length=10, choices=Status, default=Status.PENDING)
    challenger_is_white = models.BooleanField(default=True)
    moves = models.TextField(blank=True)  # ходы через пробел в формате e2e4
    result = models.CharField("Итог", max_length=100, blank=True)
    last_seen = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField("Когда", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Заявка / партия"
        verbose_name_plural = "Заявки на шахматы"
        constraints = [
            models.UniqueConstraint(fields=["challenger"],
                                    condition=models.Q(status__in=["pending", "active"]),
                                    name="one_open_match_per_user"),
        ]

    def __str__(self):
        return f"Партия с {self.challenger}"

    @property
    def is_online(self):
        return timezone.now() - self.last_seen <= ONLINE_WINDOW

    def board(self):
        board = chess.Board()
        for move in self.moves.split():
            board.push_uci(move)
        return board

    def color_of(self, user):
        if user.pk == self.challenger_id:
            return "white" if self.challenger_is_white else "black"
        if user.pk == self.owner_id:
            return "black" if self.challenger_is_white else "white"
        return None
