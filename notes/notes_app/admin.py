from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Note, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin interface for custom User model."""

    fieldsets = BaseUserAdmin.fieldsets + ((None, {"fields": ("is_admin",)}),)
    add_fieldsets = BaseUserAdmin.add_fieldsets + ((None, {"fields": ("is_admin",)}),)
    list_display = [
        "username",
        "email",
        "first_name",
        "last_name",
        "is_staff",
        "is_admin",
    ]
    list_filter = ["is_staff", "is_superuser", "is_active", "is_admin"]


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    """Admin interface for Note model."""

    list_display = ["title", "user", "created_at"]
    list_filter = ["created_at", "user"]
    search_fields = ["title", "content", "user__username"]
    readonly_fields = ["created_at"]
