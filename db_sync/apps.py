import os
from django.apps import AppConfig


class DbSyncConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'db_sync'

    def ready(self):
        if os.getenv('ENABLE_DB_SYNC', 'True').lower() == 'true':
            import db_sync.signals