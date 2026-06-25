from django.contrib import admin
from .models import Genetic, LotGroup, Lot, Plant, Clonadora, Clone


@admin.register(Genetic)
class GeneticAdmin(admin.ModelAdmin):
    list_display = ("nombre", "descripcion")
    search_fields = ("nombre",)


@admin.register(LotGroup)
class LotGroupAdmin(admin.ModelAdmin):
    list_display = ("nombre", "descripcion")
    search_fields = ("nombre",)


@admin.register(Lot)
class LotAdmin(admin.ModelAdmin):
    list_display = ("nombre", "lot_group", "fecha_inicio", "dia_juliano")
    list_filter = ("lot_group",)
    search_fields = ("nombre",)
    readonly_fields = ("dia_juliano",)


@admin.register(Plant)
class PlantAdmin(admin.ModelAdmin):
    list_display = ("nombre", "lot", "genetic", "estado", "fecha_inicio", "dia_juliano")
    list_filter = ("estado", "lot", "genetic")
    search_fields = ("nombre",)
    readonly_fields = ("dia_juliano",)


@admin.register(Clonadora)
class ClonadoraAdmin(admin.ModelAdmin):
    list_display = ("nombre", "capacidad", "tipo")
    list_filter = ("tipo",)
    search_fields = ("nombre",)


@admin.register(Clone)
class CloneAdmin(admin.ModelAdmin):
    list_display = ("__str__", "genetica", "clonadora", "estado", "fecha_corte")
    list_filter = ("estado", "genetica", "clonadora")
    search_fields = ("genetica__nombre", "clonadora__nombre")
    readonly_fields = ("tiempo_en_clonadora",)
