from django.db import models


class Post(models.Model):
    text = models.TextField("Текст заметки")
    image = models.ImageField("Фото (необязательно)", upload_to="posts/", blank=True)
    created_at = models.DateTimeField("Дата", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Пост"
        verbose_name_plural = "Мои посты"

    def __str__(self):
        return self.text[:50]
