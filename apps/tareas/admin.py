from django.contrib import admin
from .models import TaskCategory, Task


@admin.register(TaskCategory)
class TaskCategoryAdmin(admin.ModelAdmin):
    list_display = ("nombre", "color")
    search_fields = ("nombre",)


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("titulo", "categoria", "plant", "fecha", "dia_juliano", "estado")
    list_filter = ("estado", "categoria", "plant", "lot")
    search_fields = ("titulo", "notas")
    readonly_fields = ("dia_juliano",)
    date_hierarchy = "fecha"
    autocomplete_fields = ["plant", "categoria"]
