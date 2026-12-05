from django import forms
from .models import Topic, Post, CustomUser, Message
from django.contrib.auth.forms import UserCreationForm


class TopicForm(forms.ModelForm):
    class Meta:
        model = Topic
        fields = ['title', 'image']  # Добавили картинку темы
        labels = {
            'title': 'Заголовок темы',
            'image': 'Картинка (необязательно)'
        }
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Название темы'}),
        }


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['content', 'image']  # Добавили картинку сообщения
        labels = {
            'content': 'Ваше сообщение',
            'image': 'Прикрепить фото (необязательно)'
        }
        widgets = {
            'content': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Напишите что-нибудь...'})
        }


class RegisterForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ['username']  # Только имя пользователя. Почту и пароли Django добавит сам.


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        # ВНИМАНИЕ: Здесь НЕТ поля image_first, так как мы делаем чекбокс вручную в HTML!
        fields = ['content', 'image']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Напишите сообщение...'}),
        }


class AvatarForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['avatar']
        labels = {
            'avatar': 'Выберите картинку'
        }
        widgets = {
            'avatar': forms.FileInput(attrs={'class': 'form-control'})
        }