# tests/test_f084_parte_anterior.py
"""F-084 · T1 (R24-R28): el parte anterior es la ÚLTIMA línea del recurso en
la obra, no la de más `can` (D11-D14 del humano, 2026-12-12; design §3.1).

- R24: el mes más reciente; en él, la `fec` más reciente y, a igual `fec`,
  el mayor `ide` (la última escrita), solo con `can` > 0. Misma clave en dos
  partidas (dobles sin `ide`): no propone, sea cual sea el orden.
- R25: si esa partida ya no es hoja activa, sigue el casamiento.
- R26: el origen, con las líneas de ese mes y esa partida.
- R27: el historial del vinculado usa la misma función con sus `CI*`; el
  último parte (paso 3) sigue sumando `can`.
- R28: las dos lecturas traen `h.ide` y `h.fec` en la misma consulta.

Sin red ni BBDD; los `ide` son inventados.
"""
from __future__ import annotations

import random

import pytest
from application.services.propuesta_partida import (
    LineaHistorial,
    previa_en_obra,
    proponer_partida,
    ultima_de_recurso,
)
from application.services.reglas_vinculados import partida_por_historial

from tests.test_f050_propuesta import (
    FILA_SIGRID,
    OBRA,
    OTRA,
    RECURSO,
    _cliente_historial,
    _hojas,
    _nodos,
)

#: Partidas activas del presupuesto de `test_f050_propuesta`, y la de baja.
JEFE = (2105, "CI.1.5", "JEFE DE OBRA")
ENCARGADO = (2108, "CI.1.8", "ENCARGADO (ACUNA)")
ADMINISTRATIVO = (2109, "CI.1.9", "ADMINISTRATIVO")
DE_BAJA = (2111, "CI.1.11", "VIGILANTE")
SEGUROS = (3001, "CP.1", "SEGUROS")


def _h(partida, *, can=1.0, ano=2026, mes=9, obra=OBRA, parte="PT26/00319",
       **nuevos) -> LineaHistorial:
    """Una línea del historial; `hide` y `fec`, solo si el test los da."""
    paride, cod, res = partida
    return LineaHistorial(
        reside=RECURSO, obride=obra, obra_cod=f"0{obra}", parte_cod=parte,
        ano=ano, mes=mes, can=can, paride=paride, par_cod=cod, par_res=res,
        **nuevos)


def _previa(*lineas):
    return previa_en_obra(list(lineas), RECURSO, OBRA, _hojas(_nodos()))


def _paride(*lineas):
    """La partida del paso (1), igual con las líneas en cualquier orden."""
    salidas = set()
    for semilla in range(6):
        barajadas = list(lineas)
        random.Random(semilla).shuffle(barajadas)
        p = _previa(*barajadas)
        salidas.add(p.paride if p else None)
    assert len(salidas) == 1, f"depende del orden: {salidas}"
    return salidas.pop()


# ============================ R24 · la última ============================ #
def test_f084_r24_gana_la_ultima_escrita_no_la_de_mas_can():
    """Dos partidas en el mes, la misma `fec`: la de más `can` se escribió
    antes. Gana la de mayor `ide`."""
    assert _paride(_h(JEFE, can=0.9, hide=100, fec=20260930),
                   _h(ENCARGADO, can=0.1, hide=101, fec=20260930)) == 2108


def test_f084_r24_no_suma_can():
    assert _paride(_h(JEFE, can=0.4, hide=100, fec=20260930),
                   _h(JEFE, can=0.4, hide=101, fec=20260930),
                   _h(ENCARGADO, can=0.2, hide=102, fec=20260930)) == 2108


def test_f084_r24_la_fec_manda_sobre_el_ide():
    """La de `fec` más reciente, aunque la otra se escribiera después."""
    assert _paride(_h(JEFE, can=0.5, hide=200, fec=20260930),
                   _h(ENCARGADO, can=0.5, hide=300, fec=20260915)) == 2105


def test_f084_r24_regularizacion_con_fec_atrasada():
    """Un parte de junio con una línea de `fec` de enero escrita después: el
    mes es el del parte y, en él, manda la `fec`."""
    assert _paride(_h(JEFE, mes=6, hide=500, fec=20260630),
                   _h(ENCARGADO, mes=6, can=3.0, hide=900, fec=20260131),
                   _h(ADMINISTRATIVO, mes=5, hide=950, fec=20260731)) == 2105


def test_f084_r24_el_mes_manda_sobre_la_fec_y_el_ide():
    assert _paride(_h(JEFE, ano=2026, mes=1, hide=1, fec=20260101),
                   _h(ENCARGADO, ano=2025, mes=12, hide=999,
                      fec=20261231)) == 2105


def test_f084_r24_el_ano_manda_sobre_el_mes():
    assert _paride(_h(JEFE, ano=2026, mes=2, hide=1, fec=1),
                   _h(ENCARGADO, ano=2025, mes=11, hide=2, fec=2)) == 2105


@pytest.mark.parametrize("can", [0.0, -0.5, None])
def test_f084_r24_una_linea_sin_can_positivo_no_cuenta(can):
    """D12: una línea a 0 o negativa no es trabajo, aunque sea la última."""
    assert _paride(_h(JEFE, can=0.2, hide=100, fec=20260930),
                   _h(ENCARGADO, can=can, hide=101, fec=20260930)) == 2105
    assert _paride(_h(JEFE, can=0.2, mes=7, hide=100, fec=20260731),
                   _h(ENCARGADO, can=can, mes=9, hide=101,
                      fec=20260930)) == 2105


def test_f084_r24_can_positivo_por_pequeno_que_sea_cuenta():
    assert _paride(_h(JEFE, can=1.0, hide=100, fec=20260930),
                   _h(ENCARGADO, can=0.0004, hide=101, fec=20260930)) == 2108


@pytest.mark.parametrize("can", [0.0, -1.0])
def test_f084_r24_solo_lineas_sin_can_positivo_va_al_casamiento(can):
    """Sin ninguna línea con `can` > 0 en la obra, el paso (1) no propone y
    actúa el casamiento."""
    lineas = [_h(JEFE, can=can)]
    assert _previa(*lineas) is None
    p = proponer_partida(_nodos(), lineas, RECURSO, OBRA, "Encargado",
                         "Acuna Mera, Antonio")
    assert (p.paride, p.metodo) == (2108, "auto_nombre")


def test_f084_r24_misma_clave_en_dos_partidas_no_propone():
    """Dobles sin `ide` (ni `fec`): nunca «la primera»."""
    assert _paride(_h(JEFE, can=0.9), _h(ENCARGADO, can=0.1)) is None
    assert _paride(_h(JEFE, can=0.9, hide=7, fec=20260930),
                   _h(ENCARGADO, can=0.1, hide=7, fec=20260930)) is None


def test_f084_r24_misma_clave_en_la_misma_partida_si_propone():
    assert _paride(_h(JEFE, can=0.3), _h(JEFE, can=0.3)) == 2105


def test_f084_r24_el_empate_de_clave_es_solo_el_de_la_ultima():
    """Dos partidas empatadas por debajo de la última no estorban."""
    assert _paride(_h(JEFE, hide=7, fec=20260930),
                   _h(ENCARGADO, hide=7, fec=20260930),
                   _h(ADMINISTRATIVO, hide=8, fec=20260930)) == 2109


# ========================= R25 · la última de baja ======================= #
def test_f084_r25_la_ultima_de_baja_no_busca_otra_anterior():
    """D14 (a): la última ya no es hoja activa ⇒ el paso (1) no propone,
    aunque haya otra anterior que sí lo sea, y sigue el casamiento."""
    lineas = [_h(DE_BAJA, mes=9), _h(JEFE, mes=8)]
    assert _previa(*lineas) is None
    p = proponer_partida(_nodos(), lineas, RECURSO, OBRA, "Encargado",
                         "Acuna Mera, Antonio")
    assert (p.paride, p.metodo) == (2108, "auto_nombre")


# ============================== R26 · origen ============================= #
def test_f084_r26_origen_con_las_lineas_de_ese_mes_y_esa_partida():
    p = _previa(_h(JEFE, can=0.5, parte="PT26/00319"),
                _h(JEFE, can=0.5, parte="PT26/00400"),
                _h(JEFE, mes=8, parte="PT26/00200"))
    assert (p.metodo, p.origen) == (
        "parte_anterior",
        "parte PT26/00319, PT26/00400 · 09/2026 · obra 0694")


def test_f084_r26_origen_sin_las_de_otra_partida_del_mes():
    p = _previa(_h(JEFE, can=5.0, parte="PT26/00319", hide=1),
                _h(ENCARGADO, can=0.1, parte="PT26/00400", hide=2),
                _h(ENCARGADO, mes=8, parte="PT26/00200", hide=3))
    assert (p.paride, p.origen) == (
        2108, "parte PT26/00400 · 09/2026 · obra 0694")


# ============================ R27 · el alcance =========================== #
def test_f084_r27_el_historial_del_vinculado_tambien_la_ultima():
    nodos = _nodos()
    elegida = partida_por_historial(
        [_h(JEFE, can=0.9, hide=100, fec=20260930),
         _h(ENCARGADO, can=0.1, hide=101, fec=20260930),
         # Solo cuentan sus `CI*`: la última de todas es una `CP*`.
         _h(SEGUROS, can=0.5, hide=102, fec=20260930)],
        RECURSO, OBRA, nodos)
    assert (elegida.paride, elegida.origen) == (
        2108, "parte PT26/00319 · 09/2026 · obra 0694")


def test_f084_r27_el_ultimo_parte_sigue_sumando_can():
    """D13 (a): el paso (3), en otra obra, sin cambios: gana la de más `can`
    del último mes y, en empate, no propone."""
    def ultima(*lineas):
        return ultima_de_recurso(list(lineas), RECURSO, OBRA,
                                 _hojas(_nodos()))
    assert ultima(_h(ADMINISTRATIVO, obra=OTRA, can=0.9),
                  _h(ENCARGADO, obra=OTRA, can=0.1)).paride == 2109
    assert ultima(_h(ADMINISTRATIVO, obra=OTRA, can=0.5),
                  _h(ENCARGADO, obra=OTRA, can=0.5)) is None


# =========================== R28 · las lecturas ========================== #
#: La SQL de cada lectura, entera: lo único que cambia son dos columnas.
COLUMNAS = (
    "SELECT h.reside AS reside, m.obride AS obride, co.cod AS obra_cod, "
    "c.cod AS parte_cod, m.ano AS ano, m.mes AS mes, h.can AS can, "
    "h.paride AS paride, p.cod AS par_cod, p.res AS par_res, "
    "h.ide AS hide, h.fec AS fec "
    "FROM hmores h JOIN hmo m ON m.ide = h.hmoide "
    "JOIN con c ON c.ide = m.ide JOIN con co ON co.ide = m.obride ")
SQL_TITULARES = COLUMNAS + (
    "JOIN auxhor a ON a.ide = h.horide "
    "JOIN obrparpar p ON p.ide = h.paride "
    "WHERE h.reside IN (?,?) AND c.tip = ? "
    "AND a.cod LIKE 'M%' AND p.obride = m.obride "
    "AND (m.ano * 100 + m.mes) BETWEEN ? AND ?")
SQL_VINCULADOS = COLUMNAS + (
    "JOIN obrparpar p ON p.ide = h.paride "
    "WHERE h.reside IN (?,?) AND m.obride = ? AND c.tip = ? "
    "AND p.obride = m.obride AND (m.ano * 100 + m.mes) BETWEEN ? AND ?")


def test_f084_r28_historial_partidas_lee_ide_y_fec():
    cli, falso = _cliente_historial(tip_parte=35)
    cli.historial_partidas([12, 10], 202410, 202610)
    assert falso.llamadas == [(SQL_TITULARES, [10, 12, 35, 202410, 202610])]


def test_f084_r28_historial_de_vinculados_lee_ide_y_fec():
    cli, falso = _cliente_historial(tip_parte=35)
    cli.historial_de_vinculados([12, 10], 678000, 202410, 202610)
    assert falso.llamadas == [
        (SQL_VINCULADOS, [10, 12, 678000, 35, 202410, 202610])]


@pytest.mark.parametrize("hide, fec, esperado", [
    (987654, 20260930, (987654, 20260930)),
    ("987654", "20260930", (987654, 20260930)),
    (None, None, (0, 0)),
])
def test_f084_r28_mapea_ide_y_fec(hide, fec, esperado):
    cli, _ = _cliente_historial([{**FILA_SIGRID, "hide": hide, "fec": fec}])
    for lineas in (cli.historial_partidas([4321], 202409, 202609),
                   cli.historial_de_vinculados([4321], 694, 202409, 202609)):
        [l] = lineas
        assert (l.hide, l.fec) == esperado
        assert (l.reside, l.paride, l.can) == (4321, 2105, 0.4)


def test_f084_r28_una_fila_sin_ide_ni_fec_sigue_valiendo():
    cli, _ = _cliente_historial([FILA_SIGRID])
    [l] = cli.historial_partidas([4321], 202409, 202609)
    assert (l.hide, l.fec) == (0, 0)


def test_f084_r28_los_campos_nuevos_van_al_final_y_con_defecto():
    """Las líneas construidas sin ellos (otros tests, otros dobles) valen."""
    campos = list(LineaHistorial.__dataclass_fields__)
    assert campos[-2:] == ["hide", "fec"]
    l = _h(JEFE)
    assert (l.hide, l.fec) == (0, 0)


def test_f084_r24_de_la_fila_de_sigrid_a_la_propuesta():
    """De punta a punta: la lectura trae `ide` y `fec` y el paso (1) los
    usa."""
    filas = [{**FILA_SIGRID, "can": 0.9, "hide": 50, "fec": 20260930},
             {**FILA_SIGRID, "can": 0.1, "hide": 51, "fec": 20260930,
              "paride": 2108, "par_cod": "CI.1.8",
              "par_res": "ENCARGADO (ACUNA)"}]
    cli, _ = _cliente_historial(filas)
    p = proponer_partida(_nodos(), cli.historial_partidas(
        [4321], 202409, 202609), RECURSO, OBRA, "Topografo", "Nadie")
    assert (p.paride, p.metodo) == (2108, "parte_anterior")
