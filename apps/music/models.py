from django.core.validators import FileExtensionValidator
from django.db import models


class Track(models.Model):
    title = models.CharField("Название песни", max_length=150)
    author = models.CharField("Автор", max_length=150)
    cover = models.ImageField("Обложка", upload_to="covers/")
    audio = models.FileField(
        "Музыка (mp3, m4a, ogg, wav)",
        upload_to="music/",
        validators=[FileExtensionValidator(["mp3", "m4a", "ogg", "wav"])],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        verbose_name = "Песня"
        verbose_name_plural = "Мой плейлист"

    def __str__(self):
        return f"{self.author} — {self.title}"
