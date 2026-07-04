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

    def validate(self, data):
        # DRF no llama a model.clean() por defecto en serializadores genéricos
        estado = data.get("estado")
        if not estado and self.instance:
            estado = self.instance.estado

        cosecha_gramos = data.get("cosecha_gramos")
        if "cosecha_gramos" not in data and self.instance:
            cosecha_gramos = self.instance.cosecha_gramos

        if estado == "cosechada" and cosecha_gramos is None:
            raise serializers.ValidationError({
                "cosecha_gramos": "Debes indicar los gramos cosechados al finalizar la planta."
            })
        return data
