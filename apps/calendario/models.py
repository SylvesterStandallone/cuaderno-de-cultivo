"""
Modelos de la app calendario.

Orden de definición:
  1. ScheduleCategory — sin FK externas
  2. Schedule         — FK a ScheduleCategory (requerida),
                        FK a Lot, LotGroup, Plant (todas opcionales)
"""
from django.db import models
from apps.cultivo.models import Lot, LotGroup, Plant


class ScheduleCategory(models.Model):
    """Categoría de un evento del calendario (ej. Riego semanal, Poda)."""

    nombre = models.CharField(max_length=120, unique=True)
    color = models.CharField(
        max_length=7,
        default="#3788d8",
        help_text="Color en formato hexadecimal, ej: #3788d8",
    )

    class Meta:
        verbose_name = "Categoría de calendario"
        verbose_name_plural = "Categorías de calendario"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Schedule(models.Model):
    """Evento planificado en el calendario."""

    ESTADO_CHOICES = [
        ("planificado", "Planificado"),
        ("completado", "Completado"),
        ("cancelado", "Cancelado"),
    ]

    titulo = models.CharField(max_length=200)
    categoria = models.ForeignKey(
        ScheduleCategory,
        on_delete=models.PROTECT,
        related_name="schedules",
        verbose_name="Categoría",
    )
    # Referencias opcionales a entidades del cultivo
    lot = models.ForeignKey(
        Lot,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="schedules",
        verbose_name="Lote",
    )
    lot_group = models.ForeignKey(
        LotGroup,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="schedules",
        verbose_name="Grupo de lotes",
    )
    plant = models.ForeignKey(
        Plant,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="schedules",
        verbose_name="Planta",
    )
    fecha = models.DateField()
    fecha_fin = models.DateField(null=True, blank=True, help_text="Si está vacío, dura un solo día.")
    recurrencia = models.CharField(
        max_length=20,
        choices=[("ninguna", "Ninguna"), ("diaria", "Diaria"), ("semanal", "Semanal"), ("mensual", "Mensual")],
        default="ninguna"
    )
    recurrencia_fin = models.DateField(null=True, blank=True, help_text="Fecha en la que termina la recurrencia.")
    dia_juliano = models.PositiveIntegerField(editable=False, null=True, blank=True)
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default="planificado",
    )
    notas = models.TextField(blank=True, default="")

    class Meta:
        verbose_name = "Evento de calendario"
        verbose_name_plural = "Eventos de calendario"
        ordering = ["fecha", "titulo"]

    def save(self, *args, **kwargs):
        if self.fecha:
            self.dia_juliano = self.fecha.timetuple().tm_yday
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.titulo} ({self.fecha})"
