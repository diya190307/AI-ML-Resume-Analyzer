
import json

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.core import serializers
from django.contrib.auth.models import User

from users.models import UserProfile
from resume_analyzer.models import Resume
from db_sync.models import SyncEvent


SYNC_MODELS = [
    User,
    UserProfile,
    Resume,
]


@receiver(post_save)
def create_sync_event(sender, instance, created, using, raw=False, **kwargs):

    if using != 'default' or raw:
        return

    if sender not in SYNC_MODELS:
        return

    payload = json.loads(
        serializers.serialize('json', [instance])
    )

    operation = 'CREATE' if created else 'UPDATE'

    SyncEvent.objects.using('default').create(
        app_label=instance._meta.app_label,
        model_name=instance._meta.model_name,
        object_pk=str(instance.pk),
        operation=operation,
        payload=payload
    )


@receiver(post_delete)
def create_delete_event(sender, instance, using, **kwargs):

    if using != 'default':
        return

    if sender not in SYNC_MODELS:
        return

    SyncEvent.objects.using('default').create(
        app_label=instance._meta.app_label,
        model_name=instance._meta.model_name,
        object_pk=str(instance.pk),
        operation='DELETE',
        payload={}
    )
