from rest_framework.routers import DefaultRouter
from .views import GeneticViewSet, LotGroupViewSet, LotViewSet, PlantViewSet

router = DefaultRouter()
router.register(r"genetics", GeneticViewSet, basename="genetic")
router.register(r"lotgroups", LotGroupViewSet, basename="lotgroup")
router.register(r"lots", LotViewSet, basename="lot")
router.register(r"plants", PlantViewSet, basename="plant")

urlpatterns = router.urls
