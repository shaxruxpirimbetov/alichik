from django.db import models


class Profile(models.Model):
    nickname = models.CharField("Ник", max_length=50)
    photo = models.ImageField("Фото", upload_to="profile/", blank=True)
    about = models.CharField("О себе", max_length=300, blank=True)

    class Meta:
        verbose_name = "Мой профиль"
        verbose_name_plural = "Мой профиль"

    def __str__(self):
        return self.nickname


class SocialLink(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="links")
    title = models.CharField("Название (Instagram, Telegram...)", max_length=50)
    url = models.URLField("Ссылка", max_length=500)
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Ссылка на соцсеть"
        verbose_name_plural = "Ссылки на соцсети"

    def __str__(self):
        return self.title
