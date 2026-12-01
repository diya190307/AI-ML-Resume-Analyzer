
from django.apps import AppConfig


class DbSyncConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'db_sync'

    def ready(self):
        import db_sync.signals
