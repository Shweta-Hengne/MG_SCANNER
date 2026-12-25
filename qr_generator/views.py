import os
import qrcode
import base64

from io import BytesIO
from datetime import datetime

from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.db import transaction
from django.urls import reverse
from django.contrib.auth.hashers import check_password

from .models import (
    Part,
    PartStage,
    InspectionRecord,
    RejectionApprover,
    PROJECT_CHOICES
)


# PROJECT-WISE PART NAMES

PROJECT_PARTS = {
    'Glider': [
        'FRONT SHOW',
        'REAR SHOW',
        'FRONT BUMPER',
        'FOP',
        'FRONT INNER DOME',
        'FRONT CONNECTING DOME LH WITH LID',
        'FRONT CONNECTING DOME RH WITH LID',
        'DASHBOARD WITH LIDS',
        'AC HOSE PIPE COVER LH',
        'AC DRAIN PIPE COVER WITH LID',
        'HEAD REST PAD SINGLE',
        'HEAD REST PAD DOUBLE',
        'BOTTLE HOLDER',
        'REAR CONNECTING AC PIPE LH',
        'REAR CONNECTING AC PIPE RH',
        'EMG DOOR LOCK COVER',
        'FRONT CONNECTING DOME TOILET LH',
        'AIR FILTER REDUCER (6 INCH - 5 INCH)',
        'AIR FILTER REDUCER NEW',
        'DRIVER FOOT SMALL',
        'FOOT STEP BIG',
        'AIR INTAKE BOX',
        'GEAR LEVER COVER TATA',
        'DIESEL TANK COVER',
        'DIESEL TANK MOUTH CLOSER COVER TATA',
        'AD BLUE TANK COVER',
        'TOILET FLOOR - SMALL',
        'TOILET FLOOR - BIG',
    ],

    'Star-z': [
        'FRONT FACIA STAR Z',
        'REAR FACIA STAR Z',
        'FRONT BUMPER STAR Z',
        'FRONT FOP STAR Z',
        'VENTILATOR COVER STAR Z',
        'REAR EMG DOOR STAR Z',
        'FRONT INNER DOME WITH A PILLER STAR Z',
        'F.D CABINET COVER LH STAR Z',
        'F.D CABINET COVER RH STAR Z',
        'FRONT CONNECTING DOME RH STAR Z',
        'FRONT CONNECTING DOME LH STAR Z',
        'FRP AC PIPE HOSE COVER L/H STAR Z',
        'FRP AC DRAIN PIPE COVER WITH LIDS STAR Z',
        'DASH BOARD WITH LIDS STAR Z',
        'FOOT STEP SMALL STAR Z',
        'FOOT STEP BIG STAR Z',
        'AIR FILTER INTAKE BOX Z STAR Z',
        'AIR FILTER REDUCER (6 INCH TO 5 INCH) Z',
        'MAGZIN POUCH -',
        'DEISEL TANK MOUTH CLOSER COVER Z',
        'REAR EMG DOOR LOCK COVER - Z',
        'AD-BLUE TANK MOUTH CLOSING COVER Z',
        'REAR CONNECTING AC PIPE COVER LH STARZ',
        'REAR CONNECTING AC PIPE COVER RH - STAR Z',
        'AIR FILTER REDUCER (NEW) Z',
        'PASSENGER DOOR STAR Z',
        'EMR APERTURE FINISHER',
        'FRONT HOOK COVER -- SMALL',
        'FRONT GRILL',
        'PASS. DOOR (TIGRA)',
        'TOILET CONNECTING DOME LH WITH LID',
    ],

    'Tigra': [
        'TIGRA FRONT FACIA TOP MOULD',
        'TIGRA FRONT FACIA BUMPER MOULD',
        'TIGRA BUMPER JOINT PANEL',
        'TIGRA FOP OUTER SURFACE MOULD',
        'TIGRA FOP INNER SURFACE MOULD',
        'TIGRA REAR FACIA MOULD',
        'TIGRA REAR EMR DOOR OUTER PANEL MOULD',
        'TIGRA ENGUNE HOOD BASE WITH REVERSE FLANGE MOULD',
        'TIGRA BONNET OUTER WITH REVESRE FLANGE MOULD',
        'TIGRA BONNET INNER MOULD',
        'TIGRA DRIVER CABIN ROOF HATCH OUTER COVER MOULD',
        'TIGRA DRIVER CABIN ROOF HATCH INNER COVER MOULD',
        'TIGRA DASHBOARD',
        'TIGRA AC FLOW LOUVER BOX',
        'TIGRA DEFLECTOR',
        'TIGRA AIR REDUCER - PVC PIPE TO ELBOW',
        'TIGRA PASSENGER DOOR MECHANISM TOP COVER',
        'AIR FILTER INTAKE BOX Z STAR Z',
        'AIR FILTER REDUCER (6 INCH TO 5 INCH) Z',
    ],

    # Corrected key to match PROJECT_CHOICES: Skylarck
    'Skylarck': [
        'FRONT FACIA',
        'REAR FACIA (CLOSE DICKY)',
        'FOP',
        'FRONT BUMPER',
        'HEAD LIGHT LH & RH',
        'FRONT INNER DOME (TSRTC)',
        'REAR INNER DOME (TSRTC)',
        'DASHBOARD WITH LIDS',
        'SPEAKERS LH/RH',
        'AC HOSE PIPE COVER LH',
        'COASTING & FOP & HEAD LIGHT CASTING',
    ],

    'Polestar': [
        'FRONT SHOW WITH LID',
        'REAR SHOW',
        'FOP',
        'DASHBOARD WITH LID',
        'DRIVER DOOR LOCK COVER',
        'FRONT INNER DOME PRISM2350',
        'REAR INNER DOME PRISIM 2350',
        'HATRACK END CAP LH/RH(ONLY AC BUS) 2350',
        'HATRACK END CAP LH/RH (NON AC BUS) 2350',
        'DIESEL TANK COVER',
        'HEADLIGHT',
        'FRONT BUMPER',
        'MAGZINE POUCH',
    ],

    'LCV': [
        'FRONT FACIA',
        'REAR FACIA',
        'FRONT GRILL',
        'SEAT BELT REEL COVER',
        'BATTERY CUT OFF SWITCH COVER',
        'FRONT INNER DOME',
        'REAR INNER DOME (CLOSE)',
        'AIR INTAKE BOX (MGC)',
        'WIRE CASING',
        'PEEP GLASS COVER',
        'AC PIPE COVER',
    ],
}


# PRODUCTION STAGES

STAGES = [
    'Gelcoating',
    'Hand Lamination',
    'Trimming',
    'Finishing',
    'QC',
    'Dispatch',
]


# DEFECTS FOR EACH PRODUCTION STAGE

STAGE_DEFECTS = {
    'Gelcoating': [
        'Improper Coverage',
        'Gelcoat Thickness Issue',
        'Air Bubbles',
        'Pinholes',
        'Wrinkles',
        'Other',
    ],

    'Hand Lamination': [
        'Improper Rolling',
        'Mat Layup Sequence',
        'Resin Rich Area',
        'Dry Fiber',
        'Fiber Exposure',
        'Delamination',
        'Other',
    ],

    'Trimming': [
        'Extra Material',
        'Uneven Trimming',
        'Edge Damage',
        'Size Mismatch',
        'Cracks',
        'Delamination',
        'Dry Patch',
        'Air Bubbles',
        'Wrinkles',
        'Other',
    ],

    'Finishing': [
        'Rough Surface',
        'Scratches',
        'Uneven Surface',
        'Paint Defect',
        'Surface Damage',
        'Fibre Print',
        'Blisters',
        'Other',
    ],

    'QC': [
        'Dimension Issue',
        'Cracks',
        'Surface Defect',
        'Bracket Assembly',
        'Label Issue',
        'Fitting Issue',
        'Quality Issue',
        'Other',
    ],

    'Dispatch': [
        'Packaging Damage',
        'Missing Part',
        'Label Issue',
        'Transportation Damage',
        'Other',
    ],
}


# STAGE PASSWORDS

STAGE_PASSWORDS = {
    'Trimming': 'MGC@TRIM',
    'QC': 'MGC@QC',
}


# AUTHORIZED REJECTION APPROVERS

REJECTION_APPROVERS = [
    'Zeeyad Sir',
    'Sukesh Sir',
    'Vinayak Sir',
]


# QR GENERATOR

def home(request):

    generated_parts = []
    error = None

    today = timezone.localdate()
    selected_project = ''
    selected_part = ''

    if request.method == 'POST':

        try:
            production_date = today

            selected_project = request.POST.get(
                'project_name', ''
            ).strip()

            selected_part = request.POST.get(
                'part_name', ''
            ).strip()

            quantity = int(
                request.POST.get('quantity', 0)
            )

            valid_projects = dict(PROJECT_CHOICES)

            if selected_project not in valid_projects:
                raise ValueError(
                    "Please select a valid project name."
                )

            available_parts = PROJECT_PARTS.get(
                selected_project, []
            )

            if selected_part not in available_parts:
                raise ValueError(
                    "Please select a valid part name for the selected project."
                )

            if quantity < 1 or quantity > 500:
                raise ValueError(
                    "Enter Quantity of QR between 1 and 500."
                )

            with transaction.atomic():

                existing_parts = Part.objects.filter(
                    production_date=production_date
                )

                existing_count = existing_parts.count()

                if existing_count + quantity > 500:
                    raise ValueError(
                        f"Only {500 - existing_count} QR codes "
                        "are available for today."
                    )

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
                        if serial.split('-')[-1].isdigit()
                    ],
                    default=0
                )

                for i in range(1, quantity + 1):

                    serial_number = (
                        f"{prefix}{last_number + i:03d}"
                    )

                    part = Part.objects.create(
                        serial_number=serial_number,
                        production_date=production_date,
                        project_name=selected_project,
                        part_name=selected_part
                    )

                    # QR CODE URL
                    part_path = reverse(
                        'part_detail',
                        kwargs={'token': part.qr_token}
                    )

                    if os.environ.get('LOCAL_NETWORK', 'True').lower() == 'true':
                        part_url = f"http://192.168.2.198:8000{part_path}"
                    else:
                        part_url = (
                            f"https://mg-scanner-production.up.railway.app{part_path}"
                        )

                    qr = qrcode.make(part_url)

                    buffer = BytesIO()
                    qr.save(buffer, format='PNG')

                    qr_base64 = base64.b64encode(
                        buffer.getvalue()
                    ).decode('utf-8')

                    generated_parts.append({
                        'serial_number': serial_number,
                        'production_date': production_date,
                        'project_name': selected_project,
                        'part_name': selected_part,
                        'qr_image': qr_base64,
                    })

        except Exception as e:

            import traceback
            traceback.print_exc()

            error = str(e)

    return render(
        request,
        'qr_generator/home.html',
        {
            'today': today.isoformat(),
            'generated_parts': generated_parts,
            'error': error,
            'project_choices': PROJECT_CHOICES,
            'project_parts': PROJECT_PARTS,
            'selected_project': selected_project,
            'selected_part': selected_part,
        }
    )


# PART DETAIL / PRODUCTION JOURNEY

def part_detail(request, token):

    part = get_object_or_404(
        Part,
        qr_token=token
    )

    for index, stage_name in enumerate(STAGES, start=1):

        stage, created = PartStage.objects.get_or_create(
            part=part,
            stage_name=stage_name,
            defaults={
                'stage_order': index
            }
        )

        if stage.stage_order != index:
            stage.stage_order = index
            stage.save(update_fields=['stage_order'])

    part_stages = list(
        PartStage.objects.filter(
            part=part,
            stage_name__in=STAGES
        ).order_by('stage_order')
    )

    current_stage = None

    if not part.is_rejected:

        current_stage = next(
            (
                stage for stage in part_stages
                if stage.status != 'Passed'
            ),
            None
        )

    error = None

    if request.method == 'POST':

        if part.is_rejected:

            error = (
                'This part has been rejected. '
                'No further production is allowed.'
            )

        elif (
            current_stage
            and current_stage.stage_name == 'Gelcoating'
        ):

            date_value = request.POST.get(
                'gelcoating_production_date',
                ''
            ).strip()

            try:

                selected_date = datetime.strptime(
                    date_value,
                    '%Y-%m-%d'
                ).date()

                part.gelcoating_production_date = selected_date

                part.save(
                    update_fields=[
                        'gelcoating_production_date'
                    ]
                )

                return redirect(
                    'part_detail',
                    token=part.qr_token
                )

            except ValueError:

                error = (
                    'Please select a valid Gelcoating Production Date.'
                )

        else:

            error = (
                'Production Date can only be entered during Gelcoating.'
            )

    rejected_stage = next(
        (
            stage for stage in part_stages
            if stage.status == 'Rejected'
        ),
        None
    )

    rejection_record = None

    if rejected_stage:

        rejection_record = (
            rejected_stage.inspection_records
            .filter(result='REJECT')
            .first()
        )

    return render(
        request,
        'qr_generator/part_detail.html',
        {
            'part': part,
            'part_stages': part_stages,
            'current_stage': current_stage,
            'error': error,
            'rejected_stage': rejected_stage,
            'rejection_record': rejection_record,
        }
    )


# STAGE INSPECTION

def stage_inspection(request, token, stage_id):

    part = get_object_or_404(
        Part,
        qr_token=token
    )

    if part.is_rejected:

        return redirect(
            'part_detail',
            token=part.qr_token
        )

    stage = get_object_or_404(
        PartStage,
        id=stage_id,
        part=part,
        stage_name__in=STAGES
    )

    # IMPORTANT: Define defects before password validation/rendering.
    defects = STAGE_DEFECTS.get(
        stage.stage_name,
        ['Other']
    )

    part_stages = list(
        PartStage.objects.filter(
            part=part,
            stage_name__in=STAGES
        ).order_by('stage_order')
    )

    current_stage = next(
        (
            item for item in part_stages
            if item.status != 'Passed'
        ),
        None
    )

    mould_choices = ['M1', 'M2', 'M3']

    error = None
    password_error = None

    if (
        current_stage is None
        or stage.id != current_stage.id
        or stage.status in ['Passed', 'Rejected']
    ):

        error = (
            'This stage is not currently available for inspection.'
        )

    if (
        error is None
        and stage.stage_name == 'Gelcoating'
        and not part.gelcoating_production_date
    ):

        error = (
            'Please select and save the Gelcoating Production Date '
            'on the Production Journey page first.'
        )

    # PASSWORD PROTECTION

    password_required = (
        stage.stage_name in STAGE_PASSWORDS
    )

    session_key = (
        f"stage_unlocked_{part.qr_token}_{stage.id}"
    )

    stage_unlocked = (
        not password_required
        or request.session.get(session_key, False)
    )

    if error is None and password_required and not stage_unlocked:

        if request.method == 'POST':

            entered_password = request.POST.get(
                'stage_password',
                ''
            )

            if entered_password == STAGE_PASSWORDS[stage.stage_name]:

                request.session[session_key] = True

                return redirect(
                    'stage_inspection',
                    token=part.qr_token,
                    stage_id=stage.id
                )

            password_error = (
                'Incorrect password. Please try again.'
            )

        return render(
            request,
            'qr_generator/stage_inspection.html',
            {
                'part': part,
                'stage': stage,
                'stage_names': STAGES,
                'password_required': True,
                'password_error': password_error,
                'defects': defects,
                'error': error,
                'mould_choices': mould_choices,
                'rejection_approvers': REJECTION_APPROVERS,
            }
        )

    # EXISTING FORM VALUES

    mould_no = part.mould_no
    gelcoat_batch_no = part.gelcoat_batch_no
    resin_batch_no = part.resin_batch_no

    # INSPECTION SUBMISSION

    if request.method == 'POST' and error is None:

        result = request.POST.get(
            'result',
            ''
        ).strip()

        defect_name = request.POST.get(
            'defect_name',
            ''
        ).strip()

        worker_name = request.POST.get(
            'worker_name',
            ''
        ).strip()

        approver_name = ''

        # GELCOATING FIELDS

        if stage.stage_name == 'Gelcoating':

            mould_no = request.POST.get(
                'mould_no',
                ''
            ).strip()

            gelcoat_batch_no = request.POST.get(
                'gelcoat_batch_no',
                ''
            ).strip()

            if mould_no not in mould_choices:

                error = (
                    'Please select Mould No. (M1, M2 or M3).'
                )

            elif not gelcoat_batch_no:

                error = 'Please enter Gelcoat Batch No.'

        # HAND LAMINATION FIELD

        elif stage.stage_name == 'Hand Lamination':

            resin_batch_no = request.POST.get(
                'resin_batch_no',
                ''
            ).strip()

            if not resin_batch_no:

                error = 'Please enter Resin Batch No.'

        # WORKER NAME

        if error is None and not worker_name:

            error = 'Please enter the worker name.'

        # RESULT

        if error is None and result not in [
            'OK', 'NOT OK', 'REJECT'
        ]:

            error = (
                'Please select OK, NOT OK or REJECT.'
            )

        # DEFECT VALIDATION

        if (
            error is None
            and result in ['NOT OK', 'REJECT']
            and defect_name not in defects
        ):

            error = (
                'Please select a valid defect or rejection reason.'
            )

        # REJECTION APPROVAL

        if error is None and result == 'REJECT':

            approver_name = request.POST.get(
                'approver_name',
                ''
            ).strip()

            approver_password = request.POST.get(
                'approver_password',
                ''
            )

            if approver_name not in REJECTION_APPROVERS:

                error = (
                    'Please select an authorized rejection approver.'
                )

            else:

                approver = RejectionApprover.objects.filter(
                    name=approver_name,
                    is_active=True
                ).first()

                if (
                    approver is None
                    or not check_password(
                        approver_password,
                        approver.password_hash
                    )
                ):

                    error = (
                        'Incorrect approver password. '
                        'Rejection is not approved.'
                    )

        # SAVE AFTER VALIDATION

        if error is None:

            with transaction.atomic():

                if stage.stage_name == 'Gelcoating':

                    part.mould_no = mould_no
                    part.gelcoat_batch_no = gelcoat_batch_no

                    part.save(
                        update_fields=[
                            'mould_no',
                            'gelcoat_batch_no'
                        ]
                    )

                elif stage.stage_name == 'Hand Lamination':

                    part.resin_batch_no = resin_batch_no

                    part.save(
                        update_fields=['resin_batch_no']
                    )

                if result == 'OK':

                    InspectionRecord.objects.create(
                        stage=stage,
                        defect_name='No defect',
                        result='OK',
                        worker_name=worker_name,
                    )

                    stage.status = 'Passed'

                    stage.save(
                        update_fields=[
                            'status',
                            'updated_at'
                        ]
                    )

                elif result == 'NOT OK':

                    InspectionRecord.objects.create(
                        stage=stage,
                        defect_name=defect_name,
                        result='NOT OK',
                        worker_name=worker_name,
                    )

                    stage.status = 'Rework Required'

                    stage.save(
                        update_fields=[
                            'status',
                            'updated_at'
                        ]
                    )

                elif result == 'REJECT':

                    InspectionRecord.objects.create(
                        stage=stage,
                        defect_name=defect_name,
                        result='REJECT',
                        worker_name=worker_name,
                        rejected_by=worker_name,
                        approved_by=approver_name,
                    )

                    stage.status = 'Rejected'

                    stage.save(
                        update_fields=[
                            'status',
                            'updated_at'
                        ]
                    )

                    part.is_rejected = True

                    part.save(
                        update_fields=['is_rejected']
                    )

            return redirect(
                'part_detail',
                token=part.qr_token
            )

    return render(
        request,
        'qr_generator/stage_inspection.html',
        {
            'part': part,
            'stage': stage,
            'stage_names': STAGES,
            'defects': defects,
            'error': error,
            'password_required': False,
            'mould_choices': mould_choices,
            'mould_no': mould_no,
            'gelcoat_batch_no': gelcoat_batch_no,
            'resin_batch_no': resin_batch_no,
            'rejection_approvers': REJECTION_APPROVERS,
        }
    )
