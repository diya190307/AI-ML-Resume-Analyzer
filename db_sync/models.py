from django.db import models

# Create your models here.

class SyncEvent(models.Model):

    OPERATION_CHOICES = [
        ('CREATE', 'Create'),
        ('UPDATE', 'Update'),
        ('DELETE', 'Delete'),
    ]

    app_label = models.CharField(max_length=100)
    model_name = models.CharField(max_length=100)
    object_pk = models.CharField(max_length=100)

    operation = models.CharField(
        max_length=10,
        choices=OPERATION_CHOICES
    )

    payload = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    attempts = models.PositiveIntegerField(default=0)

    processed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    last_error = models.TextField(blank=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.model_name} - {self.operation}"
