from django.contrib import admin
from .models import ScheduleCategory, Schedule


@admin.register(ScheduleCategory)
class ScheduleCategoryAdmin(admin.ModelAdmin):
    list_display = ("nombre", "color")
    search_fields = ("nombre",)


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ("titulo", "categoria", "fecha", "dia_juliano", "estado", "lot", "plant")
    list_filter = ("estado", "categoria", "lot", "plant")
    search_fields = ("titulo", "notas")
    readonly_fields = ("dia_juliano",)
    date_hierarchy = "fecha"
