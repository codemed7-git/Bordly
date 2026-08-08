from django.core.management.base import BaseCommand
from kanban.models import Board, Column, Task
from datetime import date, timedelta
import random


class Command(BaseCommand):
    help = 'Заполняет базу данных бытовыми задачами и доской аналитика/ML-инженера'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Начинаю заполнение базы данных...'))
        
        # Очистка существующих данных
        self.stdout.write('Очистка существующих данных...')
        Task.objects.all().delete()
        Column.objects.all().delete()
        Board.objects.all().delete()
        
        # Стандартные колонки
        standard_columns = ['to do', 'doing', 'introduce', 'done']
        
        # Бытовые задачи
        household_tasks = [
            {
                'title': 'Купить продукты на неделю',
                'description': 'Молоко, хлеб, яйца, овощи, фрукты, мясо, крупы',
                'priority': 'high',
                'column': 'to do'
            },
            {
                'title': 'Заплатить за коммунальные услуги',
                'description': 'Электричество, вода, интернет, отопление',
                'priority': 'high',
                'column': 'to do'
            },
            {
                'title': 'Записаться к стоматологу',
                'description': 'Проверить зубы и сделать чистку',
                'priority': 'medium',
                'column': 'to do'
            },
            {
                'title': 'Починить кран на кухне',
                'description': 'Кран протекает, нужно вызвать сантехника',
                'priority': 'medium',
                'column': 'doing'
            },
            {
                'title': 'Стирка и глажка белья',
                'description': 'Постирать одежду и погладить рубашки',
                'priority': 'low',
                'column': 'doing'
            },
            {
                'title': 'Убраться в квартире',
                'description': 'Пропылесосить, протереть пыль, помыть полы',
                'priority': 'medium',
                'column': 'introduce'
            },
            {
                'title': 'Забрать посылку с почты',
                'description': 'Посылка пришла, нужно забрать до конца недели',
                'priority': 'low',
                'column': 'introduce'
            },
            {
                'title': 'Помыть машину',
                'description': 'Заехать на автомойку или помыть самому',
                'priority': 'low',
                'column': 'to do'
            },
            {
                'title': 'Записаться в спортзал',
                'description': 'Найти хороший зал рядом с домом и записаться',
                'priority': 'medium',
                'column': 'to do'
            },
            {
                'title': 'Купить подарок на день рождения друга',
                'description': 'День рождения через неделю, нужно выбрать подарок',
                'priority': 'medium',
                'column': 'to do'
            },
            {
                'title': 'Обновить документы',
                'description': 'Проверить срок действия паспорта и водительских прав',
                'priority': 'low',
                'column': 'to do'
            },
            {
                'title': 'Позвонить родителям',
                'description': 'Долго не звонил, нужно навестить или позвонить',
                'priority': 'high',
                'column': 'doing'
            },
            {
                'title': 'Заказать новые очки',
                'description': 'Рецепт готов, нужно заказать новые очки',
                'priority': 'medium',
                'column': 'introduce'
            },
            {
                'title': 'Сдать старую технику на переработку',
                'description': 'Старый телефон и ноутбук нужно сдать в пункт приема',
                'priority': 'low',
                'column': 'to do'
            },
            {
                'title': 'Запланировать отпуск',
                'description': 'Выбрать даты, купить билеты, забронировать отель',
                'priority': 'medium',
                'column': 'to do'
            },
            {
                'title': 'Купить новую мебель',
                'description': 'Нужен новый диван в гостиную, посмотреть варианты',
                'priority': 'low',
                'column': 'to do'
            },
            {
                'title': 'Поменять лампочки',
                'description': 'В коридоре и на кухне перегорели лампочки',
                'priority': 'low',
                'column': 'done'
            },
            {
                'title': 'Оплатить кредит',
                'description': 'Ежемесячный платеж по кредитной карте',
                'priority': 'high',
                'column': 'done'
            },
            {
                'title': 'Забрать вещи из химчистки',
                'description': 'Костюм и пальто готовы, нужно забрать',
                'priority': 'low',
                'column': 'done'
            },
            {
                'title': 'Записаться на курсы английского',
                'description': 'Найти хорошие курсы и записаться на пробное занятие',
                'priority': 'medium',
                'column': 'introduce'
            },
        ]
        
        # Задачи аналитика/ML-инженера
        ml_tasks = [
            {
                'title': 'Подготовить датасет для обучения модели',
                'description': 'Собрать данные, провести очистку и разметку',
                'priority': 'high',
                'column': 'to do'
            },
            {
                'title': 'Провести EDA (Exploratory Data Analysis)',
                'description': 'Изучить распределения, корреляции, выбросы в данных',
                'priority': 'high',
                'column': 'doing'
            },
            {
                'title': 'Настроить feature engineering',
                'description': 'Создать новые признаки, нормализовать данные',
                'priority': 'high',
                'column': 'doing'
            },
            {
                'title': 'Обучить baseline модель',
                'description': 'Обучить простую модель для сравнения результатов',
                'priority': 'medium',
                'column': 'introduce'
            },
            {
                'title': 'Провести эксперименты с разными моделями',
                'description': 'Попробовать Random Forest, XGBoost, Neural Networks',
                'priority': 'high',
                'column': 'to do'
            },
            {
                'title': 'Настроить гиперпараметры',
                'description': 'Использовать GridSearch или Optuna для оптимизации',
                'priority': 'medium',
                'column': 'to do'
            },
            {
                'title': 'Валидация модели',
                'description': 'Провести кросс-валидацию и проверить на тестовой выборке',
                'priority': 'high',
                'column': 'introduce'
            },
            {
                'title': 'Создать дашборд для визуализации результатов',
                'description': 'Построить графики метрик, confusion matrix, ROC curve',
                'priority': 'medium',
                'column': 'to do'
            },
            {
                'title': 'Подготовить презентацию для стейкхолдеров',
                'description': 'Собрать результаты анализа и выводы в презентацию',
                'priority': 'medium',
                'column': 'to do'
            },
            {
                'title': 'Деплой модели в production',
                'description': 'Развернуть модель на сервере, настроить API',
                'priority': 'high',
                'column': 'to do'
            },
            {
                'title': 'Настроить мониторинг модели',
                'description': 'Отслеживать метрики в production, настроить алерты',
                'priority': 'medium',
                'column': 'to do'
            },
            {
                'title': 'Провести A/B тестирование',
                'description': 'Сравнить новую модель со старой на реальных данных',
                'priority': 'high',
                'column': 'introduce'
            },
            {
                'title': 'Оптимизировать производительность модели',
                'description': 'Ускорить инференс, уменьшить размер модели',
                'priority': 'low',
                'column': 'to do'
            },
            {
                'title': 'Документировать процесс',
                'description': 'Написать документацию по модели, API, процессу обучения',
                'priority': 'medium',
                'column': 'to do'
            },
            {
                'title': 'Провести code review',
                'description': 'Проверить код коллег, убедиться в качестве',
                'priority': 'medium',
                'column': 'doing'
            },
            {
                'title': 'Изучить новые методы ML',
                'description': 'Прочитать статьи по новым подходам в области',
                'priority': 'low',
                'column': 'to do'
            },
            {
                'title': 'Настроить CI/CD для ML pipeline',
                'description': 'Автоматизировать процесс обучения и деплоя моделей',
                'priority': 'medium',
                'column': 'introduce'
            },
            {
                'title': 'Провести анализ бизнес-метрик',
                'description': 'Оценить влияние модели на бизнес-показатели',
                'priority': 'high',
                'column': 'done'
            },
            {
                'title': 'Завершить спринт',
                'description': 'Подвести итоги спринта, обновить бэклог',
                'priority': 'medium',
                'column': 'done'
            },
        ]
        
        # Создание доски с бытовыми задачами
        self.stdout.write('\nСоздание доски "Бытовые задачи"...')
        household_board = Board.objects.create(
            title='Бытовые задачи',
            description='Ежедневные и еженедельные бытовые задачи'
        )
        
        # Создание стандартных колонок
        columns_dict = {}
        for order, col_title in enumerate(standard_columns):
            column = Column.objects.create(
                board=household_board,
                title=col_title,
                order=order
            )
            columns_dict[col_title] = column
        
        # Добавление бытовых задач
        for task_data in household_tasks:
            column = columns_dict[task_data['column']]
            task_order = column.tasks.count()
            
            # Случайная дата выполнения
            days_offset = random.randint(-3, 14)
            due_date = date.today() + timedelta(days=days_offset) if random.random() > 0.4 else None
            
            Task.objects.create(
                column=column,
                title=task_data['title'],
                description=task_data['description'],
                priority=task_data['priority'],
                order=task_order,
                due_date=due_date
            )
        
        self.stdout.write(f'  Создано {len(household_tasks)} бытовых задач')
        
        # Создание доски аналитика/ML-инженера
        self.stdout.write('\nСоздание доски "Работа аналитика и ML-инженера"...')
        ml_board = Board.objects.create(
            title='Работа аналитика и ML-инженера',
            description='Задачи по анализу данных и машинному обучению'
        )
        
        # Создание стандартных колонок для ML доски
        ml_columns_dict = {}
        for order, col_title in enumerate(standard_columns):
            column = Column.objects.create(
                board=ml_board,
                title=col_title,
                order=order
            )
            ml_columns_dict[col_title] = column
        
        # Добавление ML задач
        for task_data in ml_tasks:
            column = ml_columns_dict[task_data['column']]
            task_order = column.tasks.count()
            
            # Случайная дата выполнения
            days_offset = random.randint(-2, 21)
            due_date = date.today() + timedelta(days=days_offset) if random.random() > 0.3 else None
            
            Task.objects.create(
                column=column,
                title=task_data['title'],
                description=task_data['description'],
                priority=task_data['priority'],
                order=task_order,
                due_date=due_date
            )
        
        self.stdout.write(f'  Создано {len(ml_tasks)} задач по ML')
        
        # Статистика
        total_boards = Board.objects.count()
        total_columns = Column.objects.count()
        total_tasks = Task.objects.count()
        
        self.stdout.write(self.style.SUCCESS(f'\n✅ Заполнение завершено!'))
        self.stdout.write(f'   Досок: {total_boards}')
        self.stdout.write(f'   Колонок: {total_columns}')
        self.stdout.write(f'   Задач: {total_tasks}')
