
import json

from django.apps import apps
from django.core import serializers
from django.db import transaction
from django.utils import timezone

from .models import SyncEvent


def process_sync_event(event):
    """
    Transfers one queued SQLite event to MSSQL.
    """

    model = apps.get_model(
        event.app_label,
        event.model_name
    )

    if event.operation == 'DELETE':
        model.objects.using('mssql').filter(
            pk=event.object_pk
        ).delete()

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
    """
    Processes pending events from SQLite.
    Failed events remain available for retry.
    """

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
