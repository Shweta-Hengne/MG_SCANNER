
import uuid
from django.db import models


PROJECT_CHOICES = [
    ('Skylarck', 'Skylarck'),
    ('Tigra', 'Tigra'),
    ('Star-z', 'Star-z'),
    ('Polestar', 'Polestar'),
    ('LCV', 'LCV'),
    ('Glider', 'Glider'),
]


class Part(models.Model):
    serial_number = models.CharField(max_length=50, unique=True)

    part_name = models.CharField(
        max_length=150,
        blank=True,
        default="Part name not entered"
    )

    project_name = models.CharField(
        max_length=50,
        choices=PROJECT_CHOICES,
        blank=True,
        default=''
    )

    qr_token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    production_date = models.DateField()

    gelcoating_production_date = models.DateField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    mould_no = models.CharField(
        max_length=50,
        blank=True,
        default=''
    )

    gelcoat_batch_no = models.CharField(
        max_length=50,
        blank=True,
        default=''
    )

    resin_batch_no = models.CharField(
        max_length=50,
        blank=True,
        default=''
    )

    is_rejected = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.serial_number} - {self.part_name}"


class PartStage(models.Model):

    STAGE_CHOICES = [
        ('Gelcoating', 'Gelcoating'),
        ('Hand Lamination', 'Hand Lamination'),
        ('Trimming', 'Trimming'),
        ('Finishing', 'Finishing'),
        ('QC', 'QC'),
        ('Dispatch', 'Dispatch'),
    ]

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Rework Required', 'Rework Required'),
        ('Passed', 'Passed'),
        ('Rejected', 'Rejected'),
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

    updated_at = models.DateTimeField(auto_now=True)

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


class RejectionApprover(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True
    )

    password_hash = models.CharField(
        max_length=256
    )

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class InspectionRecord(models.Model):

    RESULT_CHOICES = [
        ('OK', 'OK'),
        ('NOT OK', 'NOT OK'),
        ('REJECT', 'REJECT'),
    ]

    stage = models.ForeignKey(
        PartStage,
        on_delete=models.CASCADE,
        related_name='inspection_records'
    )

    defect_name = models.CharField(max_length=150)

    result = models.CharField(
        max_length=10,
        choices=RESULT_CHOICES
    )

    worker_name = models.CharField(
        max_length=100,
        blank=True
    )

    rejected_by = models.CharField(
        max_length=100,
        blank=True,
        default=''
    )

    approved_by = models.CharField(
        max_length=100,
        blank=True,
        default=''
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.stage} - {self.defect_name} - {self.result}"
