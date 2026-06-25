from rest_framework.routers import DefaultRouter
from .views import TaskCategoryViewSet, TaskViewSet

router = DefaultRouter()
router.register(r"taskcategories", TaskCategoryViewSet, basename="taskcategory")
router.register(r"tasks", TaskViewSet, basename="task")

urlpatterns = router.urls
