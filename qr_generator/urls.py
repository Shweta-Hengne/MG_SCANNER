
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path(
        'part/<uuid:token>/',
        views.part_detail,
        name='part_detail'
    ),

    path(
        'part/<uuid:token>/stage/<int:stage_id>/',
        views.stage_inspection,
        name='stage_inspection'
    ),
]
