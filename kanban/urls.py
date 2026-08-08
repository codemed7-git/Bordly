from django.urls import path
from . import views

urlpatterns = [
    path('', views.board_list, name='board_list'),
    path('board/<int:board_id>/', views.board_detail, name='board_detail'),
    path('board/create/', views.create_board, name='create_board'),
    path('board/<int:board_id>/delete/', views.delete_board, name='delete_board'),
    path('board/<int:board_id>/column/create/', views.create_column, name='create_column'),
    path('column/<int:column_id>/delete/', views.delete_column, name='delete_column'),
    path('column/<int:column_id>/task/create/', views.create_task, name='create_task'),
    path('task/<int:task_id>/update/', views.update_task, name='update_task'),
    path('task/<int:task_id>/delete/', views.delete_task, name='delete_task'),
    path('task/move/', views.move_task, name='move_task'),
]
