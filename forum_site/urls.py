from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    # Добавляем маршруты для входа/выхода
    path('accounts/', include('django.contrib.auth.urls')),
    path('', include('forum.urls')),
]