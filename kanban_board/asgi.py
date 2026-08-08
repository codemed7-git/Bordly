"""
ASGI config for kanban_board project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kanban_board.settings')

application = get_asgi_application()
