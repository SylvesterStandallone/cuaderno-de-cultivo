"""
Modelos de la app cultivo.

Orden de definición respetando las dependencias de FK:
  1. Genetic      — sin FK externas
  2. LotGroup     — sin FK externas
  3. Lot          — FK a LotGroup (opcional)
  4. Plant        — FK a Lot (requerida) y Genetic (opcional)
  5. Clonadora    — sin FK externas
  6. Clone        — FK a Plant, Genetic y Clonadora
"""
from datetime import date
from django.db import models
from django.core.exceptions import ValidationError


class Genetic(models.Model):
    """Genética / variedad de la planta."""

    nombre = models.CharField(max_length=120, unique=True)
    descripcion = models.TextField(blank=True, default="")

    class Meta:
        verbose_name = "Genética"
        verbose_name_plural = "Genéticas"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class LotGroup(models.Model):
    """Agrupación de lotes (ej. invernadero A, sector exterior)."""

    nombre = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True, default="")

    class Meta:
        verbose_name = "Grupo de lotes"
        verbose_name_plural = "Grupos de lotes"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Lot(models.Model):
    """Lote o bancal de cultivo."""

    nombre = models.CharField(max_length=120)
    lot_group = models.ForeignKey(
        LotGroup,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="lotes",
        verbose_name="Grupo",
    )
    fecha_inicio = models.DateField(null=True, blank=True)
    dia_juliano = models.PositiveIntegerField(editable=False, null=True, blank=True)
    descripcion = models.TextField(blank=True, default="")

    class Meta:
        verbose_name = "Lote"
        verbose_name_plural = "Lotes"
        ordering = ["nombre"]

    def save(self, *args, **kwargs):
        if self.fecha_inicio:
            self.dia_juliano = self.fecha_inicio.timetuple().tm_yday
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre


class Plant(models.Model):
    """Planta individual dentro de un lote."""

    ESTADO_CHOICES = [
        ("planeada", "Planeada"),
        ("activa", "Activa"),
        ("cosechada", "Cosechada"),
        ("descartada", "Descartada"),
    ]

    nombre = models.CharField(max_length=120)
    lot = models.ForeignKey(
        Lot,
        on_delete=models.PROTECT,
        related_name="plantas",
        verbose_name="Lote",
    )
    genetic = models.ForeignKey(
        Genetic,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="plantas",
        verbose_name="Genética",
    )
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default="activa",
    )
    fecha_inicio = models.DateField(null=True, blank=True, help_text="Fecha de germinación o plantación real.")
    fecha_registro = models.DateField(null=True, blank=True, help_text="Fecha en que se anotó en la app. Por defecto igual a fecha_inicio.")
    dia_juliano = models.PositiveIntegerField(editable=False, null=True, blank=True)
    notas = models.TextField(blank=True, default="")
    cosecha_gramos = models.DecimalField(
        max_digits=7, 
        decimal_places=2, 
        null=True, 
        blank=True, 
        help_text="Gramos en seco manicurados y enfrascados."
    )

    class Meta:
        verbose_name = "Planta"
        verbose_name_plural = "Plantas"
        ordering = ["lot", "nombre"]

    def clean(self):
        super().clean()
        if self.estado == "cosechada" and self.cosecha_gramos is None:
            raise ValidationError({
                "cosecha_gramos": "Debes indicar los gramos cosechados al finalizar la planta."
            })

    def save(self, *args, **kwargs):
        self.clean()
        if self.fecha_inicio:
            self.dia_juliano = self.fecha_inicio.timetuple().tm_yday
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nombre} ({self.lot})"


class Clonadora(models.Model):
    """Dispositivo utilizado para enraizar esquejes (clones)."""
    
    TIPO_CHOICES = [
        ("aireador", "Con aireador"),
        ("perlita", "Con perlita"),
        ("bomba_agua", "Con bomba de agua"),
    ]
    
    nombre = models.CharField(max_length=120)
    capacidad = models.PositiveIntegerField(help_text="Cantidad máxima de clones que soporta.")
    tipo = models.CharField(max_length=50, choices=TIPO_CHOICES)
    descripcion = models.TextField(blank=True, default="")
    
    class Meta:
        verbose_name = "Clonadora"
        verbose_name_plural = "Clonadoras"
        ordering = ["nombre"]

    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_display()})"


class Clone(models.Model):
    """Esqueje en proceso de enraizamiento."""
    
    ESTADO_CHOICES = [
        ("en_proceso", "En proceso"),
        ("enraizado", "Enraizado"),
        ("podrido", "Podrido"),
    ]
    
    madre = models.ForeignKey(
        Plant,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="esquejes",
        verbose_name="Planta Madre",
    )
    genetica = models.ForeignKey(
        Genetic,
        on_delete=models.PROTECT,
        related_name="clones",
        verbose_name="Genética",
    )
    clonadora = models.ForeignKey(
        Clonadora,
        on_delete=models.PROTECT,
        related_name="clones",
        verbose_name="Clonadora",
    )
    fecha_corte = models.DateField(default=date.today)
    fecha_enraizamiento = models.DateField(null=True, blank=True, help_text="Fecha en que sacó raíces o se pudrió.")
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default="en_proceso")
    planta_resultante = models.OneToOneField(
        Plant,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="clon_origen",
        verbose_name="Planta Resultante",
        help_text="Planta generada tras el transplante exitoso de este clon."
    )
    
    class Meta:
        verbose_name = "Clon"
        verbose_name_plural = "Clones"
        ordering = ["-fecha_corte"]
        
    @property
    def tiempo_en_clonadora(self):
        """Devuelve los días que lleva o estuvo en la clonadora."""
        if self.fecha_enraizamiento:
            delta = self.fecha_enraizamiento - self.fecha_corte
        else:
            delta = date.today() - self.fecha_corte
        return delta.days

    def __str__(self):
        return f"Clon de {self.genetica} ({self.fecha_corte})"
