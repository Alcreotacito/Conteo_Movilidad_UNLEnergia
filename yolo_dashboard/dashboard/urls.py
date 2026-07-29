from django.urls import path
from . import views


urlpatterns = [

    # Dashboard principal
    path(
        '',
        views.dashboard,
        name='dashboard'
    ),

    # Contadores actuales
    path(
        'datos_actuales/',
        views.datos_actuales,
        name='datos_actuales'
    ),

    # Resumen diario
    path(
        'resumen_diario/',
        views.resumen_diario,
        name='resumen_diario'
    ),

]