from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Genetic, LotGroup, Lot, Plant
from .serializers import GeneticSerializer, LotGroupSerializer, LotSerializer, PlantSerializer


class GeneticViewSet(viewsets.ModelViewSet):
    queryset = Genetic.objects.all()
    serializer_class = GeneticSerializer
    permission_classes = [IsAuthenticated]


class LotGroupViewSet(viewsets.ModelViewSet):
    queryset = LotGroup.objects.all()
    serializer_class = LotGroupSerializer
    permission_classes = [IsAuthenticated]


class LotViewSet(viewsets.ModelViewSet):
    queryset = Lot.objects.select_related("lot_group").all()
    serializer_class = LotSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["lot_group"]


class PlantViewSet(viewsets.ModelViewSet):
    queryset = Plant.objects.select_related("lot", "genetic").all()
    serializer_class = PlantSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["estado", "lot", "genetic"]
