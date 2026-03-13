from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):

    name = models.CharField(max_length=100)

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    def __str__(self):
        return self.name


class Note(models.Model):

    title = models.CharField(max_length=200)
    text = models.TextField()

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class SharedNote(models.Model):

    sender = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sent_notes"
    )

    receiver = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="received_notes"
    )

    title = models.CharField(max_length=200)
    text = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)


class BlockedUser(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="blocked_users"
    )

    blocked_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="blocked_by"
    )


class AllowedSender(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="allowed_senders"
    )

    allowed_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )


class UserSettings(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    PRIVACY_CHOICES = [
        ("all", "Everyone"),
        ("selected", "Selected users"),
        ("none", "Nobody")
    ]

    who_can_send = models.CharField(
        max_length=10,
        choices=PRIVACY_CHOICES,
        default="all"
    )

    anonymous_mode = models.BooleanField(
        default=False
    )

    primary_color = models.CharField(
        max_length=20,
        default="#ffffff"
    )

    secondary_color = models.CharField(
        max_length=20,
        default="#000000"
    )

    accent_color = models.CharField(
        max_length=20,
        default="#888888"
    )

    title_font = models.CharField(
        max_length=100,
        default="Arial"
    )

    text_font = models.CharField(
        max_length=100,
        default="Arial"
    )


class SupportMessage(models.Model):

    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="support_sent"
    )

    receiver = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="support_received"
    )

    message = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    is_from_staff = models.BooleanField(
        default=False
    )