from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Max, F
from datetime import datetime
import json

from .models import Board, Column, Task


def board_list(request):
    """Список всех досок"""
    boards = Board.objects.prefetch_related('columns__tasks').all()
    return render(request, 'kanban/board_list.html', {'boards': boards})


def board_detail(request, board_id):
    """Детальный вид доски с колонками и задачами"""
    board = get_object_or_404(Board, id=board_id)
    columns = board.columns.all()
    
    # Сортируем задачи: сначала с due_date (по дате), потом без due_date (по order)
    for column in columns:
        tasks_with_due = list(column.tasks.filter(due_date__isnull=False).order_by('due_date', 'order'))
        tasks_without_due = list(column.tasks.filter(due_date__isnull=True).order_by('order', 'created_at'))
        column.tasks_sorted = tasks_with_due + tasks_without_due
    
    return render(request, 'kanban/board_detail.html', {
        'board': board,
        'columns': columns,
    })


def create_board(request):
    """Создание новой доски"""
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        if title:
            board = Board.objects.create(title=title, description=description)
            # Создаем стандартные колонки
            Column.objects.create(board=board, title='to do', order=0)
            Column.objects.create(board=board, title='doing', order=1)
            Column.objects.create(board=board, title='introduce', order=2)
            Column.objects.create(board=board, title='done', order=3)
            return redirect('board_detail', board_id=board.id)
    return redirect('board_list')


def delete_board(request, board_id):
    """Удаление доски"""
    if request.method == 'POST':
        board = get_object_or_404(Board, id=board_id)
        board.delete()
    return redirect('board_list')


def create_column(request, board_id):
    """Создание новой колонки"""
    if request.method == 'POST':
        board = get_object_or_404(Board, id=board_id)
        title = request.POST.get('title')
        if title:
            max_order = board.columns.aggregate(Max('order'))['order__max'] or -1
            Column.objects.create(board=board, title=title, order=max_order + 1)
    return redirect('board_detail', board_id=board_id)


def delete_column(request, column_id):
    """Удаление колонки"""
    if request.method == 'POST':
        column = get_object_or_404(Column, id=column_id)
        board_id = column.board.id
        column.delete()
    return redirect('board_detail', board_id=board_id)


def create_task(request, column_id):
    """Создание новой задачи"""
    if request.method == 'POST':
        column = get_object_or_404(Column, id=column_id)
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        priority = request.POST.get('priority', 'medium')
        due_date_str = request.POST.get('due_date', '')
        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        if title:
            # Если есть due_date, задача должна быть сверху (сортируем по дате)
            if due_date:
                # Находим позицию среди задач с due_date по дате
                tasks_with_due = list(column.tasks.filter(due_date__isnull=False).order_by('due_date', 'order'))
                insert_position = 0
                for i, t in enumerate(tasks_with_due):
                    if due_date < t.due_date:
                        insert_position = i
                        break
                    insert_position = i + 1
                
                # Перемещаем все задачи без due_date вниз
                max_due_order = len(tasks_with_due) + 1
                column.tasks.filter(due_date__isnull=True).update(order=F('order') + max_due_order)
                # Обновляем порядок задач с due_date после позиции вставки
                for i, t in enumerate(tasks_with_due[insert_position:], start=insert_position + 1):
                    if t.order != i:
                        t.order = i
                        t.save()
                new_order = insert_position
            else:
                # Задача без due_date идет в конец
                max_order = column.tasks.filter(due_date__isnull=True).aggregate(Max('order'))['order__max'] or -1
                tasks_with_due_count = column.tasks.filter(due_date__isnull=False).count()
                new_order = max(max_order + 1, tasks_with_due_count)
            
            Task.objects.create(
                column=column,
                title=title,
                description=description,
                priority=priority,
                order=new_order,
                due_date=due_date
            )
    return redirect('board_detail', board_id=column.board.id)


def update_task(request, task_id):
    """Обновление задачи"""
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id)
        old_due_date = task.due_date
        task.title = request.POST.get('title', task.title)
        task.description = request.POST.get('description', task.description)
        task.priority = request.POST.get('priority', task.priority)
        due_date_str = request.POST.get('due_date', '')
        if due_date_str:
            try:
                task.due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        else:
            task.due_date = None
        
        # Если добавили due_date, перемещаем задачу вверх (сортируем по дате)
        if task.due_date and not old_due_date:
            # Находим позицию среди задач с due_date по дате
            tasks_with_due = list(task.column.tasks.filter(due_date__isnull=False).exclude(id=task.id).order_by('due_date', 'order'))
            insert_position = 0
            for i, t in enumerate(tasks_with_due):
                if task.due_date < t.due_date:
                    insert_position = i
                    break
                insert_position = i + 1
            
            # Перемещаем все задачи без due_date вниз
            max_due_order = len(tasks_with_due) + 1
            task.column.tasks.filter(due_date__isnull=True).exclude(id=task.id).update(order=F('order') + max_due_order)
            # Обновляем порядок задач с due_date после позиции вставки
            for i, t in enumerate(tasks_with_due[insert_position:], start=insert_position + 1):
                if t.order != i:
                    t.order = i
                    t.save()
            task.order = insert_position
        # Если убрали due_date, перемещаем задачу вниз
        elif not task.due_date and old_due_date:
            max_order = task.column.tasks.filter(due_date__isnull=True).exclude(id=task.id).aggregate(Max('order'))['order__max'] or -1
            tasks_with_due_count = task.column.tasks.filter(due_date__isnull=False).exclude(id=task.id).count()
            task.order = max(max_order + 1, tasks_with_due_count)
        # Если изменили due_date, пересортировываем
        elif task.due_date and old_due_date and task.due_date != old_due_date:
            # Пересортировка задач с due_date
            tasks_with_due = list(task.column.tasks.filter(due_date__isnull=False).exclude(id=task.id).order_by('due_date', 'order'))
            insert_position = 0
            for i, t in enumerate(tasks_with_due):
                if task.due_date < t.due_date:
                    insert_position = i
                    break
                insert_position = i + 1
            
            # Обновляем порядок всех задач с due_date
            all_tasks_with_due = list(task.column.tasks.filter(due_date__isnull=False).order_by('due_date', 'created_at'))
            for i, t in enumerate(all_tasks_with_due):
                if t.order != i:
                    t.order = i
                    t.save()
        
        task.save()
    return redirect('board_detail', board_id=task.column.board.id)


def delete_task(request, task_id):
    """Удаление задачи"""
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id)
        board_id = task.column.board.id
        task.delete()
    return redirect('board_detail', board_id=board_id)


@csrf_exempt
@require_http_methods(["POST"])
def move_task(request):
    """Перемещение задачи между колонками (AJAX)"""
    try:
        data = json.loads(request.body)
        task_id = data.get('task_id')
        new_column_id = data.get('column_id')
        new_order = data.get('order', 0)

        task = get_object_or_404(Task, id=task_id)
        new_column = get_object_or_404(Column, id=new_column_id)

        # Обновляем порядок задач в старой колонке
        old_column = task.column
        if old_column != new_column:
            old_column.tasks.filter(order__gt=task.order).update(order=F('order') - 1)

        # Если задача имеет due_date, она должна быть в начале (сортируем по дате)
        # Если нет due_date, учитываем позицию
        if task.due_date:
            # Задачи с due_date всегда сверху, сортируем по дате
            # Находим позицию среди задач с due_date по дате
            tasks_with_due = list(new_column.tasks.filter(due_date__isnull=False).exclude(id=task.id).order_by('due_date', 'order'))
            insert_position = 0
            for i, t in enumerate(tasks_with_due):
                if task.due_date < t.due_date:
                    insert_position = i
                    break
                insert_position = i + 1
            
            # Перемещаем все задачи без due_date вниз
            max_due_order = len(tasks_with_due) + 1
            new_column.tasks.filter(due_date__isnull=True).update(order=F('order') + max_due_order)
            # Устанавливаем порядок задачи с due_date
            task.order = insert_position
            # Обновляем порядок других задач с due_date после позиции вставки
            for i, t in enumerate(tasks_with_due[insert_position:], start=insert_position + 1):
                if t.order != i:
                    t.order = i
                    t.save()
        else:
            # Задача без due_date - учитываем позицию среди задач без due_date
            # Считаем только задачи без due_date для определения позиции
            tasks_without_due = list(new_column.tasks.filter(due_date__isnull=True).exclude(id=task.id).order_by('order'))
            tasks_with_due_count = new_column.tasks.filter(due_date__isnull=False).exclude(id=task.id).count()
            
            if new_order < len(tasks_without_due):
                # Вставляем на позицию new_order среди задач без due_date
                target_task = tasks_without_due[new_order]
                target_order = target_task.order
                new_column.tasks.filter(due_date__isnull=True, order__gte=target_order).exclude(id=task.id).update(order=F('order') + 1)
                task.order = target_order
            else:
                # В конец задач без due_date
                if tasks_without_due:
                    max_order = tasks_without_due[-1].order
                    task.order = max_order + 1
                else:
                    # Если нет задач без due_date, ставим после задач с due_date
                    task.order = tasks_with_due_count

        # Перемещаем задачу
        task.column = new_column
        task.save()

        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)
