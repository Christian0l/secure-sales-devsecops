"""Clases base abstractas: no crean tabla, solo se heredan."""
from django.db import models


class TimeStampedModel(models.Model):
    is_active = models.BooleanField("activo", default=True)
    created_at = models.DateTimeField("creado", auto_now_add=True)
    updated_at = models.DateTimeField("actualizado", auto_now=True)

    class Meta:
        abstract = True


class NamedModel(TimeStampedModel):
    """Herencia en dos niveles: agrega el nombre y __str__."""

    name = models.CharField("nombre", max_length=200, unique=True)

    class Meta:
        abstract = True
        ordering = ["name"]

    def __str__(self):
        return self.name
