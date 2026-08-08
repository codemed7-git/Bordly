"""
URL configuration for kanban_board project.
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('kanban.urls')),
]
