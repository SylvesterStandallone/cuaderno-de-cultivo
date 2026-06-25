"""
Tests de la app tareas.
"""
import pytest
from datetime import date
from apps.cultivo.models import Lot, LotGroup, Plant, Genetic
from apps.calendario.models import ScheduleCategory, Schedule
from apps.tareas.models import TaskCategory, Task


@pytest.fixture
def lot(db):
    return Lot.objects.create(nombre="Lote Tareas")


@pytest.fixture
def lot_group(db):
    return LotGroup.objects.create(nombre="Grupo Tareas")


@pytest.fixture
def plant(db, lot):
    return Plant.objects.create(nombre="Planta Tareas", lot=lot)


@pytest.fixture
def categoria_tarea(db):
    return TaskCategory.objects.create(nombre="Riego", color="#0077cc")


@pytest.fixture
def categoria_schedule(db):
    return ScheduleCategory.objects.create(nombre="Semanal", color="#3788d8")


@pytest.fixture
def schedule(db, categoria_schedule):
    return Schedule.objects.create(
        titulo="Riego semana 1",
        categoria=categoria_schedule,
        fecha=date(2025, 6, 1),
        estado="planificado",
    )


@pytest.mark.django_db
class TestTaskCategory:
    def test_crear_categoria(self):
        cat = TaskCategory.objects.create(nombre="Poda", color="#ff6600")
        assert cat.pk is not None
        assert str(cat) == "Poda"

    def test_nombre_unico(self):
        from django.db import IntegrityError
        TaskCategory.objects.create(nombre="Única")
        with pytest.raises(IntegrityError):
            TaskCategory.objects.create(nombre="Única")


@pytest.mark.django_db
class TestTask:
    def test_crear_task_minimo(self, categoria_tarea, plant):
        """Una Task requiere mínimo categoria y plant."""
        t = Task.objects.create(
            titulo="Riego matutino",
            categoria=categoria_tarea,
            plant=plant,
            fecha=date(2025, 6, 5),
        )
        assert t.pk is not None
        assert t.estado == "ejecutado"  # default

    def test_crear_task_completo(self, categoria_tarea, plant, lot, lot_group, schedule):
        """Task con todas las referencias opcionales."""
        t = Task.objects.create(
            titulo="Tarea completa",
            categoria=categoria_tarea,
            plant=plant,
            lot=lot,
            lot_group=lot_group,
            schedule=schedule,
            fecha=date(2025, 6, 5),
        )
        assert t.lot == lot
        assert t.lot_group == lot_group
        assert t.schedule == schedule

    def test_dia_juliano_calculado(self, categoria_tarea, plant):
        t = Task.objects.create(
            titulo="DJ Test",
            categoria=categoria_tarea,
            plant=plant,
            fecha=date(2025, 1, 1),  # dia 1
        )
        assert t.dia_juliano == 1

    def test_dia_juliano_calculado_fecha_avanzada(self, categoria_tarea, plant):
        t = Task.objects.create(
            titulo="DJ Test 2",
            categoria=categoria_tarea,
            plant=plant,
            fecha=date(2025, 12, 31),  # dia 365
        )
        assert t.dia_juliano == 365

    def test_estado_default_es_ejecutado(self, categoria_tarea, plant):
        t = Task.objects.create(
            titulo="Sin estado explícito",
            categoria=categoria_tarea,
            plant=plant,
            fecha=date(2025, 6, 1),
        )
        assert t.estado == "ejecutado"

    def test_task_programado_a_ejecutado_actualiza_schedule(
        self, categoria_tarea, plant, schedule
    ):
        """
        Al marcar una Task como 'ejecutado', su Schedule vinculado
        debe pasar de 'planificado' a 'completado'.
        """
        assert schedule.estado == "planificado"

        t = Task.objects.create(
            titulo="Riego ejecutado",
            categoria=categoria_tarea,
            plant=plant,
            schedule=schedule,
            fecha=date(2025, 6, 5),
            estado="ejecutado",
        )

        schedule.refresh_from_db()
        assert schedule.estado == "completado"

    def test_str_task(self, categoria_tarea, plant):
        t = Task.objects.create(
            titulo="Mi tarea",
            categoria=categoria_tarea,
            plant=plant,
            fecha=date(2025, 6, 5),
        )
        assert "Mi tarea" in str(t)
