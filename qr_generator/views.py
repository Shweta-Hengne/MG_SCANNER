import qrcode
import base64

from io import BytesIO
from datetime import datetime
from django.shortcuts import render, get_object_or_404
from django.utils import timezone
from django.db import transaction
from django.urls import reverse

from .models import Part, PartStage


# ==========================================
# 1. DAILY QR CODE GENERATOR
# ==========================================

def home(request):

    generated_parts = []
    error = None

    today = timezone.localdate()

    if request.method == 'POST':

        try:
            # Get production date
            production_date = datetime.strptime(
                request.POST.get('production_date'),
                '%Y-%m-%d'
            ).date()

            # Get number of parts
            quantity = int(request.POST.get('quantity'))

            # Validate quantity
            if quantity < 1 or quantity > 500:
                raise ValueError(
                    "Enter quantity between 1 and 500."
                )

            with transaction.atomic():

                # Get existing parts for selected date
                existing_parts = Part.objects.filter(
                    production_date=production_date
                )

                existing_count = existing_parts.count()

                # Check daily QR limit
                if existing_count + quantity > 500:
                    raise ValueError(
                        f"Only {500 - existing_count} QR codes "
                        "are available for this date."
                    )

                # Generate date-wise serial number
                prefix = (
                    f"MG-{production_date.strftime('%Y%m%d')}-"
                )

                old_serials = existing_parts.values_list(
                    'serial_number',
                    flat=True
                )

                last_number = max(
                    [
                        int(serial.split('-')[-1])
                        for serial in old_serials
                    ],
                    default=0
                )

                # Generate unique QR codes
                for i in range(1, quantity + 1):

                    serial_number = (
                        f"{prefix}{last_number + i:03d}"
                    )

                    # Save part in database
                    part = Part.objects.create(
                        serial_number=serial_number,
                        production_date=production_date
                    )

                    # Create website URL inside QR
                    part_url = request.build_absolute_uri(
                        reverse(
                            'part_detail',
                            kwargs={'token': part.qr_token}
                        )
                    )

                    # Generate QR image
                    qr = qrcode.make(part_url)

                    buffer = BytesIO()
                    qr.save(buffer, format='PNG')

                    qr_base64 = base64.b64encode(
                        buffer.getvalue()
                    ).decode('utf-8')

                    generated_parts.append({
                        'serial_number': serial_number,
                        'qr_image': qr_base64,
                    })

        except (ValueError, TypeError) as e:
            error = str(e)

    return render(
        request,
        'qr_generator/home.html',
        {
            'today': today.isoformat(),
            'generated_parts': generated_parts,
            'error': error,
        }
    )

def part_detail(request, token):
    part = get_object_or_404(Part, qr_token=token)

    stages = [
        'Gelcoating',
        'Hand Lamination',
        'Trimming',
        'Casting',
    ]

    for index, stage in enumerate(stages, start=1):
        PartStage.objects.get_or_create(
            part=part,
            stage_name=stage,
            defaults={
                'stage_order': index,
                'status': 'Pending'
            }
        )

    part_stages = PartStage.objects.filter(
        part=part
    ).order_by('stage_order')

    return render(request, 'qr_generator/part_detail.html', {
        'part': part,
        'part_stages': part_stages,
    })

    # Get all production stages
    part_stages = part.stages.all()

    # Display part information
    return render(
        request,
        'qr_generator/part_detail.html',
        {
            'part': part,
            'stages': part_stages,
        }
    )
