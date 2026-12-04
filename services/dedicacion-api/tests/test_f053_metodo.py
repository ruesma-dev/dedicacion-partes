# tests/test_f053_metodo.py
"""F-053 · R14 (api): `delegacion` es un método de PROPUESTA del transfer
(la partida de delegación de la obra de un delegado): se guarda como las
demás propuestas. El rótulo del front, en su propio test
(`dedicacion-front/tests/test_f053_rotulo.py`)."""
from __future__ import annotations

from application.registro_sigrid import es_metodo_de_propuesta


def test_f053_r14_delegacion_es_metodo_de_propuesta():
    assert es_metodo_de_propuesta("delegacion")


def test_f053_r14_los_de_antes_siguen_y_lo_demas_no():
    for metodo in ("parte_anterior", "ultimo_parte", "auto_nombre"):
        assert es_metodo_de_propuesta(metodo)
    for otro in ("manual", "var", "postventa", "titular", "delegado", None,
                 ""):
        assert not es_metodo_de_propuesta(otro)

