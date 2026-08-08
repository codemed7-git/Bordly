// Drag and Drop functionality
document.addEventListener('DOMContentLoaded', function() {
    const kanbanBoard = document.getElementById('kanbanBoard');
    if (!kanbanBoard) return;


    let draggedTask = null;
    let draggedFromColumn = null;

    // Task cards drag events
    const taskCards = document.querySelectorAll('.task-card');
    taskCards.forEach(card => {
        card.addEventListener('dragstart', handleDragStart);
        card.addEventListener('dragend', handleDragEnd);
    });

    // Column drop zones - добавляем обработчики на колонки и контейнеры задач
    const columns = document.querySelectorAll('.kanban-column');
    columns.forEach(column => {
        const tasksContainer = column.querySelector('.tasks-container');
        
        // Обработчики на контейнере задач
        tasksContainer.addEventListener('dragover', handleDragOver);
        tasksContainer.addEventListener('drop', handleDrop);
        tasksContainer.addEventListener('dragenter', handleDragEnter);
        tasksContainer.addEventListener('dragleave', handleDragLeave);
        
        // Обработчики на самой колонке для лучшего захвата
        column.addEventListener('dragover', handleDragOver);
        column.addEventListener('drop', function(e) {
            const tasksContainer = this.querySelector('.tasks-container');
            if (tasksContainer) {
                handleDrop.call(tasksContainer, e);
            }
        });
        column.addEventListener('dragenter', function(e) {
            const tasksContainer = this.querySelector('.tasks-container');
            if (tasksContainer) {
                handleDragEnter.call(tasksContainer, e);
            }
        });
        column.addEventListener('dragleave', function(e) {
            const tasksContainer = this.querySelector('.tasks-container');
            if (tasksContainer) {
                handleDragLeave.call(tasksContainer, e);
            }
        });
    });

    function handleDragStart(e) {
        draggedTask = this;
        draggedFromColumn = this.closest('.kanban-column');
        this.classList.add('dragging');
        e.dataTransfer.effectAllowed = 'move';
        e.dataTransfer.setData('text/html', this.innerHTML);
    }

    function handleDragEnd(e) {
        this.classList.remove('dragging');
        // Remove visual feedback
        document.querySelectorAll('.kanban-column').forEach(col => {
            col.classList.remove('drag-over');
        });
        // Удаляем все индикаторы
        document.querySelectorAll('.drop-indicator').forEach(indicator => {
            indicator.remove();
        });
        // Скрываем empty-column если появились задачи
        const allContainers = document.querySelectorAll('.tasks-container');
        allContainers.forEach(container => {
            const hasTasks = container.querySelector('.task-card');
            const emptyColumn = container.querySelector('.empty-column');
            if (hasTasks && emptyColumn) {
                emptyColumn.style.display = 'none';
            } else if (!hasTasks && emptyColumn) {
                emptyColumn.style.display = 'block';
            }
        });
    }

    function handleDragOver(e) {
        if (e.preventDefault) {
            e.preventDefault();
        }
        e.dataTransfer.dropEffect = 'move';
        
        // Показываем индикатор позиции вставки
        if (draggedTask && this.classList.contains('tasks-container')) {
            showDropIndicator(this, e.clientY);
        }
        
        return false;
    }

    function handleDragEnter(e) {
        this.closest('.kanban-column').classList.add('drag-over');
    }

    function handleDragLeave(e) {
        // Only remove class if we're leaving the column, not just moving between children
        if (!this.contains(e.relatedTarget)) {
            this.closest('.kanban-column').classList.remove('drag-over');
            hideDropIndicator(this);
        }
    }

    function showDropIndicator(container, yPosition) {
        // Удаляем старый индикатор, если есть
        hideDropIndicator(container);
        
        const tasks = Array.from(container.querySelectorAll('.task-card:not(.dragging)'));
        let insertBefore = null;
        
        for (let i = 0; i < tasks.length; i++) {
            const taskRect = tasks[i].getBoundingClientRect();
            const taskCenterY = taskRect.top + taskRect.height / 2;
            
            if (yPosition < taskCenterY) {
                insertBefore = tasks[i];
                break;
            }
        }
        
        // Создаем индикатор
        const indicator = document.createElement('div');
        indicator.className = 'drop-indicator';
        indicator.style.height = '2px';
        indicator.style.background = 'var(--primary-color)';
        indicator.style.margin = '2px 0';
        indicator.style.borderRadius = '1px';
        
        if (insertBefore) {
            container.insertBefore(indicator, insertBefore);
        } else {
            container.appendChild(indicator);
        }
    }

    function hideDropIndicator(container) {
        const indicator = container.querySelector('.drop-indicator');
        if (indicator) {
            indicator.remove();
        }
    }

    function handleDrop(e) {
        if (e.stopPropagation) {
            e.stopPropagation();
        }

        e.preventDefault();

        const dropColumn = this.closest('.kanban-column');
        if (!dropColumn) {
            // Если не попали в колонку, попробуем найти ближайшую
            const columns = document.querySelectorAll('.kanban-column');
            let closestColumn = null;
            let closestDistance = Infinity;
            
            columns.forEach(col => {
                const rect = col.getBoundingClientRect();
                const distance = Math.abs(e.clientX - (rect.left + rect.width / 2));
                if (distance < closestDistance) {
                    closestDistance = distance;
                    closestColumn = col;
                }
            });
            
            if (closestColumn) {
                const tasksContainer = closestColumn.querySelector('.tasks-container');
                if (tasksContainer) {
                    insertTaskAtPosition(tasksContainer, draggedTask, e.clientY);
                    const newColumnId = closestColumn.dataset.columnId;
                    const taskId = draggedTask.dataset.taskId;
                    const tasksInContainer = Array.from(tasksContainer.querySelectorAll('.task-card:not(.dragging)'));
                    const draggedTaskDueDate = draggedTask.querySelector('.task-due-date');
                    const hasDueDate = draggedTaskDueDate !== null;
                    
                    let newOrder;
                    if (hasDueDate) {
                        newOrder = 0;
                    } else {
                        const tasksWithoutDue = tasksInContainer.filter(t => !t.querySelector('.task-due-date'));
                        newOrder = tasksWithoutDue.indexOf(draggedTask);
                        if (newOrder === -1) {
                            newOrder = tasksWithoutDue.length;
                        }
                    }
                    moveTask(taskId, newColumnId, newOrder);
                }
            }
            return false;
        }

        const newColumnId = dropColumn.dataset.columnId;
        const taskId = draggedTask.dataset.taskId;

        // Move task visually at specific position
        insertTaskAtPosition(this, draggedTask, e.clientY);
        hideDropIndicator(this);
        dropColumn.classList.remove('drag-over');

        // Calculate new order (position in the column, исключая задачи с due_date)
        const tasks = Array.from(this.querySelectorAll('.task-card:not(.dragging)'));
        const draggedTaskDueDate = draggedTask.querySelector('.task-due-date');
        const hasDueDate = draggedTaskDueDate !== null;
        
        let newOrder;
        if (hasDueDate) {
            // Задачи с due_date всегда в начале
            newOrder = 0;
        } else {
            // Для задач без due_date считаем позицию среди таких же задач
            const tasksWithoutDue = tasks.filter(t => !t.querySelector('.task-due-date'));
            newOrder = tasksWithoutDue.indexOf(draggedTask);
            if (newOrder === -1) {
                newOrder = tasksWithoutDue.length;
            }
        }

        // Send AJAX request to update task position
        moveTask(taskId, newColumnId, newOrder);

        return false;
    }

    function insertTaskAtPosition(container, task, yPosition) {
        const tasks = Array.from(container.querySelectorAll('.task-card:not(.dragging)'));
        const draggedTaskDueDate = task.querySelector('.task-due-date');
        const hasDueDate = draggedTaskDueDate !== null;
        
        // Если задача с due_date, всегда в начало
        if (hasDueDate) {
            const firstTask = container.querySelector('.task-card:not(.dragging)');
            if (firstTask) {
                container.insertBefore(task, firstTask);
            } else {
                container.appendChild(task);
            }
            return;
        }
        
        // Для задач без due_date ищем позицию среди таких же задач
        const tasksWithoutDue = tasks.filter(t => !t.querySelector('.task-due-date'));
        let insertBefore = null;
        
        for (let i = 0; i < tasksWithoutDue.length; i++) {
            const taskRect = tasksWithoutDue[i].getBoundingClientRect();
            const taskCenterY = taskRect.top + taskRect.height / 2;
            
            if (yPosition < taskCenterY) {
                insertBefore = tasksWithoutDue[i];
                break;
            }
        }
        
        if (insertBefore) {
            container.insertBefore(task, insertBefore);
        } else {
            // Вставляем после всех задач без due_date, но перед empty-column если есть
            const lastTaskWithoutDue = tasksWithoutDue.length > 0 ? tasksWithoutDue[tasksWithoutDue.length - 1] : null;
            const emptyColumn = container.querySelector('.empty-column');
            
            if (lastTaskWithoutDue) {
                // Вставляем после последней задачи без due_date
                const nextSibling = lastTaskWithoutDue.nextSibling;
                if (nextSibling && nextSibling.classList && nextSibling.classList.contains('task-card')) {
                    container.insertBefore(task, nextSibling);
                } else {
                    container.insertBefore(task, emptyColumn || null);
                }
            } else {
                // Если нет задач без due_date, вставляем после задач с due_date
                const firstTaskWithoutDue = container.querySelector('.task-card:not(.dragging)');
                if (firstTaskWithoutDue) {
                    // Находим последнюю задачу с due_date
                    let lastTaskWithDue = null;
                    for (let i = tasks.length - 1; i >= 0; i--) {
                        if (tasks[i].querySelector('.task-due-date')) {
                            lastTaskWithDue = tasks[i];
                            break;
                        }
                    }
                    if (lastTaskWithDue) {
                        container.insertBefore(task, lastTaskWithDue.nextSibling);
                    } else {
                        container.insertBefore(task, emptyColumn || null);
                    }
                } else {
                    container.insertBefore(task, emptyColumn || null);
                }
            }
        }
    }
});

// AJAX function to move task
function moveTask(taskId, columnId, order) {
    const csrftoken = getCookie('csrftoken');
    
    fetch('/task/move/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrftoken
        },
        body: JSON.stringify({
            task_id: taskId,
            column_id: columnId,
            order: order
        })
    })
    .then(response => response.json())
    .then(data => {
        if (!data.success) {
            console.error('Error moving task:', data.error);
            // Optionally reload page on error
            location.reload();
        }
    })
    .catch(error => {
        console.error('Error:', error);
        location.reload();
    });
}

// Get CSRF token from cookies
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Modal functions
function showCreateColumnModal() {
    document.getElementById('createColumnModal').style.display = 'block';
}

function closeCreateColumnModal() {
    document.getElementById('createColumnModal').style.display = 'none';
}

function showCreateTaskModal(columnId) {
    const modal = document.getElementById('createTaskModal');
    const form = document.getElementById('createTaskForm');
    form.action = `/column/${columnId}/task/create/`;
    modal.style.display = 'block';
}

function closeCreateTaskModal() {
    document.getElementById('createTaskModal').style.display = 'none';
}

function showEditTaskModal(taskId, title, description, priority, dueDate) {
    const modal = document.getElementById('editTaskModal');
    const form = document.getElementById('editTaskForm');
    form.action = `/task/${taskId}/update/`;
    
    // Убираем экранирование, если оно есть (Django escapejs добавляет обратные слеши)
    const unescape = (str) => {
        if (!str) return '';
        return str.replace(/\\'/g, "'")
                  .replace(/\\"/g, '"')
                  .replace(/\\\\/g, '\\')
                  .replace(/\\n/g, '\n');
    };
    
    document.getElementById('edit-task-title').value = unescape(title);
    document.getElementById('edit-task-description').value = unescape(description);
    document.getElementById('edit-task-priority').value = priority;
    if (dueDate) {
        document.getElementById('edit-task-due-date').value = dueDate;
    } else {
        document.getElementById('edit-task-due-date').value = '';
    }
    
    modal.style.display = 'block';
}

function closeEditTaskModal() {
    document.getElementById('editTaskModal').style.display = 'none';
}

// Close modals when clicking outside
window.onclick = function(event) {
    const modals = ['createColumnModal', 'createTaskModal', 'editTaskModal'];
    modals.forEach(modalId => {
        const modal = document.getElementById(modalId);
        if (event.target == modal) {
            modal.style.display = 'none';
        }
    });
}

// Add drag-over styling
const style = document.createElement('style');
style.textContent = `
    .kanban-column.drag-over {
        background-color: #f0f8ff;
        border: 2px dashed var(--primary-color);
    }
`;
document.head.appendChild(style);
