from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom User model that extends AbstractUser.
    Adds an is_admin field for access control demonstrations.
    """

    is_admin = models.BooleanField(
        default=False,
        help_text="Designates whether this user can access admin features.",
    )

    def __str__(self):
        return self.username


class Note(models.Model):
    """
    Note model for storing user notes.
    Each note belongs to a user.
    """

    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notes")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
