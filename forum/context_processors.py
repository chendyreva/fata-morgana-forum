from .models import Message

def unread_messages(request):
    """Считает непрочитанные сообщения для текущего пользователя."""
    if request.user.is_authenticated:
        # Ищем сообщения, где получатель - текущий юзер, и они не прочитаны
        count = Message.objects.filter(receiver=request.user, is_read=False).count()
        return {'unread_count': count}
    return {'unread_count': 0}