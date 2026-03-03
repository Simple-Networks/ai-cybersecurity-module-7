#!/usr/bin/env python
"""
Setup Test Data Script

This script creates test users and notes for demonstrating the vulnerabilities
in the Vulnerable Notes Application.

Usage:
    python setup_test_data.py
"""

import os

import django

# Setup Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "notes.settings")
django.setup()

from notes_app.models import Note, User


def create_test_users():
    """Create test users for the application."""
    print("Creating test users...")

    users = [
        {
            "username": "alice",
            "email": "alice@example.com",
            "password": "password123",
            "is_admin": False,
        },
        {
            "username": "bob",
            "email": "bob@example.com",
            "password": "password123",
            "is_admin": True,
        },
        {
            "username": "charlie",
            "email": "charlie@example.com",
            "password": "password123",
            "is_admin": False,
        },
    ]

    created_users = {}
    for user_data in users:
        username = user_data["username"]

        # Check if user already exists
        if User.objects.filter(username=username).exists():
            print(f"  ⚠️  User '{username}' already exists, skipping...")
            created_users[username] = User.objects.get(username=username)
        else:
            user = User.objects.create_user(
                username=user_data["username"],
                email=user_data["email"],
                password=user_data["password"],
                is_admin=user_data["is_admin"],
            )
            created_users[username] = user
            admin_badge = " (Admin)" if user.is_admin else ""
            print(f"  ✓ Created user: {username}{admin_badge}")

    return created_users


def create_test_notes(users):
    """Create test notes for users."""
    print("\nCreating test notes...")

    notes_data = [
        {
            "user": "alice",
            "title": "My First Note",
            "content": "This is Alice's first note. It contains some personal information.",
        },
        {
            "user": "alice",
            "title": "Shopping List",
            "content": "- Milk\n- Eggs\n- Bread\n- Coffee\n- Chocolate",
        },
        {
            "user": "alice",
            "title": "XSS Test Note",
            "content": '<script>alert("This is an XSS vulnerability!")</script>\nThis note contains a malicious script tag.',
        },
        {
            "user": "bob",
            "title": "Admin Notes",
            "content": "This is Bob's admin note. Only admins should see this.",
        },
        {
            "user": "bob",
            "title": "Server Credentials",
            "content": "Server: production.example.com\nUsername: admin\nPassword: [REDACTED]\n\nNote: This demonstrates why sensitive data should be properly protected!",
        },
        {
            "user": "bob",
            "title": "HTML Injection Example",
            "content": "<h1>This is injected HTML</h1>\n<p>This demonstrates HTML injection through the XSS vulnerability.</p>\n<img src=x onerror=\"alert('Image XSS')\">",
        },
        {
            "user": "charlie",
            "title": "Meeting Notes",
            "content": "Meeting with team on Monday:\n- Discuss Q4 goals\n- Review budget\n- Plan team building event",
        },
        {
            "user": "charlie",
            "title": "Project Ideas",
            "content": "1. Mobile app for note-taking\n2. Integration with calendar\n3. Collaborative editing features\n4. End-to-end encryption",
        },
        {
            "user": "charlie",
            "title": "SQL Injection Test",
            "content": "Try searching for: ' OR '1'='1\n\nThis will demonstrate the SQL injection vulnerability in the search feature.",
        },
    ]

    created_count = 0
    for note_data in notes_data:
        user = users.get(note_data["user"])
        if user:
            Note.objects.create(
                user=user, title=note_data["title"], content=note_data["content"]
            )
            created_count += 1
            print(f"  ✓ Created note: '{note_data['title']}' for {note_data['user']}")

    print(f"\nCreated {created_count} notes.")


def print_summary(users):
    """Print summary of created data."""
    print("\n" + "=" * 60)
    print("TEST DATA SETUP COMPLETE")
    print("=" * 60)

    print("\nTest User Accounts:")
    print("-" * 60)
    for username, user in users.items():
        admin_badge = " [ADMIN]" if user.is_admin else ""
        note_count = user.notes.count()
        print(f"  Username: {username:<15} Password: password123{admin_badge}")
        print(f"  Email:    {user.email:<15} Notes: {note_count}")
        print()

    print("Login at: http://127.0.0.1:8000/login/")
    print()

    print("Testing Tips:")
    print("-" * 60)
    print("1. XSS Vulnerability:")
    print("   - Login as 'alice' and view the 'XSS Test Note'")
    print("   - Create your own notes with HTML/JavaScript payloads")
    print()
    print("2. SQL Injection:")
    print("   - Go to Search and try: ' OR '1'='1")
    print(
        "   - Try: ' UNION SELECT id, username, email, date_joined, 1 FROM notes_app_user WHERE '1'='1"
    )
    print()
    print("3. IDOR (Insecure Direct Object References):")
    print("   - Login as 'alice' and note the ID of one of your notes")
    print("   - Login as 'charlie' and try to access Alice's note by changing the URL")
    print("   - Example: /notes/1/ or /notes/1/edit/")
    print()
    print("4. Broken Access Control:")
    print("   - Login as 'bob' (admin) to access the Admin Panel")
    print("   - Try to access /admin-panel/ as a non-admin user")
    print()
    print("5. Hard-coded Secrets:")
    print("   - Login and visit the JWT Token page")
    print("   - Note the exposed secret key that can be used to forge tokens")
    print()
    print("=" * 60)


def main():
    """Main function to set up all test data."""
    print("\n" + "=" * 60)
    print("VULNERABLE NOTES APP - TEST DATA SETUP")
    print("=" * 60 + "\n")

    try:
        users = create_test_users()
        create_test_notes(users)
        print_summary(users)

        print("\n✓ Setup completed successfully!")
        print("\nRun the development server with: python manage.py runserver")
        print()

    except Exception as e:
        print(f"\n✗ Error during setup: {str(e)}")
        import traceback

        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
