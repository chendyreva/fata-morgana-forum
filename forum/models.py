from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """Кастомный пользователь."""
    # Поле для аватарки
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name='Аватарка')

    pass


class Topic(models.Model):
    """Тема обсуждения на форуме."""
    title = models.CharField(max_length=255, verbose_name='Заголовок')
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='topics',
        verbose_name='Автор'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создана')

    # Поле для закрепления темы (чтобы висела сверху)
    is_pinned = models.BooleanField(default=False, verbose_name='Закрепить тему')

    # Поле для картинки к теме
    image = models.ImageField(upload_to='topic_images/', blank=True, null=True, verbose_name='Картинка темы')

    class Meta:
        # Сначала закрепленные, потом новые по дате
        ordering = ['-is_pinned', '-created_at']
        verbose_name = 'Тема'
        verbose_name_plural = 'Темы'

    def __str__(self):
        return self.title


class Post(models.Model):
    """Сообщение (ответ) внутри темы."""
    topic = models.ForeignKey(
        Topic,
        on_delete=models.CASCADE,
        related_name='posts',
        verbose_name='Тема'
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='posts',
        verbose_name='Автор'
    )
    content = models.TextField(verbose_name='Содержание')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создано')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлено')

    # Поле для картинки в сообщении
    image = models.ImageField(upload_to='post_images/', blank=True, null=True, verbose_name='Картинка сообщения')

    # Поле для ответа на конкретное сообщение (цитата)
    reply_to = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='replies',
        verbose_name='Ответ на'
    )

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'

    def __str__(self):
        return f'Сообщение #{self.pk} от {self.author}'


class Message(models.Model):
    """Личные сообщения (чат)."""
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_messages',
        verbose_name='Отправитель'
    )
    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='received_messages',
        verbose_name='Получатель'
    )

    # Текст сообщения (может быть пустым, если отправляется только фото)
    content = models.TextField(verbose_name='Сообщение', blank=True)

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Отправлено')
    is_read = models.BooleanField(default=False, verbose_name='Прочитано')

    # Поле для картинки
    image = models.ImageField(upload_to='chat_images/', blank=True, null=True, verbose_name='Картинка')

    # Поле для ответа (цитаты)
    reply_to = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='replies',
        verbose_name='Ответ на'
    )

    # Новое поле: Ставить ли фото перед текстом (True = фото сверху, False = текст сверху)
    image_first = models.BooleanField(default=False, verbose_name='Фото сверху')

    # Новое поле: Закрепленное сообщение
    is_pinned = models.BooleanField(default=False, verbose_name='Закреплено')

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Личное сообщение'
        verbose_name_plural = 'Личные сообщения'

    def __str__(self):
        return f'От {self.sender} к {self.receiver}: {self.content[:20]}'


class Reaction(models.Model):
    """Реакции на сообщения (лайки в чате)"""
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='reactions')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    emoji = models.CharField(max_length=10, default='👍', verbose_name='Эмодзи')

    class Meta:
        # Один пользователь может поставить только одну реакцию на сообщение
        unique_together = ('message', 'user')
        verbose_name = 'Реакция'
        verbose_name_plural = 'Реакции'

    def __str__(self):
        return f'{self.emoji} от {self.user.username}'