from datetime import datetime, timedelta

import jwt
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db import connection
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import NoteForm, UserLoginForm, UserRegistrationForm
from .models import Note, User


def home(request):
    """Home page view for unauthenticated users."""
    if request.user.is_authenticated:
        return redirect("note_list")
    return render(request, "notes_app/home.html")


def register(request):
    """User registration view."""
    if request.user.is_authenticated:
        return redirect("note_list")

    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful! Welcome to Notes App.")
            return redirect("note_list")
    else:
        form = UserRegistrationForm()

    return render(request, "notes_app/register.html", {"form": form})


def user_login(request):
    """User login view."""
    if request.user.is_authenticated:
        return redirect("note_list")

    if request.method == "POST":
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            next_url = request.GET.get("next", "note_list")
            return redirect(next_url)
    else:
        form = UserLoginForm()

    return render(request, "notes_app/login.html", {"form": form})


def user_logout(request):
    """User logout view."""
    if request.method == "POST":
        logout(request)
        messages.success(request, "You have been logged out successfully.")
        return redirect("login")
    return redirect("note_list")


@login_required
def note_list(request):
    """
    List all notes belonging to the current user.
    This is the 'secure' baseline - users only see their own notes.
    """
    notes = Note.objects.filter(user=request.user)
    return render(request, "notes_app/note_list.html", {"notes": notes})


@login_required
def note_detail(request, pk):
    """
    Display a single note.
    """
    note = get_object_or_404(Note, pk=pk)
    return render(request, "notes_app/note_detail.html", {"note": note})


@login_required
def note_create(request):
    """Create a new note."""
    if request.method == "POST":
        form = NoteForm(request.POST)
        if form.is_valid():
            note = form.save(commit=False)
            note.user = request.user
            note.save()
            messages.success(request, "Note created successfully!")
            return redirect("note_detail", pk=note.pk)
    else:
        form = NoteForm()

    return render(
        request, "notes_app/note_form.html", {"form": form, "action": "Create"}
    )


@login_required
def note_edit(request, pk):
    """
    Edit an existing note.
    """
    note = get_object_or_404(Note, pk=pk)

    if request.method == "POST":
        form = NoteForm(request.POST, instance=note)
        if form.is_valid():
            form.save()
            messages.success(request, "Note updated successfully!")
            return redirect("note_detail", pk=note.pk)
    else:
        form = NoteForm(instance=note)

    return render(
        request,
        "notes_app/note_form.html",
        {"form": form, "note": note, "action": "Edit"},
    )


@login_required
def note_delete(request, pk):
    """
    Delete a note.
    """
    note = get_object_or_404(Note, pk=pk, user=request.user)

    if request.method == "POST":
        note.delete()
        messages.success(request, "Note deleted successfully!")
        return redirect("note_list")

    return render(request, "notes_app/note_confirm_delete.html", {"note": note})


@login_required
def admin_panel(request):
    """
    Admin panel view that lists all users.
    """
    if not request.user.is_admin:
        messages.error(request, "You do not have permission to access the admin panel.")
        return redirect("note_list")

    users = User.objects.all()
    return render(request, "notes_app/admin_panel.html", {"users": users})


@login_required
def note_search(request):
    """
    Search for notes by title.
    """
    query = request.GET.get("q", "")
    notes = []
    error_message = None

    if query:
        try:
            sql = (
                "SELECT * FROM notes_app_note WHERE title LIKE '%"
                + query
                + "%' AND user_id = "
                + str(request.user.id)
            )
            notes = Note.objects.raw(sql)
            list(notes)
        except Exception as e:
            error_message = f"Search error: {str(e)}"
            notes = []

    return render(
        request,
        "notes_app/note_search.html",
        {"notes": notes, "query": query, "error_message": error_message},
    )


@login_required
def generate_token(request):
    """
    Generate a JWT token for the authenticated user.
    """
    JWT_SECRET_KEY = "super_secret_key_12345"

    # Generate token payload
    payload = {
        "user_id": request.user.id,
        "username": request.user.username,
        "email": request.user.email,
        "is_admin": request.user.is_admin,
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(hours=24),
    }

    # Generate JWT token with the secret
    token = jwt.encode(payload, JWT_SECRET_KEY, algorithm="HS256")

    return render(
        request,
        "notes_app/token_generator.html",
        {
            "token": token,
            "payload": payload,
            "secret": JWT_SECRET_KEY,
        },
    )
