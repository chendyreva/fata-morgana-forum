from .models import Message
import datetime
from django.utils import timezone

def unread_messages(request):
    """Считает непрочитанные сообщения для текущего пользователя."""
    if request.user.is_authenticated:
        # Ищем сообщения, где получатель - текущий юзер, и они не прочитаны
        count = Message.objects.filter(receiver=request.user, is_read=False).count()
        return {'unread_count': count}
    return {'unread_count': 0}

def night_mode(request):
    """Передает в шаблоны информацию о ночном режиме."""
    now = timezone.localtime(timezone.now()).time()
    is_night = now.hour >= 23 or now.hour < 8
    return {'is_night_time': is_night}