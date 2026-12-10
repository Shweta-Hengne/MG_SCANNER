
import uuid
from django.db import models

class Part(models.Model):

    serial_number = models.CharField(
        max_length=50,
        unique=True
    )

    qr_token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    production_date = models.DateField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.serial_number


class PartStage(models.Model):

    STAGE_CHOICES = [
        ('Gelcoating', 'Gelcoating'),
        ('Hand Lamination', 'Hand Lamination'),
        ('Trimming', 'Trimming'),
        ('Casting', 'Casting'),
    ]

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Rework Required', 'Rework Required'),
        ('Passed', 'Passed'),
    ]

    part = models.ForeignKey(
        Part,
        on_delete=models.CASCADE,
        related_name='stages'
    )

    stage_name = models.CharField(
        max_length=100,
        choices=STAGE_CHOICES
    )

    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    stage_order = models.PositiveSmallIntegerField()

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['stage_order']

        constraints = [
            models.UniqueConstraint(
                fields=['part', 'stage_name'],
                name='unique_part_production_stage'
            )
        ]

    def __str__(self):
        return f"{self.part.serial_number} - {self.stage_name}"
