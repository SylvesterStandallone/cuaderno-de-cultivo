from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import ScheduleCategory, Schedule
from .serializers import ScheduleCategorySerializer, ScheduleSerializer


class ScheduleCategoryViewSet(viewsets.ModelViewSet):
    queryset = ScheduleCategory.objects.all()
    serializer_class = ScheduleCategorySerializer
    permission_classes = [IsAuthenticated]


class ScheduleViewSet(viewsets.ModelViewSet):
    queryset = Schedule.objects.select_related(
        "categoria", "lot", "lot_group", "plant"
    ).all()
    serializer_class = ScheduleSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["estado", "categoria", "lot", "lot_group", "plant"]
