from django.db import models
from django.core.validators import MinValueValidator


class Board(models.Model):
    """Доска Kanban"""
    title = models.CharField(max_length=200, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Описание')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создано')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлено')

    class Meta:
        verbose_name = 'Доска'
        verbose_name_plural = 'Доски'
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Column(models.Model):
    """Колонка на доске Kanban"""
    board = models.ForeignKey(Board, on_delete=models.CASCADE, related_name='columns', verbose_name='Доска')
    title = models.CharField(max_length=100, verbose_name='Название')
    order = models.IntegerField(default=0, validators=[MinValueValidator(0)], verbose_name='Порядок')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создано')

    class Meta:
        verbose_name = 'Колонка'
        verbose_name_plural = 'Колонки'
        ordering = ['order', 'created_at']
        unique_together = ['board', 'order']

    def __str__(self):
        return f"{self.board.title} - {self.title}"


class Task(models.Model):
    """Задача в колонке Kanban"""
    PRIORITY_CHOICES = [
        ('low', 'Низкий'),
        ('medium', 'Средний'),
        ('high', 'Высокий'),
    ]

    column = models.ForeignKey(Column, on_delete=models.CASCADE, related_name='tasks', verbose_name='Колонка')
    title = models.CharField(max_length=200, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Описание')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium', verbose_name='Приоритет')
    order = models.IntegerField(default=0, validators=[MinValueValidator(0)], verbose_name='Порядок')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создано')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлено')
    due_date = models.DateField(null=True, blank=True, verbose_name='Срок выполнения')

    class Meta:
        verbose_name = 'Задача'
        verbose_name_plural = 'Задачи'
        ordering = ['-due_date', 'order', 'created_at']

    def __str__(self):
        return self.title
