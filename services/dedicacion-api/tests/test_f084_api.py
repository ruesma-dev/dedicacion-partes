# tests/test_f084_api.py
"""F-084 · T7 (R18): el método `viaje` de la propuesta de una subfila.

La api lo guarda (`METODOS_PROPUESTA_VINCULADO`) y lo rotula «regla de
viajes» (`TEXTOS_ORIGEN`), con el origen que manda el transfer. Que la tabla
sea la de `app.js` lo vigila `test_f089_r2_los_textos_son_los_de_app_js`.

Sin red ni BBDD.
"""
from __future__ import annotations

import pytest
from application.envio_registro import TEXTOS_ORIGEN
from application.registro_sigrid import es_metodo_de_propuesta_vinculado

from tests.test_f088_envio_registro import (
    OBRA_A,
    _accion,
    _envio,
    _obra,
    _vinculado,
)


def test_f084_r18_la_propuesta_de_viaje_se_guarda():
    assert es_metodo_de_propuesta_vinculado("viaje") is True


def test_f084_r18_su_rotulo():
    assert TEXTOS_ORIGEN["viaje"] == "regla de viajes"


@pytest.mark.parametrize("origen", [
    "partida de viajes", "la del trabajador", "vehículos"])
def test_f084_r18_en_el_excel_con_su_origen(origen):
    """La hoja «Se envía a registrar», como el modal."""
    pf = {"obras": [_obra(OBRA_A, acciones=[_accion(1)], vinculados=[
        _vinculado(1, 802, partida_metodo="viaje", partida_origen=origen)])]}
    assert _envio(pf)[1].origen == f"regla de viajes: {origen}"
