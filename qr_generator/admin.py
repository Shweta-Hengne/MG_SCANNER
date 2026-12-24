
from django.contrib import admin

from .models import (
    Part,
    PartStage,
    InspectionRecord,
    RejectionApprover
)


@admin.register(Part)
class PartAdmin(admin.ModelAdmin):

    list_display = (
        'serial_number',
        'project_name',
        'part_name',
        'production_date',
        'is_rejected',
        'created_at',
    )

    search_fields = (
        'serial_number',
        'part_name',
        'project_name',
    )

    list_filter = (
        'production_date',
        'project_name',
        'is_rejected',
    )


@admin.register(PartStage)
class PartStageAdmin(admin.ModelAdmin):

    list_display = (
        'part',
        'stage_name',
        'status',
        'stage_order',
        'updated_at',
    )

    search_fields = (
        'part__serial_number',
        'stage_name',
    )

    list_filter = (
        'stage_name',
        'status',
    )


@admin.register(InspectionRecord)
class InspectionRecordAdmin(admin.ModelAdmin):

    list_display = (
        'stage',
        'defect_name',
        'result',
        'worker_name',
        'rejected_by',
        'approved_by',
        'created_at',
    )

    search_fields = (
        'stage__part__serial_number',
        'defect_name',
        'worker_name',
        'rejected_by',
        'approved_by',
    )

    list_filter = (
        'result',
        'stage__stage_name',
        'created_at',
    )

    readonly_fields = (
        'created_at',
    )


@admin.register(RejectionApprover)
class RejectionApproverAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'is_active',
    )

    search_fields = (
        'name',
    )

    list_filter = (
        'is_active',
    )
