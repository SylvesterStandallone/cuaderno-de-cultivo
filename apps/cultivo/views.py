from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Q
from .models import Genetic, LotGroup, Lot, Plant
from .serializers import GeneticSerializer, LotGroupSerializer, LotSerializer, PlantSerializer


class GeneticViewSet(viewsets.ModelViewSet):
    queryset = Genetic.objects.all()
    serializer_class = GeneticSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=["get"])
    def stash(self, request):
        """
        Retorna la sumatoria de gramos cosechados por genética.
        """
        # Agrupamos los gramos donde el estado de la planta es 'cosechada'
        stash_data = Genetic.objects.annotate(
            total_gramos=Sum(
                "plantas__cosecha_gramos",
                filter=Q(plantas__estado="cosechada")
            )
        ).filter(total_gramos__gt=0).values("id", "nombre", "total_gramos")

        return Response(list(stash_data))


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
