from django.contrib import admin
from .models import Part


@admin.register(Part)
class PartAdmin(admin.ModelAdmin):

    list_display = (
        'serial_number',
        'production_date',
        'created_at',
    )

    search_fields = ('serial_number',)

    list_filter = ('production_date',)