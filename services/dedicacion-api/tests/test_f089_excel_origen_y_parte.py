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

from application.envio_registro import TEXTOS_ORIGEN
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


# ======================= la Parte (criterio 3) =========================== #
#: Lo que publica el transfer: el mensual de la obra de destino, el de la obra
#: de postventa y el de delegación del año (en otra obra, `mes` 12).
PT = _parte("PT26/0001")
PV = _parte("PT26/0002", obra_cod="9101")
DELEG = _parte("PT26/0003", obra_cod="9200", mes=12, delegacion=True)
PRUEBAS = {"ide": 404, "codigo": "0404", "nombre": "Obra de pruebas",
           "empresa": 1}


def _partes_de(acciones: list[dict], partes: list[dict], **kw) -> list[str]:
    """La Parte de cada acción en «Se envía a registrar», tras comprobar que
    la de «Incidencias» es la misma: se repiten con un aviso (o un motivo, si
    se omiten) para que salgan en esa hoja."""
    envio = _envio({"obras": [_obra(OBRA_A, acciones=acciones, partes=partes,
                                    **kw)]})
    con_aviso = [a | ({"motivo": "m"} if a["accion"] == "omitir"
                      else {"accion": "escribir", "aviso": "m"})
                 for a in acciones]
    incidencias = _inc({"obras": [_obra(OBRA_A, acciones=con_aviso,
                                        partes=partes, **kw)]})
    assert [f.parte for f in incidencias] == [f.parte for f in envio]
    return [f.parte for f in envio]


def test_f089_r3_un_delegado_y_otro_que_no_lo_es_cada_uno_el_suyo():
    """El hallazgo 2 de la M1 de F-088: los dos salían con los dos partes."""
    assert _partes_de(
        [_accion(1, recurso_ide=14), _accion(2, recurso_ide=15, delegado=True),
         _accion(3, "omitir", recurso_ide=15, delegado=True),
         _accion(4, "omitir", recurso_ide=14)],
        [PT, DELEG],
    ) == ["PT26/0001", "PT26/0003", "PT26/0003", "PT26/0001"]


def test_f089_r3_lineas_de_obra_y_de_postventa_cada_una_el_suyo():
    """También el delegado de postventa: al de delegación. Y la de postventa
    omitida antes de resolver su destino (viaja con `destino` «obra»), al de
    postventa."""
    assert _partes_de(
        [_accion(1), _accion(2, destino="postventa", es_postventa=True),
         _accion(3, destino="postventa", es_postventa=True, delegado=True),
         _accion(4, "omitir", es_postventa=True)],
        [PT, PV, DELEG],
    ) == ["PT26/0001", "PT26/0002", "PT26/0003", "PT26/0002"]


def test_f089_r3_el_parte_es_el_de_su_ano_y_mes():
    partes = [
        _parte("SEP", mes=9), PT, _parte("OCT25", ano=2025),
        _parte("PV-SEP", mes=9, obra_cod="9101"), PV,
        _parte("D25", ano=2025, mes=12, obra_cod="9200", delegacion=True),
        DELEG]
    pv = {"destino": "postventa", "es_postventa": True}
    assert _partes_de(
        [_accion(1), _accion(2, mes=9), _accion(3, ano=2025),
         _accion(4, **pv), _accion(5, mes=9, **pv),
         _accion(6, delegado=True), _accion(7, ano=2025, delegado=True)],
        partes,
    ) == ["PT26/0001", "SEP", "OCT25", "PT26/0002", "PV-SEP", "PT26/0003",
          "D25"]


def test_f089_r3_si_ninguno_casa_vacia_y_nunca_el_de_otro():
    pv = {"destino": "postventa", "es_postventa": True}
    # Sin parte de delegación, el delegado no toma el mensual.
    assert _partes_de([_accion(1, "omitir", delegado=True)], [PT]) == [""]
    # Solo el de delegación: el mensual no lo toma, ni siendo de su obra y mes.
    propia = _parte("D", delegacion=True)
    assert _partes_de([_accion(1, "omitir")], [propia]) == [""]
    assert _partes_de([_accion(1, "omitir", **pv)], [DELEG]) == [""]
    # La de obra no toma el de postventa, ni la de postventa omitida el de la
    # obra (modo real).
    assert _partes_de([_accion(1, "omitir")], [PV]) == [""]
    assert _partes_de([_accion(1, "omitir", **pv)], [PT]) == [""]
    # De otro mes, sin partes o con uno sin código.
    assert _partes_de([_accion(1, mes=9)], [PT]) == [""]
    assert _partes_de([_accion(1)], []) == [""]
    assert _partes_de([_accion(1)], [_parte(None, existe=False)]) == [""]


def test_f089_r3_postventa_dudosa_vacia():
    """Dos partes de otras obras, o uno sin obra: no se sabe cuál es."""
    pv = {"destino": "postventa", "es_postventa": True}
    assert _partes_de([_accion(1, **pv)],
                      [PT, PV, _parte("X", obra_cod="9102")]) == [""]
    assert _partes_de([_accion(1, "omitir", **pv)],
                      [PT, _parte("X", obra_cod=None)]) == [""]


def test_f089_r3_modo_pruebas_obra_y_postventa_en_la_obra_de_pruebas():
    """En pruebas todo va a la obra de pruebas: un mensual para las dos y el
    de delegación, en la misma obra."""
    pv = {"destino": "postventa", "es_postventa": True}
    assert _partes_de(
        [_accion(1), _accion(2, **pv), _accion(3, "omitir", **pv),
         _accion(4, delegado=True)],
        [_parte("PP", obra_cod="0404"),
         _parte("PD", obra_cod="0404", mes=12, delegacion=True)],
        forzada_pruebas=True, obra_destino=PRUEBAS,
    ) == ["PP", "PP", "PP", "PD"]


def test_f089_r3_postventa_que_se_escribe_en_su_propia_obra():
    """Si la obra de destino ES la de postventa solo hay un mensual: una
    línea que se escribe (o ya está) siempre tiene parte, así que es ese."""
    pv = {"destino": "postventa", "es_postventa": True}
    assert _partes_de([_accion(1, **pv), _accion(2, "ya_registrado", **pv),
                       _accion(3, "omitir", **pv)],
                      [PT]) == ["PT26/0001", "PT26/0001", ""]


@pytest.mark.parametrize("destino", [None, {}, 5])
def test_f089_r3_sin_obra_de_destino_vacia_salvo_el_delegado(destino):
    assert _partes_de([_accion(1), _accion(2, delegado=True),
                       _accion(3, destino="postventa", es_postventa=True)],
                      [PT, PV, DELEG], obra_destino=destino) == [
                          "", "PT26/0003", ""]


def test_f089_r3_el_vinculado_sigue_con_el_suyo():
    pf = {"obras": [
        _obra(OBRA_A, partes=[PT, DELEG], acciones=[
            _accion(1, "omitir", delegado=True, motivo="m")], vinculados=[
            _vinculado(1, 802, "omitir", motivo="m", parte_cod="PT/7")]),
        _obra(OBRA_B, acciones=[_accion(2, "omitir", motivo="m")])]}
    assert [f.parte for f in _envio(pf)] == ["PT26/0003", "PT/7", ""]
    assert [f.parte for f in _inc(pf)] == ["PT26/0003", "PT/7", ""]
