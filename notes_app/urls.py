from django.urls import path
from . import views

urlpatterns = [

    # AUTH
    path("login/", views.login_view, name="login"),
    path("signup/", views.signup_view, name="signup"),
    path("logout/", views.logout_view, name="logout"),

    # MAIN
    path("", views.notes_list, name="notes"),

    # NOTES
    path("edit/<int:note_id>/", views.edit_note, name="edit_note"),
    path("delete/<int:note_id>/", views.delete_note, name="delete_note"),
    path("send/<int:note_id>/", views.send_note, name="send_note"),

    # INBOX
    path("inbox/", views.inbox, name="inbox"),
    path("inbox/save/<int:note_id>/", views.save_shared_note, name="save_shared"),
    path("inbox/delete/<int:note_id>/", views.delete_shared_note, name="delete_shared"),
    path("inbox/block/<int:note_id>/", views.block_user, name="block_user"),

    # SETTINGS
    path("settings/", views.settings_page, name="settings"),

    # SUPPORT
    path("support/send/", views.send_support, name="send_support"),
    path("support/reply/<int:msg_id>/", views.reply_support, name="reply_support"),
]