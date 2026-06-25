"""
Tests de la app cultivo.
Cubren las relaciones FK y la lógica de dia_juliano.
"""
import pytest
from django.utils import timezone
from apps.cultivo.models import Genetic, LotGroup, Lot, Plant


@pytest.mark.django_db
class TestGenetic:
    def test_crear_genetic(self):
        g = Genetic.objects.create(nombre="OG Kush", descripcion="Variedad clásica")
        assert g.pk is not None
        assert str(g) == "OG Kush"

    def test_nombre_unico(self):
        from django.db import IntegrityError
        Genetic.objects.create(nombre="Única")
        with pytest.raises(IntegrityError):
            Genetic.objects.create(nombre="Única")


@pytest.mark.django_db
class TestLotGroup:
    def test_crear_lot_group(self):
        lg = LotGroup.objects.create(nombre="Invernadero A")
        assert lg.pk is not None
        assert str(lg) == "Invernadero A"


@pytest.mark.django_db
class TestLot:
    def test_crear_lot_sin_grupo(self):
        lot = Lot.objects.create(nombre="Lote 1")
        assert lot.pk is not None
        assert lot.lot_group is None

    def test_crear_lot_con_grupo(self):
        lg = LotGroup.objects.create(nombre="Sector Norte")
        lot = Lot.objects.create(nombre="Lote 2", lot_group=lg)
        assert lot.lot_group == lg

    def test_dia_juliano_calculado(self):
        from datetime import date
        fecha = date(2025, 3, 15)  # dia 74
        lot = Lot.objects.create(nombre="Lote DJ", fecha_inicio=fecha)
        assert lot.dia_juliano == 74

    def test_dia_juliano_none_sin_fecha(self):
        lot = Lot.objects.create(nombre="Lote Sin Fecha")
        assert lot.dia_juliano is None


@pytest.mark.django_db
class TestPlant:
    def setup_method(self):
        self.lot = Lot.objects.create(nombre="Lote Base")
        self.genetic = Genetic.objects.create(nombre="White Widow")

    def test_crear_plant_minimo(self):
        """Una Plant requiere al menos un Lot."""
        p = Plant.objects.create(nombre="Planta 1", lot=self.lot)
        assert p.pk is not None
        assert p.estado == "activa"  # default

    def test_crear_plant_completo(self):
        p = Plant.objects.create(
            nombre="Planta 2",
            lot=self.lot,
            genetic=self.genetic,
            estado="planeada",
        )
        assert p.genetic == self.genetic
        assert p.estado == "planeada"

    def test_estado_choices_invalido(self):
        from django.core.exceptions import ValidationError
        p = Plant(nombre="Planta Inv", lot=self.lot, estado="invalido")
        with pytest.raises(ValidationError):
            p.full_clean()

    def test_plant_sin_lot_falla(self):
        from django.db import IntegrityError
        with pytest.raises((IntegrityError, Exception)):
            Plant.objects.create(nombre="Sin Lot")

    def test_dia_juliano_plant(self):
        from datetime import date
        p = Plant.objects.create(
            nombre="Planta DJ",
            lot=self.lot,
            fecha_inicio=date(2025, 1, 1),
        )
        assert p.dia_juliano == 1

    def test_str_plant(self):
        p = Plant.objects.create(nombre="Planta STR", lot=self.lot)
        assert "Planta STR" in str(p)
        assert str(self.lot) in str(p)
