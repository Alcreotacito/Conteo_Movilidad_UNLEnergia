from django.shortcuts import render
from django.http import JsonResponse
from django.db import connection
from .models import Deteccion


def dashboard(request):

    return render(
        request,
        "dashboard.html"
    )


# ============================
# CONTADORES ACTUALES
# ============================

def datos_actuales(request):

    ultimo = (

        Deteccion
        .objects
        .order_by(
            "-fecha_hora"
        )
        .first()

    )

    if ultimo:

        data = {

            "personas_entrada":
            ultimo.personas_entrada,

            "personas_salida":
            ultimo.personas_salida,

            "autos_entrada":
            ultimo.autos_entrada,

            "autos_salida":
            ultimo.autos_salida

        }

    else:

        data = {

            "personas_entrada": 0,
            "personas_salida": 0,

            "autos_entrada": 0,
            "autos_salida": 0

        }

    return JsonResponse(data)


# ============================
# RESUMEN DIARIO
# ============================

def resumen_diario(request):

    with connection.cursor() as cursor:

        cursor.execute(
            """
            SELECT
                fecha,
                personas_entrada,
                personas_salida,
                autos_entrada,
                autos_salida
            FROM resumen_diario
            ORDER BY fecha DESC
            """
        )

        registros = cursor.fetchall()

    datos = []

    for fila in registros:

        datos.append({

            "fecha": fila[0].strftime("%Y-%m-%d"),

            "personas_entrada": fila[1],

            "personas_salida": fila[2],

            "autos_entrada": fila[3],

            "autos_salida": fila[4]

        })

    return JsonResponse(datos, safe=False)