# tests/test_f089_excel_origen_y_parte.py
"""F-089 · El Excel del registro (F-088): «Origen de la partida» con el texto
del modal (criterio 2) y la «Parte» de cada trabajador, solo la suya
(criterio 3).

Los dobles son los de F-088, que siguen la forma que PUBLICA el transfer (lo
vigila `test_f088_r20_los_dobles_tienen_la_forma_que_publica_el_transfer`).
La casada por nombre o categoría viaja con `partida_metodo` y `partida_origen`
nula, que es lo que el Excel no enseñaba. Nombres y obras inventados. Sin red
ni BBDD.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from application.envio_registro import TEXTOS_ORIGEN, filas_envio
from tests.test_f088_envio_registro import (
    OBRA_A,
    OBRA_B,
    _accion,
    _envio,
    _inc,
    _obra,
    _parte,
    _vinculado,
)

APP_JS = (Path(__file__).resolve().parents[2] / "dedicacion-front" / "static"
          / "js" / "app.js")


# ================= «Origen de la partida» (criterio 2) =================== #
def _rotulo_origen_js() -> str:
    """El cuerpo de `rotuloOrigen` de `app.js`, sin comentarios."""
    js = APP_JS.read_text(encoding="utf-8")
    m = re.search(r"\nfunction rotuloOrigen\(metodo, origen\) \{\n(.*?)\n\}\n",
                  js, re.S)
    assert m, "rotuloOrigen ya no está en app.js"
    return re.sub(r"^\s*//.*$", "", m.group(1), flags=re.M)


def test_f089_r2_los_textos_son_los_de_app_js():
    """La tabla de la api y la del modal, clave a clave: si una cambia y la
    otra no, este test lo dice. También que el modal sigue juntando el
    método y el origen igual."""
    cuerpo = _rotulo_origen_js()
    tabla = re.search(r"const textos = \{(.*?)\};", cuerpo, re.S).group(1)
    entradas = [x.strip() for x in tabla.splitlines() if x.strip()]
    pares = [re.fullmatch(r'(\w+): "([^"]+)",', x) for x in entradas]
    assert all(pares), f"entrada que no se sabe leer: {entradas}"
    assert {p.group(1): p.group(2) for p in pares} == TEXTOS_ORIGEN
    assert 'if (!metodo) return "";' in cuerpo
    assert "const texto = textos[metodo] || metodo;" in cuerpo
    assert "return origen ? `${texto}: ${origen}` : texto;" in cuerpo


@pytest.mark.parametrize(("metodo", "origen", "esperado"), [
    ("auto_categoria", None, "casada por categoría"),
    ("ci_tipo", None, "CI del tipo"),
    ("manual", None, "elegida"),
    ("parte_anterior", "parte P · 09/2026 · obra 0101",
     "parte anterior: parte P · 09/2026 · obra 0101"),
    ("titular", "CI.1.20", "la del trabajador: CI.1.20"),
    ("metodo_nuevo", None, "metodo_nuevo"),
    ("metodo_nuevo", "X", "metodo_nuevo: X"),
    (None, None, ""),
    (None, "parte P", ""),
    ("", "parte P", ""),
])
def test_f089_r2_origen_de_accion_y_vinculado_como_el_modal(
        metodo, origen, esperado):
    datos = {"partida_metodo": metodo, "partida_origen": origen}
    pf = {"obras": [_obra(OBRA_A, acciones=[_accion(1, **datos)],
                          vinculados=[_vinculado(1, 802, **datos)])]}
    assert [f.origen for f in _envio(pf)] == [esperado, esperado]
