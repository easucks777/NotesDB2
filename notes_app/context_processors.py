from .models import UserSettings

def theme_settings(request):

    if request.user.is_authenticated:

        settings = UserSettings.objects.filter(
            user=request.user
        ).first()

        return {
            "theme": settings
        }

    return {}