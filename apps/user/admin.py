from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group

from .models import User

admin.site.unregister(Group)


@admin.register(User)
class SiteUserAdmin(UserAdmin):
    list_display = ["username", "date_joined", "is_superuser", "is_active"]
