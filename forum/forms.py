from django import forms
from .models import Topic, Post
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser
from .models import Message


class TopicForm(forms.ModelForm):
    class Meta:
        model = Topic
        fields = ['title', 'image']
        labels = {
            'title': 'Заголовок темы'
        }


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['content', 'image']
        labels = {
            'content': 'Ваше сообщение'
        }
        widgets = {
            # Делаем текстовое поле побольше (4 строки) и добавляем плейсхолдер
            'content': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Напишите что-нибудь...'})
        }

class RegisterForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ['username'] # Только имя пользователя. Почту и пароли Django добавит сам.

class MessageForm(forms.ModelForm):
    # Говорим Django, что текст необязателен (required=False)
    content = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 2, 'placeholder': 'Напишите сообщение...'})
    )
    class Meta:
        model = Message
        fields = ['content', 'image']

class AvatarForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['avatar']
        widgets = {
            'avatar': forms.FileInput(attrs={'class': 'form-control'})
        }