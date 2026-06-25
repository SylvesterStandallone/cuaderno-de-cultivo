"""
Tests de la app calendario.
"""
import pytest
from datetime import date
from apps.cultivo.models import Lot, LotGroup, Plant
from apps.calendario.models import ScheduleCategory, Schedule


@pytest.fixture
def categoria(db):
    return ScheduleCategory.objects.create(nombre="Riego", color="#0000ff")


@pytest.fixture
def lot(db):
    return Lot.objects.create(nombre="Lote Test")


@pytest.fixture
def lot_group(db):
    return LotGroup.objects.create(nombre="Grupo Test")


@pytest.fixture
def plant(db, lot):
    return Plant.objects.create(nombre="Planta Test", lot=lot)


@pytest.mark.django_db
class TestScheduleCategory:
    def test_crear_categoria(self):
        cat = ScheduleCategory.objects.create(nombre="Poda", color="#ff0000")
        assert cat.pk is not None
        assert str(cat) == "Poda"

    def test_nombre_unico(self):
        from django.db import IntegrityError
        ScheduleCategory.objects.create(nombre="Única")
        with pytest.raises(IntegrityError):
            ScheduleCategory.objects.create(nombre="Única")


@pytest.mark.django_db
class TestSchedule:
    def test_schedule_general_sin_referencias(self, categoria):
        """Un Schedule puede existir sin lot, lot_group ni plant."""
        s = Schedule.objects.create(
            titulo="Evento general",
            categoria=categoria,
            fecha=date(2025, 6, 1),
        )
        assert s.pk is not None
        assert s.lot is None
        assert s.lot_group is None
        assert s.plant is None
        assert s.estado == "planificado"

    def test_schedule_con_todas_las_referencias(self, categoria, lot, lot_group, plant):
        """Un Schedule puede tener lot, lot_group y plant simultáneamente."""
        s = Schedule.objects.create(
            titulo="Evento completo",
            categoria=categoria,
            fecha=date(2025, 7, 15),
            lot=lot,
            lot_group=lot_group,
            plant=plant,
        )
        assert s.lot == lot
        assert s.lot_group == lot_group
        assert s.plant == plant

    def test_dia_juliano_calculado(self, categoria):
        """dia_juliano debe calcularse automáticamente en save()."""
        s = Schedule.objects.create(
            titulo="Test DJ",
            categoria=categoria,
            fecha=date(2025, 1, 15),  # dia 15
        )
        assert s.dia_juliano == 15

    def test_dia_juliano_bisiesto(self, categoria):
        """Verificar dia_juliano en año bisiesto."""
        s = Schedule.objects.create(
            titulo="Test Bisiesto",
            categoria=categoria,
            fecha=date(2024, 12, 31),  # 2024 es bisiesto, dia 366
        )
        assert s.dia_juliano == 366

    def test_str_schedule(self, categoria):
        s = Schedule.objects.create(
            titulo="Mi evento",
            categoria=categoria,
            fecha=date(2025, 3, 10),
        )
        assert "Mi evento" in str(s)
        assert "2025-03-10" in str(s)
