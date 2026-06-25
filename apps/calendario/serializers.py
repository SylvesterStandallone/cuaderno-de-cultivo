from rest_framework import serializers
from .models import ScheduleCategory, Schedule


class ScheduleCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ScheduleCategory
        fields = "__all__"


class ScheduleSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(source="categoria.nombre", read_only=True)
    lot_nombre = serializers.CharField(source="lot.nombre", read_only=True, allow_null=True)
    lot_group_nombre = serializers.CharField(source="lot_group.nombre", read_only=True, allow_null=True)
    plant_nombre = serializers.CharField(source="plant.nombre", read_only=True, allow_null=True)

    class Meta:
        model = Schedule
        fields = "__all__"
        read_only_fields = ("dia_juliano",)
