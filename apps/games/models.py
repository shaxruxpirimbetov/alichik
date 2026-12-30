from django.db import models


class Game(models.Model):
    title = models.CharField("Название игры", max_length=100)
    description = models.TextField("Описание")
    comment = models.TextField("Мой комментарий", blank=True)
    friend_link = models.URLField("Ссылка в друзья", max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Игра"
        verbose_name_plural = "Игры, в которые я играю"

    def __str__(self):
        return self.title
