import datetime
from django.utils import timezone
from django.http import HttpResponse
from .models import Topic, Post, Message, Reaction
from django.db.models import Count
from django.views import View
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import PasswordChangeView
from django.db.models import Q
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.urls import reverse, reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.views.generic.edit import FormMixin
from .models import Topic, Post, Message
from django.http import JsonResponse
from .forms import TopicForm, PostForm, RegisterForm, MessageForm, AvatarForm
User = get_user_model()

def is_night_time():
    """Проверяет, наступило ли ночное время (с 23:00 до 08:00)."""
    now = timezone.localtime(timezone.now()).time()
    return now.hour >= 23 or now.hour < 8


class TopicListView(ListView):
    model = Topic
    template_name = 'forum/topic_list.html'
    context_object_name = 'topics'
    paginate_by = 10


class TopicDetailView(LoginRequiredMixin, FormMixin, DetailView):
    model = Topic
    template_name = 'forum/topic_detail.html'
    context_object_name = 'topic'
    form_class = PostForm

    def get_success_url(self):
        return reverse('topic_detail', kwargs={'pk': self.object.pk})

    def post(self, request, *args, **kwargs):
        # НОВАЯ ПРОВЕРКА НА НОЧНОЕ ВРЕМЯ
        if is_night_time():
            return HttpResponse("🌙 Ночной режим: ответы в темах приостановлены до 08:00. Вы можете пользоваться личными сообщениями.", status=403)

        self.object = self.get_object()
        form = self.get_form()
        if form.is_valid():
            return self.form_valid(form)
        else:
            return self.form_invalid(form)

    def form_valid(self, form):
        # Сохраняем ID поста, на который отвечаем
        reply_to_id = self.request.POST.get('reply_to_id')
        if reply_to_id:
            form.instance.reply_to_id = reply_to_id

        form.instance.topic = self.object
        form.instance.author = self.request.user
        form.save()
        return super().form_valid(form)


class TopicCreateView(LoginRequiredMixin, CreateView):
    model = Topic
    form_class = TopicForm
    template_name = 'forum/topic_form.html'
    success_url = reverse_lazy('topic_list')

    # НОВАЯ ПРОВЕРКА НА НОЧНОЕ ВРЕМЯ
    def dispatch(self, request, *args, **kwargs):
        if is_night_time():
            return HttpResponse(
                "🌙 Ночной режим: создание тем приостановлено до 08:00. Вы можете пользоваться личными сообщениями.",
                status=403)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('login')


class TopicUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Topic
    form_class = TopicForm
    template_name = 'forum/topic_form.html'

    def test_func(self):
        return self.request.user == self.get_object().author

    def get_success_url(self):
        return reverse_lazy('topic_detail', kwargs={'pk': self.object.pk})


class TopicDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Topic
    template_name = 'forum/topic_confirm_delete.html'
    success_url = reverse_lazy('topic_list')

    def test_func(self):
        return self.request.user == self.get_object().author


class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'forum/post_form.html'

    def test_func(self):
        return self.request.user == self.get_object().author

    def get_success_url(self):
        return reverse_lazy('topic_detail', kwargs={'pk': self.object.topic.pk})


class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Post
    template_name = 'forum/post_confirm_delete.html'

    def test_func(self):
        return self.request.user == self.get_object().author

    def get_success_url(self):
        return reverse_lazy('topic_detail', kwargs={'pk': self.object.topic.pk})


class UserProfileView(DetailView):
    model = User
    template_name = 'forum/user_profile.html'
    context_object_name = 'profile_user'
    slug_field = 'username'
    slug_url_kwarg = 'username'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['topics'] = self.object.topics.all().order_by('-created_at')
        context['posts'] = self.object.posts.all().order_by('-created_at')
        return context


class ChatView(LoginRequiredMixin, FormMixin, DetailView):
    model = User
    template_name = 'forum/chat.html'
    context_object_name = 'chat_user'
    slug_field = 'username'
    slug_url_kwarg = 'username'
    form_class = MessageForm

    def get_success_url(self):
        return reverse('chat', kwargs={'username': self.object.username})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        chat_user = self.object
        current_user = self.request.user

        chat_messages = Message.objects.filter(
            (Q(sender=current_user) & Q(receiver=chat_user)) |
            (Q(sender=chat_user) & Q(receiver=current_user))
        ).order_by('created_at')

        chat_messages.filter(receiver=current_user, is_read=False).update(is_read=True)
        context['chat_messages'] = chat_messages

        # Получаем список контактов для пересылки
        contacts = User.objects.filter(
            Q(sent_messages__receiver=current_user) | Q(received_messages__sender=current_user)
        ).distinct().exclude(id=current_user.id)
        context['chat_contacts'] = contacts

        # Получаем ВСЕ закрепленные сообщения
        context['pinned_messages'] = chat_messages.filter(is_pinned=True)
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = self.get_form()
        if form.is_valid():
            return self.form_valid(form)
        else:
            return self.form_invalid(form)

    def form_valid(self, form):
        reply_to_id = self.request.POST.get('reply_to_id')
        if reply_to_id:
            form.instance.reply_to_id = reply_to_id

        # Сохраняем, где должно быть фото
        form.instance.image_first = self.request.POST.get('image_first') == 'on'

        form.instance.sender = self.request.user
        form.instance.receiver = self.object
        form.save()
        return super().form_valid(form)

class ChatMessagesView(LoginRequiredMixin, DetailView):
    model = User
    slug_field = 'username'
    slug_url_kwarg = 'username'

    def get(self, request, *args, **kwargs):
        chat_user = self.get_object()
        current_user = self.request.user
        chat_messages = Message.objects.filter(
            (Q(sender=current_user) & Q(receiver=chat_user)) |
            (Q(sender=chat_user) & Q(receiver=current_user))
        ).order_by('created_at')
        chat_messages.filter(receiver=current_user, is_read=False).update(is_read=True)
        html = render_to_string('forum/chat_messages.html', {'chat_messages': chat_messages, 'user': current_user})
        return HttpResponse(html)


class InboxView(LoginRequiredMixin, TemplateView):
    template_name = 'forum/inbox.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        current_user = self.request.user
        messages = Message.objects.filter(
            Q(sender=current_user) | Q(receiver=current_user)
        ).order_by('-created_at')

        dialogs = {}
        for msg in messages:
            other_user = msg.receiver if msg.sender == current_user else msg.sender
            if other_user not in dialogs:
                # Проверяем, есть ли непрочитанные сообщения от этого пользователя
                has_unread = Message.objects.filter(
                    sender=other_user, receiver=current_user, is_read=False
                ).exists()

                dialogs[other_user] = {
                    'last_msg': msg,
                    'has_unread': has_unread
                }
        context['dialogs'] = dialogs
        return context

class CustomPasswordChangeView(LoginRequiredMixin, PasswordChangeView):
    template_name = 'forum/password_change.html'

    def get_success_url(self):
        return reverse_lazy('user_profile', kwargs={'username': self.request.user.username})


class AvatarUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = AvatarForm
    template_name = 'forum/avatar_form.html'

    def get_object(self):
        return self.request.user  # Всегда редактируем самого себя

    def get_success_url(self):
        return reverse_lazy('user_profile', kwargs={'username': self.request.user.username})

# --- API ДЛЯ СЧЕТЧИКА СООБЩЕНИЙ ---
def get_unread_count(request):
    if request.user.is_authenticated:
        count = Message.objects.filter(receiver=request.user, is_read=False).count()
        return JsonResponse({'count': count})
    return JsonResponse({'count': 0})


class InboxListView(LoginRequiredMixin, TemplateView):
    template_name = 'forum/inbox_list.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        current_user = self.request.user
        messages = Message.objects.filter(
            Q(sender=current_user) | Q(receiver=current_user)
        ).order_by('-created_at')

        dialogs = {}
        for msg in messages:
            other_user = msg.receiver if msg.sender == current_user else msg.sender
            if other_user not in dialogs:
                has_unread = Message.objects.filter(
                    sender=other_user, receiver=current_user, is_read=False
                ).exists()
                dialogs[other_user] = {
                    'last_msg': msg,
                    'has_unread': has_unread
                }
        context['dialogs'] = dialogs
        return context


# --- УДАЛЕНИЕ СООБЩЕНИЯ ИЗ ЧАТА ---
class DeleteMessageView(LoginRequiredMixin, View):
    def post(self, request, pk, *args, **kwargs):
        try:
            message = Message.objects.get(pk=pk)
        except Message.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Сообщение не найдено'}, status=404)

        # Проверка прав: удалять может автор ИЛИ суперпользователь (админ)
        if request.user == message.sender or request.user.is_superuser:
            # Если к сообщению прикреплена картинка, удаляем и её с диска
            if message.image:
                message.image.delete(save=False)

            message.delete()
            return JsonResponse({'status': 'ok'})
        else:
            return JsonResponse({'status': 'error', 'message': 'Нет прав на удаление'}, status=403)


# --- РЕАКЦИИ НА СООБЩЕНИЯ ---
class ToggleReactionView(LoginRequiredMixin, View):
    def post(self, request, message_id, *args, **kwargs):
        try:
            message = Message.objects.get(pk=message_id)
        except Message.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Сообщение не найдено'}, status=404)

        emoji = request.POST.get('emoji', '👍')

        # Ищем, ставил ли уже этот пользователь реакцию на это сообщение
        reaction = Reaction.objects.filter(message=message, user=request.user).first()

        if reaction:
            if reaction.emoji == emoji:
                # Если кликнул на тот же эмодзи — убираем реакцию
                reaction.delete()
                action = 'removed'
            else:
                # Если кликнул на другой — меняем
                reaction.emoji = emoji
                reaction.save()
                action = 'changed'
        else:
            # Если реакции не было — создаем
            Reaction.objects.create(message=message, user=request.user, emoji=emoji)
            action = 'added'

        # Возвращаем обновленное количество и список эмодзи
        reactions = message.reactions.values('emoji').annotate(count=models.Count('emoji'))
        return JsonResponse({'status': 'ok', 'action': action})


# --- РЕДАКТИРОВАНИЕ СООБЩЕНИЯ В ЧАТЕ ---
class EditMessageView(LoginRequiredMixin, View):
    def post(self, request, pk, *args, **kwargs):
        try:
            message = Message.objects.get(pk=pk)
        except Message.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Сообщение не найдено'}, status=404)

        if request.user != message.sender:
            return JsonResponse({'status': 'error', 'message': 'Нет прав на редактирование'}, status=403)

        new_content = request.POST.get('content', '').strip()
        new_image = request.FILES.get('image')  # <--- Получаем картинку, если она есть

        # Если текста нет, и нет ни старой, ни новой картинки — запрещаем
        if not new_content and not message.image and not new_image:
            return JsonResponse({'status': 'error', 'message': 'Сообщение не может быть пустым'}, status=400)

        message.content = new_content
        message.image_first = request.POST.get('image_first') == 'on'

        # Если загрузили новую картинку — заменяем старую
        if new_image:
            if message.image:
                message.image.delete(save=False)  # Удаляем старый файл с диска
            message.image = new_image

        message.save()
        return JsonResponse({'status': 'ok'})


# --- ПЕРЕСЫЛКА СООБЩЕНИЯ ---
class ForwardMessageView(LoginRequiredMixin, View):
    def post(self, request, pk, *args, **kwargs):
        try:
            original_msg = Message.objects.get(pk=pk)
        except Message.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Сообщение не найдено'}, status=404)

        target_username = request.POST.get('target_user')
        try:
            target_user = User.objects.get(username=target_username)
        except User.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Получатель не найден'}, status=404)

        # Создаем новое сообщение с пометкой "Переслано"
        Message.objects.create(
            sender=request.user,
            receiver=target_user,
            content=f"[Переслано от {original_msg.sender.username}]\n{original_msg.content}",
            image=original_msg.image
        )
        return JsonResponse({'status': 'ok'})

# --- ЗАКРЕПЛЕНИЕ СООБЩЕНИЯ ---
class PinMessageView(LoginRequiredMixin, View):
    def post(self, request, pk, *args, **kwargs):
        try:
            message = Message.objects.get(pk=pk)
        except Message.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Сообщение не найдено'}, status=404)

        # Просто переключаем статус (закреплено / откреплено)
        message.is_pinned = not message.is_pinned
        message.save()

        return JsonResponse({'status': 'ok'})