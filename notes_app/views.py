from django.core.cache import cache
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.db.models import Q
from .models import SupportMessage
from .models import Note, Category, SharedNote, BlockedUser, UserSettings, AllowedSender


def notes_list(request):

    if not request.user.is_authenticated:
        return redirect("login")

    query = request.GET.get("search")
    cache_key = f"notes_{request.user.id}"

    if query:

        notes = Note.objects.filter(user=request.user).filter(
            Q(title__icontains=query) |
            Q(text__icontains=query)
        )

    else:

        notes = cache.get(cache_key)

        if not notes:
            notes = Note.objects.filter(user=request.user)
            cache.set(cache_key, notes, 60)

    categories = Category.objects.filter(user=request.user)

    if request.method == "POST" and "create_note" in request.POST:

        title = request.POST.get("title")
        text = request.POST.get("text")
        category_id = request.POST.get("category")

        category = None

        if category_id:
            category = Category.objects.get(id=category_id)

        Note.objects.create(
            title=title,
            text=text,
            user=request.user,
            category=category
        )

        cache.delete(cache_key)

        return redirect("notes")

    return render(request, "notes_app/notes.html", {
        "notes": notes,
        "categories": categories
    })


def signup_view(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        if password1 != password2:
            return render(request, "notes_app/signup.html", {
                "error": "Passwords do not match"
            })

        if User.objects.filter(username=username).exists():
            return render(request, "notes_app/signup.html", {
                "error": "Username already exists"
            })

        user = User.objects.create_user(
            username=username,
            password=password1
        )

        login(request, user)

        return redirect("notes")

    return render(request, "notes_app/signup.html")


def login_view(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user:

            login(request, user)

            return redirect("notes")

        return render(request, "notes_app/login.html", {
            "error": "Invalid credentials"
        })

    return render(request, "notes_app/login.html")


def logout_view(request):

    logout(request)

    return redirect("login")


def edit_note(request, note_id):

    note = get_object_or_404(
        Note,
        id=note_id,
        user=request.user
    )

    categories = Category.objects.filter(user=request.user)

    if request.method == "POST":

        note.title = request.POST.get("title")
        note.text = request.POST.get("text")

        category_id = request.POST.get("category")

        if category_id:
            note.category = Category.objects.get(id=category_id)

        note.save()

        cache.delete(f"notes_{request.user.id}")

        return redirect("notes")

    return render(request, "notes_app/edit_note.html", {
        "note": note,
        "categories": categories
    })


def delete_note(request, note_id):

    note = get_object_or_404(
        Note,
        id=note_id,
        user=request.user
    )

    if request.method == "POST":

        note.delete()

        cache.delete(f"notes_{request.user.id}")

        return redirect("notes")

    return render(request, "notes_app/delete_confirm.html", {
        "note": note
    })


def settings_page(request):

    if not request.user.is_authenticated:
        return redirect("login")

    settings, created = UserSettings.objects.get_or_create(
        user=request.user
    )

    if request.method == "POST":

        settings.who_can_send = request.POST.get("who_can_send")
        settings.anonymous_mode = "anonymous_mode" in request.POST

        settings.primary_color = request.POST.get("primary_color")
        settings.secondary_color = request.POST.get("secondary_color")
        settings.accent_color = request.POST.get("accent_color")

        settings.title_font = request.POST.get("title_font")
        settings.text_font = request.POST.get("text_font")

        settings.save()

        return redirect("settings")   # ← ЭТО КЛЮЧЕВАЯ СТРОКА

    return render(request, "notes_app/settings.html", {
        "settings": settings
    })


def inbox(request):

    if not request.user.is_authenticated:
        return redirect("login")

    notes = SharedNote.objects.filter(receiver=request.user)

    support = SupportMessage.objects.filter(
        receiver=request.user
    )

    return render(request,"notes_app/inbox.html",{
        "notes":notes,
        "support_messages":support
    })

def save_shared_note(request, note_id):

    shared = get_object_or_404(
        SharedNote,
        id=note_id,
        receiver=request.user
    )

    Note.objects.create(
        title=shared.title,
        text=shared.text,
        user=request.user
    )

    shared.delete()

    return redirect("inbox")


def delete_shared_note(request, note_id):

    note = get_object_or_404(
        SharedNote,
        id=note_id,
        receiver=request.user
    )

    note.delete()

    return redirect("inbox")


def block_user(request, note_id):

    note = get_object_or_404(
        SharedNote,
        id=note_id,
        receiver=request.user
    )

    if note.sender:

        BlockedUser.objects.get_or_create(
            user=request.user,
            blocked_user=note.sender
        )

    note.delete()

    return redirect("inbox")


def send_note(request, note_id):

    note = get_object_or_404(
        Note,
        id=note_id,
        user=request.user
    )

    if request.method == "POST":

        username = request.POST.get("username")

        try:

            receiver = User.objects.get(username=username)

            settings, created = UserSettings.objects.get_or_create(
                user=receiver
            )

            if settings.who_can_send == "none":
                return redirect("notes")

            if settings.who_can_send == "selected":

                allowed = AllowedSender.objects.filter(
                    user=receiver,
                    allowed_user=request.user
                ).exists()

                if not allowed:
                    return redirect("notes")

            blocked = BlockedUser.objects.filter(
                user=receiver,
                blocked_user=request.user
            ).exists()

            if blocked:
                return redirect("notes")

            sender = request.user

            if settings.anonymous_mode:
                sender = None

            SharedNote.objects.create(
                sender=sender,
                receiver=receiver,
                title=note.title,
                text=note.text
            )

        except User.DoesNotExist:
            pass

        return redirect("notes")

    return render(request, "notes_app/send_note.html", {
        "note": note
    })

def theme_settings(request):

    if not request.user.is_authenticated:
        return {}

    settings, created = UserSettings.objects.get_or_create(
        user=request.user
    )

    return {
        "theme": settings
    }
def send_support(request):

    if request.method == "POST":

        text = request.POST.get("message")

        staff_users = User.objects.filter(is_staff=True)

        for staff in staff_users:

            SupportMessage.objects.create(
                sender=request.user,
                receiver=staff,
                message=text,
                is_from_staff=False
            )

    return redirect("settings")
def reply_support(request, msg_id):

    msg = SupportMessage.objects.get(id=msg_id)

    if request.method == "POST":

        text = request.POST.get("message")

        SupportMessage.objects.create(
            sender=request.user,
            receiver=msg.sender,
            message=text,
            is_from_staff=True
        )

    return redirect("inbox")