from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import TaskCategory, Task
from .serializers import TaskCategorySerializer, TaskSerializer


class TaskCategoryViewSet(viewsets.ModelViewSet):
    queryset = TaskCategory.objects.all()
    serializer_class = TaskCategorySerializer
    permission_classes = [IsAuthenticated]


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.select_related(
        "categoria", "plant", "lot", "lot_group", "schedule"
    ).all()
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["estado", "categoria", "plant", "lot", "lot_group", "schedule"]
