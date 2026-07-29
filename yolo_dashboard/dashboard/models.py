from django.db import models


class Deteccion(models.Model):

    fecha_hora = models.DateTimeField(
        auto_now_add=True
    )

    personas_entrada = models.IntegerField(
        default=0
    )

    personas_salida = models.IntegerField(
        default=0
    )

    autos_entrada = models.IntegerField(
        default=0
    )

    autos_salida = models.IntegerField(
        default=0
    )

    class Meta:

        db_table = "detecciones"

        managed = False


    def __str__(self):

        return str(
            self.fecha_hora
        )