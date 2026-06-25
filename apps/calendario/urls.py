from rest_framework.routers import DefaultRouter
from .views import ScheduleCategoryViewSet, ScheduleViewSet

router = DefaultRouter()
router.register(r"schedulecategories", ScheduleCategoryViewSet, basename="schedulecategory")
router.register(r"schedules", ScheduleViewSet, basename="schedule")

urlpatterns = router.urls
