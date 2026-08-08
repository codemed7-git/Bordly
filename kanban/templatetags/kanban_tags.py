from django import template

register = template.Library()


@register.simple_tag
def total_tasks(board):
    """Подсчитывает общее количество задач на доске"""
    total = 0
    for column in board.columns.all():
        total += column.tasks.count()
    return total
