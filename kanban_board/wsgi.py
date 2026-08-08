"""
WSGI config for kanban_board project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kanban_board.settings')

application = get_wsgi_application()
