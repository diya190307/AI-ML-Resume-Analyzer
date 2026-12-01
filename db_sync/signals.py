
import json

from django.db.models.signals import post_save, post_delete, m2m_changed
from django.dispatch import receiver
from django.core import serializers
from django.contrib.auth.models import User, Group

from users.models import UserProfile
from resume_analyzer.models import Resume
from db_sync.models import SyncEvent


SYNC_MODELS = [
    User,
    Group,
    UserProfile,
    Resume,
]

M2M_SYNC_FIELDS = {
    User.groups.through: 'groups',
    User.user_permissions.through: 'user_permissions',
    Group.permissions.through: 'permissions',
}
M2M_REVERSE_FIELDS = {
    User.groups.through: 'user_set',
    User.user_permissions.through: 'user_set',
    Group.permissions.through: 'group_set',
}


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


@receiver(m2m_changed, sender=User.groups.through)
@receiver(m2m_changed, sender=User.user_permissions.through)
@receiver(m2m_changed, sender=Group.permissions.through)
def create_m2m_sync_event(
    sender, instance, action, reverse, pk_set, using, **kwargs
):

    if using != 'default':
       return

    if action not in ('post_add', 'post_remove', 'post_clear'):
        return

    if reverse:
        field_name = M2M_REVERSE_FIELDS.get(sender)
    else:
         field_name = M2M_SYNC_FIELDS.get(sender)
    if not field_name:
        return

    payload = {
        '_sync_type': 'm2m',
        'field': field_name,
        'action': action,
        'related_ids': sorted(list(pk_set)) if pk_set else [],
    }

    SyncEvent.objects.using('default').create(
        app_label=instance._meta.app_label,
        model_name=instance._meta.model_name,
        object_pk=str(instance.pk),
        operation='UPDATE',
        payload=payload
    )
