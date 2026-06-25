"""
Modelos de la app tareas.

Orden de definición:
  1. TaskCategory — sin FK externas
  2. Task         — FK a TaskCategory y Plant (requeridas),
                    FK a Lot, LotGroup, Schedule (opcionales)
"""
from django.db import models
from apps.cultivo.models import Lot, LotGroup, Plant
from apps.calendario.models import Schedule


class TaskCategory(models.Model):
    """Categoría de tarea (ej. Riego, Poda, Cosecha)."""

    nombre = models.CharField(max_length=120, unique=True)
    color = models.CharField(
        max_length=7,
        default="#27ae60",
        help_text="Color en formato hexadecimal, ej: #27ae60",
    )

    class Meta:
        verbose_name = "Categoría de tarea"
        verbose_name_plural = "Categorías de tareas"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Task(models.Model):
    """
    Registro de una tarea realizada o programada.
    El flujo principal es registrar lo que ya se hizo → default estado='ejecutado'.
    """

    ESTADO_CHOICES = [
        ("ejecutado", "Ejecutado"),
        ("programado", "Programado"),
        ("cancelado", "Cancelado"),
        ("pospuesto", "Pospuesto"),
    ]

    titulo = models.CharField(max_length=200)
    categoria = models.ForeignKey(
        TaskCategory,
        on_delete=models.PROTECT,
        related_name="tareas",
        verbose_name="Categoría",
    )
    plant = models.ForeignKey(
        Plant,
        on_delete=models.PROTECT,
        related_name="tareas",
        verbose_name="Planta",
    )
    # Referencias opcionales
    lot = models.ForeignKey(
        Lot,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tareas",
        verbose_name="Lote",
    )
    lot_group = models.ForeignKey(
        LotGroup,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tareas",
        verbose_name="Grupo de lotes",
    )
    schedule = models.ForeignKey(
        Schedule,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tareas",
        verbose_name="Evento de calendario",
    )
    fecha = models.DateField()
    dia_juliano = models.PositiveIntegerField(editable=False, null=True, blank=True)
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default="ejecutado",
    )
    notas = models.TextField(blank=True, default="")

    class Meta:
        verbose_name = "Tarea"
        verbose_name_plural = "Tareas"
        ordering = ["-fecha", "titulo"]

    def save(self, *args, **kwargs):
        # Calcular dia_juliano automáticamente
        if self.fecha:
            self.dia_juliano = self.fecha.timetuple().tm_yday

        # Si la tarea pasa a 'ejecutado' y tiene un schedule 'planificado',
        # marcar el schedule como 'completado'
        if self.estado == "ejecutado" and self.schedule_id:
            schedule = Schedule.objects.filter(
                pk=self.schedule_id, estado="planificado"
            ).first()
            if schedule:
                schedule.estado = "completado"
                schedule.save(update_fields=["estado"])

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.titulo} — {self.plant} ({self.fecha})"
