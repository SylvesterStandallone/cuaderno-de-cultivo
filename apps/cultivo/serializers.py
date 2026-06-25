from rest_framework import serializers
from .models import Genetic, LotGroup, Lot, Plant


class GeneticSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genetic
        fields = "__all__"


class LotGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = LotGroup
        fields = "__all__"


class LotSerializer(serializers.ModelSerializer):
    lot_group_nombre = serializers.CharField(source="lot_group.nombre", read_only=True)

    class Meta:
        model = Lot
        fields = "__all__"
        read_only_fields = ("dia_juliano",)


class PlantSerializer(serializers.ModelSerializer):
    lot_nombre = serializers.CharField(source="lot.nombre", read_only=True)
    genetic_nombre = serializers.CharField(source="genetic.nombre", read_only=True, allow_null=True)

    class Meta:
        model = Plant
        fields = "__all__"
        read_only_fields = ("dia_juliano",)
