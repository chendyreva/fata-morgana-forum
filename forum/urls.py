from django.urls import path
from . import views

urlpatterns = [
    path('', views.TopicListView.as_view(), name='topic_list'),
    path('topic/new/', views.TopicCreateView.as_view(), name='topic_create'),
    path('topic/<int:pk>/', views.TopicDetailView.as_view(), name='topic_detail'),
    path('register/', views.RegisterView.as_view(), name='register'),

    path('topic/<int:pk>/edit/', views.TopicUpdateView.as_view(), name='topic_edit'),
    path('topic/<int:pk>/delete/', views.TopicDeleteView.as_view(), name='topic_delete'),

    path('post/<int:pk>/edit/', views.PostUpdateView.as_view(), name='post_edit'),
    path('post/<int:pk>/delete/', views.PostDeleteView.as_view(), name='post_delete'),

    path('profile/<str:username>/', views.UserProfileView.as_view(), name='user_profile'),
    path('password-change/', views.CustomPasswordChangeView.as_view(), name='password_change'),

    path('chat/<str:username>/', views.ChatView.as_view(), name='chat'),
    path('chat/<str:username>/messages/', views.ChatMessagesView.as_view(), name='chat_messages'),
    path('inbox/', views.InboxView.as_view(), name='inbox'),

    path('avatar/', views.AvatarUpdateView.as_view(), name='avatar_update'),

    path('api/unread-count/', views.get_unread_count, name='api_unread_count'),
    path('inbox/api/', views.InboxListView.as_view(), name='inbox_api'),

    path('chat/message/<int:pk>/delete/', views.DeleteMessageView.as_view(), name='delete_message'),
    path('chat/message/<int:message_id>/react/', views.ToggleReactionView.as_view(), name='toggle_reaction'),
    path('chat/message/<int:pk>/edit/', views.EditMessageView.as_view(), name='edit_message'),
    path('chat/message/<int:pk>/forward/', views.ForwardMessageView.as_view(), name='forward_message'),
    path('chat/message/<int:pk>/pin/', views.PinMessageView.as_view(), name='pin_message'),
]