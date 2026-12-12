# tests/test_f084_casado.py
"""F-084 · T3 (R1-R10, R19): el casado de la partida por categoría y nombre
(`application/services/partida_matcher.py`; design §3.2).

- R1-R3: el nombre, solo contra `res`; primero exacto y, si no casa ninguna
  hoja por nombre, con la tolerancia fonética.
- R4: el casado de la categoría con el rol, como antes.
- R5-R6: `ING`, `ADMVO` y `AYTE`, en la categoría, el rol y el ámbito.
- R7-R8: un empate entre descripciones distintas no propone; entre iguales,
  la de código menor.
- R9: el caso de la 0729, con un presupuesto inventado.
- R10: el orden parte anterior → casamiento → último parte.
- R19: `text_match.py` y `partida_catalog.py`, byte a byte como en `dev`.

Los `ide`, las obras y los nombres son inventados. Sin red ni BBDD.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import pytest
from application.services import partida_matcher as pm
from application.services.partida_matcher import (
    ambito_categoria,
    match_partida,
)
from application.services.partida_resolver import (
    construir_catalogo,
    resolver_normal,
)
from application.services.propuesta_partida import (
    LineaHistorial,
    clave_orden_codigo,
    mayor_inicial,
    proponer_partida,
)

from tests.conftest import _fila

OBRA = 729000
OTRA = 730000
RECURSO = 77


def _presupuesto(*hojas, capitulo: str = "CI"):
    """Las hojas `(ide, cod, res[, tex])`, en ese orden, bajo un capítulo."""
    filas = [_fila(1, 0, 0, capitulo, "CAPITULO")]
    for pos, (ide, cod, res, *tex) in enumerate(hojas, start=1):
        filas.append({**_fila(ide, 1, pos, cod, res),
                      "tex": tex[0] if tex else None})
    return construir_catalogo(filas)


def _casa(categoria, nombre, *hojas):
    """(ide, puntuación, método) del casador sobre las hojas dadas, en el
    orden dado; None si no propone."""
    nodos = _presupuesto(*hojas)
    m = match_partida(categoria, nombre,
                      [n for n in nodos.values() if n.es_hoja])
    return (m.partida.ide, m.score, m.metodo) if m else None


# ============================ R1 · nombre exacto ========================= #
@pytest.mark.parametrize("parecida", [
    "ENCARGADO (MARTIM)",            # distancia de edición 1
    "ENCARGADO (MARTINEZ)",          # prefijo de 4 letras
    "ENCARGADO (MARRTIN)",           # plegado (dobles)
])
def test_f084_r1_el_nombre_exacto_gana_al_parecido(parecida):
    """La parecida va delante en el presupuesto y por código."""
    assert _casa("Encargado", "Martin Prueba",
                 (11, "CI.1", parecida),
                 (12, "CI.2", "ENCARGADO (MARTIN)")) == (
        12, 1.0, "auto_nombre")


def test_f084_r1_sin_acentos_ni_signos_ni_mayusculas():
    assert _casa("Encargado", "martín, prueba",
                 (11, "CI.1", "ENCARGADO (MARTIM)"),
                 (12, "CI.2", "ENCARGADO (Mártin.)")) == (
        12, 1.0, "auto_nombre")


def test_f084_r1_una_palabra_de_menos_de_4_letras_no_cuenta():
    """«Ada» es igual, pero corta: ninguna casa por nombre, las dos empatan
    por categoría y el casamiento no propone."""
    assert _casa("Encargado", "Ada",
                 (11, "CI.1", "ENCARGADO (ADA)"),
                 (12, "CI.2", "ENCARGADO (OTRO)")) is None
    assert _casa("Encargado", "Adas",
                 (11, "CI.1", "ENCARGADO (OTRO)"),
                 (12, "CI.2", "ENCARGADO (ADAS)")) == (
        12, 1.0, "auto_nombre")


def test_f084_r1_dos_palabras_del_nombre_sin_el_rol():
    """Nombre completo: 0,92 aunque el rol no case; gana al rol solo (0,90)."""
    assert _casa("Encargado", "Martin Prueba",
                 (11, "CI.1", "ENCARGADO"),
                 (12, "CI.2", "VARIOS (PRUEBA MARTIN)")) == (
        12, 0.92, "auto_nombre")


def test_f084_r1_una_palabra_sola_sin_el_rol_no_basta():
    assert _casa("Encargado", "Martin Prueba",
                 (12, "CI.2", "VARIOS (MARTIN)")) is None


def test_f084_r1_a_igual_rol_mas_palabras_del_nombre():
    assert _casa("Encargado", "Martin Prueba",
                 (11, "CI.1", "ENCARGADO (MARTIN)"),
                 (12, "CI.2", "ENCARGADO (MARTIN PRUEBA)")) == (
        12, 1.0, "auto_nombre")


# ============================ R2 · la fonética =========================== #
@pytest.mark.parametrize("res", [
    "ENCARGADO (MARTIM)", "ENCARGADO (MARTINEZ)", "ENCARGADO (MARRTIN)"])
def test_f084_r2_sin_exacto_la_tolerancia_fonetica(res):
    """Sin ninguna exacta por nombre se repite con la de siempre, aunque la
    pasada exacta case por categoría (D3 a)."""
    assert _casa("Encargado", "Martin Prueba",
                 (11, "CI.1", "ENCARGADO"),
                 (12, "CI.2", res)) == (12, 1.0, "auto_nombre")


def test_f084_r2_con_una_exacta_la_fonetica_no_se_hace():
    """Con la fonética ganaría la de dos palabras parecidas."""
    assert _casa("Encargado", "Martin Lopes",
                 (11, "CI.1", "ENCARGADO (MARTIM LOPEZ)"),
                 (12, "CI.2", "ENCARGADO (MARTIN)")) == (
        12, 1.0, "auto_nombre")


def test_f084_r2_sin_nombre_en_ninguna_queda_la_categoria():
    assert _casa("Encargado", "Martin Prueba",
                 (11, "CI.1", "ENCARGADO"),
                 (12, "CI.2", "CAPATAZ")) == (11, 0.9, "auto_categoria")


# ============================= R3 · solo `res` =========================== #
@pytest.mark.parametrize("nombre", ["Martin Prueba", "Martim Prueva"])
def test_f084_r3_el_nombre_en_el_tex_no_cuenta(nombre):
    """Ni exacto ni fonético: con el `tex` ganaba la 11 por nombre."""
    assert _casa("Encargado", nombre,
                 (11, "CI.1", "CAPATAZ", "a cargo de Martin Prueba"),
                 (12, "CI.2", "ENCARGADO")) == (12, 0.9, "auto_categoria")


def test_f084_r3_sin_res_no_casa_por_nombre():
    """Con `res` vacío el rol sale del `tex` (R4), pero el nombre no."""
    assert _casa("Encargado", "Martin Prueba",
                 (11, "CI.1", None, "ENCARGADO MARTIN PRUEBA")) == (
        11, 0.9, "auto_categoria")
    assert _casa(None, "Martin Prueba",
                 (11, "CI.1", "", "MARTIN PRUEBA")) is None


# ========================== R4 · categoría y rol ========================= #
@pytest.mark.parametrize("categoria, res, esperado", [
    ("Encargado", "ENCARGADO (MARTIN)", 0.9),
    ("Oficial", "OFICIAL (REMATES Y AYUDAS)", 0.9),    # hasta el paréntesis
    ("OFIC. 1a ALBANIL", "OFICIAL", 0.9),              # el rol, entero
    ("Enkargado", "ENCARGADO", 0.9),                   # plegado
    ("Encargato", "ENCARGADO", 0.9),                   # distancia 1
    ("JEFE PRODUCCION", "JEFE DE GRUPO", 0.7),         # una de dos basta
    ("INSTALACIONES", "INST. INTERIOR", 0.9),          # prefijo de 4
    ("TECNICO CALIDAD PREVENCION", "CALIDAD Y OTRAS COSAS", None),  # 1/3
    ("Encargado", "CAPATAZ", None),
    (None, "ENCARGADO", None),
    ("de la", "ENCARGADO", None),
])
def test_f084_r4_el_rol_como_antes(categoria, res, esperado):
    r = _casa(categoria, None, (11, "CI.1", res))
    assert r == ((11, esperado, "auto_categoria") if esperado else None)


def test_f084_r4_el_rol_del_tex_si_no_hay_res():
    assert _casa("Encargado", None, (11, "CI.1", None, "ENCARGADO")) == (
        11, 0.9, "auto_categoria")


def test_f084_r4_el_rol_exacto_gana_al_que_lo_contiene():
    assert _casa("Jefe de obra", None,
                 (11, "CI.1", "AYUDANTE JEFE DE OBRA"),
                 (12, "CI.2", "JEFE DE OBRA")) == (12, 0.9, "auto_categoria")


def test_f084_r4_el_umbral_sigue_siendo_parametro():
    nodos = _presupuesto((11, "CI.1", "CALIDAD Y OTRAS COSAS"))
    hojas = [nodos[11]]
    args = ("TECNICO CALIDAD PREVENCION", None, hojas)
    assert match_partida(*args) is None
    assert match_partida(*args, umbral=0.3).score == 0.6333


# ============================ R5 · abreviaturas ========================== #
@pytest.mark.parametrize("corta, larga", [
    ("ING. INSTALACIONES", "INGENIERO INSTALACIONES"),
    ("ING INSTALACIONES", "INGENIERO INSTALACIONES"),
    ("ADMVO OBRA", "ADMINISTRATIVO DE OBRA"),
    ("Admvo. obra", "ADMINISTRATIVO DE OBRA"),
    ("AYTE. TOPOGRAFO", "AYUDANTE TOPOGRAFO"),
    ("AYTE", "AYUDANTE"),
])
def test_f084_r5_en_la_categoria_y_en_el_rol(corta, larga):
    """La abreviatura y la palabra entera son la misma, a los dos lados: rol
    exacto, que gana a otra que también la contiene con un código menor."""
    for categoria, res in ((corta, larga), (larga, corta), (corta, corta)):
        assert _casa(categoria, None,
                     (11, "CI.1", f"{larga} ESPECIAL"),
                     (12, "CI.2", res)) == (12, 0.9, "auto_categoria")


def test_f084_r5_sin_la_abreviatura_no_casaria():
    assert _casa("ADMVO OBRA", None,
                 (11, "CI.1", "ADMINISTRATIVO DE OBRA")) == (
        11, 0.9, "auto_categoria")
    assert _casa("AYTE", None, (11, "CI.1", "AYUDANTE")) == (
        11, 0.9, "auto_categoria")


def test_f084_r5_lista_cerrada_de_palabras_enteras():
    assert pm.ABREVIATURAS_CATEGORIA == {
        "ing": "ingeniero", "admvo": "administrativo", "ayte": "ayudante"}
    # «INGLES» empieza por «ING» y no lo es.
    assert _casa("INGLES", None, (11, "CI.1", "INGENIERO")) is None


def test_f084_r5_las_del_nombre_no_se_expanden():
    """La lista es de la categoría: un nombre no la usa."""
    assert _casa("Encargado", "Ayte Prueba",
                 (11, "CI.1", "ENCARGADO (AYUDANTE)"),
                 (12, "CI.2", "ENCARGADO (PRUEBA)")) == (
        12, 1.0, "auto_nombre")


def test_f084_r5_las_de_la_partida_no_cuentan_para_el_nombre():
    """En la partida, las enteras son las del rol: el nombre se busca en la
    descripción tal como está escrita."""
    assert _casa("Encargado", "Ayudante Prueba",
                 (11, "CI.1", "ENCARGADO (AYTE)"),
                 (12, "CI.2", "ENCARGADO (PRUEBA)")) == (
        12, 1.0, "auto_nombre")


# =============================== R6 · ámbito ============================= #
@pytest.mark.parametrize("categoria, ambito", [
    ("ING. INSTALACIONES", {"CI"}),
    ("ING INSTALACIONES", {"CI"}),
    ("ADMVO OBRA", {"CI"}),
    ("AYTE. TOPOGRAFO", {"CI", "CD"}),      # ayudante: de producción
    ("INSTALACIONES", {"CI", "CD"}),        # sin la abreviatura
    ("Encargado", {"CI"}),
    ("Oficial 1ª", {"CI", "CD"}),
    (None, {"CI", "CD"}),
])
def test_f084_r6_ambito_con_las_abreviaturas(categoria, ambito):
    assert ambito_categoria(categoria) == ambito


@pytest.mark.parametrize("categoria", ["ING. INSTALACIONES", "ADMVO OBRA"])
def test_f084_r6_sin_propuesta_el_selector_sale_en_ci(categoria):
    assert mayor_inicial(None, {}, categoria) == "CI"


# ================================ R7 · empates =========================== #
EMPATADAS = ((11, "CI.1", "JEFE DE GRUPO"), (12, "CI.2", "JEFE DE OBRA"))


@pytest.mark.parametrize("hojas", [EMPATADAS, EMPATADAS[::-1]])
def test_f084_r7_empate_de_descripciones_distintas_no_propone(hojas):
    assert _casa("JEFE PRODUCCION", None, *hojas) is None


def test_f084_r7_tambien_por_nombre():
    assert _casa("Encargado", "Martin Prueba",
                 (11, "CI.1", "ENCARGADO 1 (MARTIN)"),
                 (12, "CI.2", "ENCARGADO 2 (MARTIN)")) is None


def test_f084_r7_el_empate_exacto_no_se_repite_con_la_fonetica():
    """R2 y R7: dos con el nombre exacto empatan. La parecida, que sería la
    única con la fonética, no desempata: la exacta ya casó por nombre."""
    assert _casa("Encargado", "Martin Lopes",
                 (11, "CI.1", "ENCARGADO 1 (MARTIN)"),
                 (12, "CI.2", "ENCARGADO 2 (MARTIN)"),
                 (13, "CI.3", "ENCARGADO (MARTIM LOPEZ)")) is None


def test_f084_r7_dos_iguales_y_una_distinta_no_propone():
    assert _casa("JEFE PRODUCCION", None, (11, "CI.1", "JEFE DE OBRA"),
                 *EMPATADAS) is None


def test_f084_r7_solo_empatan_las_de_la_mejor_clave():
    """Dos empatadas por debajo de la mejor no estorban."""
    assert _casa("JEFE PRODUCCION", None, *EMPATADAS,
                 (13, "CI.3", "JEFE DE PRODUCCION")) == (
        13, 0.9, "auto_categoria")


def test_f084_r7_tras_el_empate_decide_el_ultimo_parte():
    """R7 y R10: el casamiento no propone y el paso (3) sí."""
    nodos = _presupuesto(*EMPATADAS)
    p = proponer_partida(nodos, [_h(OTRA, "CI.2", "JEFE DE OBRA")], RECURSO,
                         OBRA, "JEFE PRODUCCION", None)
    assert (p.paride, p.metodo) == (12, "ultimo_parte")
    assert proponer_partida(nodos, [], RECURSO, OBRA, "JEFE PRODUCCION",
                            None) is None


def test_f084_r7_el_empate_es_a_6_decimales():
    """Como `_maximo_unico`: dos claves que solo difieren en el 7º decimal
    empatan; en el 6º, no. Claves puestas a mano: el casador no las da a
    voluntad."""
    nodos = _presupuesto(*EMPATADAS)
    una, otra = (pm.PartidaMatch(nodos[i], 0.7, "auto_categoria")
                 for i in (11, 12))

    def ganadora(a, b):
        return pm._ganadora([((0.7, 0, a, 0), una), ((0.7, 0, b, 0), otra)])
    assert ganadora(0.1234561, 0.1234564) is None
    assert ganadora(0.123456, 0.123457) is otra
    assert ganadora(0.123457, 0.123456) is una


# ==================== R8 · todas con la misma descripción ================ #
@pytest.mark.parametrize("menor, mayor", [
    ("CI.01.08", "CI.01.08_1"),
    ("CI.1.9", "CI.1.10"),          # orden natural, no el de texto
])
@pytest.mark.parametrize("del_reves", [False, True])
def test_f084_r8_iguales_la_de_codigo_menor(menor, mayor, del_reves):
    hojas = [(11, mayor, "CAPATAZ"), (12, menor, "Capatáz.")]
    assert _casa("Capataz", None, *(hojas[::-1] if del_reves else hojas)
                 ) == (12, 0.9, "auto_categoria")


def test_f084_r8_desde_el_resolutor_con_el_presupuesto():
    nodos = _presupuesto((11, "CI.1.10", "CAPATAZ"), (12, "CI.1.9", "CAPATAZ"))
    assert resolver_normal(nodos, "Capataz", None) == (
        12, "CI.1.9", "auto_categoria")


@pytest.mark.parametrize("del_reves", [False, True])
def test_f084_r8_mismo_codigo_no_depende_del_orden(del_reves):
    """Mismo código y descripción: la de menor `ide`, como el catálogo."""
    hojas = [(12, "CI.01", "CAPATAZ"), (11, "CI.1", "CAPATAZ")]
    assert _casa("Capataz", None, *(hojas[::-1] if del_reves else hojas)
                 )[0] == 11


@pytest.mark.parametrize("del_reves", [False, True])
def test_f084_r8_sin_descripcion_cuentan_como_iguales(del_reves):
    """R8 a la letra: si ninguna empatada tiene `res`, son iguales aunque
    su `tex`, que da el rol, sea distinto: la de código menor."""
    hojas = [(12, "CI.2", None, "ENCARGADO (zona norte)"),
             (11, "CI.1", None, "ENCARGADO OBRA (zona sur)")]
    assert _casa("Encargado de obra", None,
                 *(hojas[::-1] if del_reves else hojas)) == (
        11, 0.9, "auto_categoria")


def test_f084_r8_la_clave_de_orden_es_la_misma_funcion():
    """Se movió al casador; `propuesta_partida` la sigue dando."""
    assert clave_orden_codigo is pm.clave_orden_codigo


# ============================ R9 · el caso 0729 ========================== #
#: Partidas de `CD` cuya descripción empieza por «INST.» (casa por prefijo
#: con «INSTALACIONES») y, en la primera, un `tex` con «irán» (casaba por
#: nombre con uno de 4 letras a distancia 1); en `CI`, las dos del ingeniero.
PRESUPUESTO_0729 = [
    _fila(100, 0, 0, "CD", "COSTES DIRECTOS"),
    _fila(110, 100, 1, "02", "SANEAMIENTO"),
    {**_fila(111, 110, 1, "02.01.31", "INST. PEQUEÑA RED DE EVACUACION"),
     "tex": "Red enterrada con sus arquetas."},
    _fila(120, 100, 2, "18", "FONTANERIA"),
    {**_fila(121, 120, 1, "18.65", "INST. INTERIOR BAÑO"),
     "tex": "Los tubos irán empotrados en la pared."},
    _fila(200, 0, 1, "CI", "COSTES INDIRECTOS"),
    _fila(210, 200, 1, "CI.01", "PERSONAL"),
    _fila(217, 210, 1, "CI.01.17", "INGENIERO INSTALACIONES"),
    _fila(216, 210, 2, "CI.01.16", "INGENIERO INSTALACIONES"),
    _fila(202, 210, 3, "CI.01.02", "JEFE DE OBRA"),
]


@pytest.mark.parametrize("nombre", ["Prueba, Ilan", "Prueba, Alguien"])
def test_f084_r9_el_ingeniero_de_la_0729_va_a_ci(nombre):
    """Ninguno de los dos trabajadores va a una partida de `CD`: ni el que
    casaba por el «irán» del `tex` ni el que casaba por «INST.»."""
    nodos = construir_catalogo(PRESUPUESTO_0729)
    p = proponer_partida(nodos, [], RECURSO, OBRA, "ING. INSTALACIONES",
                         nombre)
    assert (p.paride, p.cod, p.metodo) == (216, "CI.01.16", "auto_categoria")


# ============================= R10 · el orden ============================ #
def _h(obra: int, cod: str, res: str, paride: int = 900) -> LineaHistorial:
    return LineaHistorial(
        reside=RECURSO, obride=obra, obra_cod="0729", parte_cod="PT26/1",
        ano=2026, mes=10, can=1.0, paride=paride, par_cod=cod, par_res=res)


def test_f084_r10_parte_anterior_casamiento_ultimo_parte():
    nodos = _presupuesto((11, "CI.1", "ENCARGADO"), (12, "CI.2", "CAPATAZ"),
                         (13, "CI.3", "VIGILANTE"))
    anterior = _h(OBRA, "CI.2", "CAPATAZ", paride=12)
    ultimo = _h(OTRA, "CI.3", "VIGILANTE")

    def p(historial, categoria):
        r = proponer_partida(nodos, historial, RECURSO, OBRA, categoria,
                             None)
        return r.paride, r.metodo
    assert p([anterior, ultimo], "Encargado") == (12, "parte_anterior")
    assert p([ultimo], "Encargado") == (11, "auto_categoria")
    assert p([ultimo], "Astronauta") == (13, "ultimo_parte")


# ========================= R19 · las otras dos copias ==================== #
#: SHA-256 de los dos ficheros en `dev` (`f1040c7`).
HUELLAS = {
    "text_match.py":
        "a8ab02b5de7b20357fb863afc93afcc1a5a08e5c1e994616dc1a60b23ddd7e03",
    "partida_catalog.py":
        "4bfc01763ce672767d4d09b0f95c0ac714630c845fa31cb02a2700d627f0c336",
}


@pytest.mark.parametrize("fichero", sorted(HUELLAS))
def test_f084_r19_las_otras_copias_no_cambian(fichero):
    ruta = (Path(__file__).resolve().parents[1] / "application" / "services"
            / fichero)
    assert hashlib.sha256(ruta.read_bytes()).hexdigest() == HUELLAS[fichero]
