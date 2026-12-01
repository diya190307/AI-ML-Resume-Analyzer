
import json

from django.apps import apps
from django.core import serializers
from django.utils import timezone

from .models import SyncEvent


def process_sync_event(event):

    model = apps.get_model(
        event.app_label,
        event.model_name
    )

    # Handle Many-to-Many synchronization
    if (
        isinstance(event.payload, dict)
        and event.payload.get('_sync_type') == 'm2m'
    ):

        instance = model.objects.using('mssql').get(
            pk=event.object_pk
        )

        field_name = event.payload['field']
        action = event.payload['action']
        related_ids = event.payload.get('related_ids', [])

        relation = getattr(instance, field_name)

        if action == 'post_add' and related_ids:
            relation.add(*related_ids)

        elif action == 'post_remove' and related_ids:
            relation.remove(*related_ids)

        elif action == 'post_clear':
            relation.clear()

        return

    # Handle normal DELETE
    if event.operation == 'DELETE':

        model.objects.using('mssql').filter(
            pk=event.object_pk
        ).delete()

    # Handle normal CREATE and UPDATE
    else:

        serialized_data = json.dumps(event.payload)

        objects = serializers.deserialize(
            'json',
            serialized_data,
            using='mssql'
        )

        for item in objects:
            item.save(using='mssql')


def process_pending_events(limit=100):

    events = SyncEvent.objects.using('default').filter(
        processed_at__isnull=True
    ).order_by('created_at')[:limit]

    results = {
        'success': 0,
        'failed': 0
    }

    for event in events:

        try:
            process_sync_event(event)

            SyncEvent.objects.using('default').filter(
                pk=event.pk
            ).update(
                processed_at=timezone.now(),
                last_error=''
            )

            results['success'] += 1

        except Exception as error:

            SyncEvent.objects.using('default').filter(
                pk=event.pk
            ).update(
                attempts=event.attempts + 1,
                last_error=str(error)
            )

            results['failed'] += 1

    return results
