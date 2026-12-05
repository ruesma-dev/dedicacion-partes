# tests/test_f086_lectura_delegacion.py
"""F-086 · La lectura del mes con el parte de delegación, en dos ramas.

Con la marca del parte de delegación, `lineas_mensuales_del_periodo` y
`lineas_por_synckey_del_periodo` leen en UNA sentencia (por trozo de
recursos) que une con `UNION ALL` la rama del parte (periodo y obra del
parte, `NOT _ES_DELEG`) y la de delegación (periodo y obra de la línea,
`_ES_DELEG`), con un `ORDER BY ide` al final (R1-R8). Sin marca, el SQL de
siempre (R9); un `truncated` sube (R10); cada lectura se mide con su nombre
(R11); lo que no cambia, igual (R12).

R13 es el oráculo: unas tablas mínimas en SQLite en memoria (`sqlite3` de la
biblioteca estándar; no es una BBDD del proyecto) donde el SQL de F-053,
CONGELADO aquí tal como estaba en `df92fd7`, y el que emite hoy el cliente
devuelven las mismas filas en el mismo orden. Los dos pasan por la misma
traducción de dialecto (`ISNULL(`→`IFNULL(`, `? + CAST(`→`? || CAST(`).

Sin red ni BBDD de Sigrid; los `ide` y los códigos son inventados.
"""
from __future__ import annotations

import inspect
import sqlite3

import pytest
from domain.models.registro_models import LineaMensualSigrid
from infrastructure.sigrid import sigrid_write_client as mod
from infrastructure.sigrid.sigrid_write_client import (
    SigridWriteClient,
    medir_lecturas,
)

from tests.test_f053_cliente import ES_DELEG, MARCA, ClienteSQL, D

TIP = 35
VIN = "porcentajes:vin:"

# --------------------- el SQL de F-053, congelado ---------------------- #
# Copia literal del que emitía `df92fd7` (F-053 R23 y D2 bis). No se toca:
# es el oráculo de R13 y sobrevive al cambio del cliente.

_ES53 = ("(ISNULL(c.res, '') LIKE ? OR ISNULL(m.synckey, '') = "
         "? + CAST(m.ano AS VARCHAR(4)))")
_PERIODO53 = (f"((NOT {_ES53} AND m.ano = ? AND m.mes = ?) "
              f"OR ({_ES53} AND h.ano = ? AND h.mes = ?))")
_OBRA53 = f"CASE WHEN {_ES53} THEN h.obride ELSE m.obride END"
MENSUALES_F053 = (
    "SELECT h.ide AS ide, h.reside AS reside, "
    f"{_OBRA53} AS obride, "
    "co.cod AS obra_cod, m.ide AS parte_ide, c.cod AS parte_cod, "
    "c.est AS parte_est, a.cod AS hora, h.can AS can, h.fec AS fec, "
    "h.paride AS paride, p.cod AS par_cod, p.res AS par_res, "
    "h.synckey AS synckey, CAST(h.tex AS NVARCHAR(400)) AS tex "
    "FROM hmores h JOIN hmo m ON m.ide = h.hmoide "
    f"JOIN con c ON c.ide = m.ide JOIN con co ON co.ide = {_OBRA53} "
    "JOIN auxhor a ON a.ide = h.horide "
    "LEFT JOIN obrparpar p ON p.ide = h.paride "
    "WHERE c.tip = ? AND ISNULL(m.reside, 0) = 0 "
    f"AND {_PERIODO53} "
    "AND co.emp = ? AND ISNULL(h.can, 0) <> 0")
VINCULADOS_F053 = (
    "SELECT h.ide AS ide, h.reside AS reside, "
    "h.synckey AS synckey, CAST(h.tex AS NVARCHAR(400)) AS tex "
    "FROM hmores h JOIN hmo m ON m.ide = h.hmoide "
    f"JOIN con c ON c.ide = m.ide JOIN con co ON co.ide = {_OBRA53} "
    "WHERE c.tip = ? AND ISNULL(m.reside, 0) = 0 "
    f"AND {_PERIODO53} AND co.emp = ? AND h.synckey LIKE ? "
    "ORDER BY h.ide")


def _f053_mensuales(empresa, ano, mes, resides, solo_m):
    """Las sentencias de F-053 (texto y parámetros), como las componía."""
    sql = MENSUALES_F053 + (" AND a.cod LIKE 'M%'" if solo_m else "")
    base = [*D, *D, TIP, *D, ano, mes, *D, ano, mes, empresa]
    if resides is None:
        return [(f"{sql} ORDER BY h.ide", base)]
    res = sorted({int(r) for r in resides if r})
    return [((f"{sql} AND h.reside IN ({','.join('?' for _ in t)}) "
              "ORDER BY h.ide"), base + t)
            for t in (res[i:i + 500] for i in range(0, len(res), 500))]


def _f053_vinculados(empresa, ano, mes, prefijo):
    return [(VINCULADOS_F053, [*D, TIP, *D, ano, mes, *D, ano, mes, empresa,
                               f"{prefijo}%"])]


# ----------------------- la forma nueva (R1-R8) ------------------------ #

PARTE = ("m.obride", f"m.ano = ? AND m.mes = ? AND NOT {ES_DELEG}")
DELEG = ("h.obride", f"h.ano = ? AND h.mes = ? AND {ES_DELEG}")


def _rama_mensual(rama, solo_m=True, n_res=0) -> str:
    obra, periodo = rama
    return (
        "SELECT h.ide AS ide, h.reside AS reside, "
        f"{obra} AS obride, "
        "co.cod AS obra_cod, m.ide AS parte_ide, c.cod AS parte_cod, "
        "c.est AS parte_est, a.cod AS hora, h.can AS can, h.fec AS fec, "
        "h.paride AS paride, p.cod AS par_cod, p.res AS par_res, "
        "h.synckey AS synckey, CAST(h.tex AS NVARCHAR(400)) AS tex "
        "FROM hmores h JOIN hmo m ON m.ide = h.hmoide "
        f"JOIN con c ON c.ide = m.ide JOIN con co ON co.ide = {obra} "
        "JOIN auxhor a ON a.ide = h.horide "
        "LEFT JOIN obrparpar p ON p.ide = h.paride "
        f"WHERE c.tip = ? AND ISNULL(m.reside, 0) = 0 AND {periodo} "
        "AND co.emp = ? AND ISNULL(h.can, 0) <> 0"
        + (" AND a.cod LIKE 'M%'" if solo_m else "")
        + (f" AND h.reside IN ({','.join('?' * n_res)})" if n_res else ""))


def _rama_vinculados(rama) -> str:
    obra, periodo = rama
    return (
        "SELECT h.ide AS ide, h.reside AS reside, "
        "h.synckey AS synckey, CAST(h.tex AS NVARCHAR(400)) AS tex "
        "FROM hmores h JOIN hmo m ON m.ide = h.hmoide "
        f"JOIN con c ON c.ide = m.ide JOIN con co ON co.ide = {obra} "
        f"WHERE c.tip = ? AND ISNULL(m.reside, 0) = 0 AND {periodo} "
        "AND co.emp = ? AND h.synckey LIKE ?")


def _union(a: str, b: str) -> str:
    return f"{a} UNION ALL {b} ORDER BY ide"


def _rama_params(empresa, ano, mes, cola=()) -> list:
    return [TIP, ano, mes, *D, empresa, *cola]


# ------------------------------- R1-R7 --------------------------------- #

def test_f086_r1_una_sentencia_con_union_all_sin_or_ni_case():
    cli = ClienteSQL([], marca_delegacion=MARCA)
    cli.lineas_mensuales_del_periodo(1, 2026, 11, resides=[5])
    [(sql, _)] = cli.llamadas
    assert sql.count(" UNION ALL ") == 1 and sql.count("SELECT ") == 2
    assert "CASE" not in sql
    assert "h.ano = ? AND h.mes = ?) OR" not in sql and ") OR (" not in sql
    assert not hasattr(mod, "_PERIODO_DELEG")


def test_f086_r2_la_rama_del_parte_y_la_de_delegacion():
    cli = ClienteSQL([], marca_delegacion=MARCA)
    cli.lineas_mensuales_del_periodo(1, 2026, 11, solo_m=False)
    [(sql, _)] = cli.llamadas
    parte, deleg = sql.removesuffix(" ORDER BY ide").split(" UNION ALL ")
    assert f"AND m.ano = ? AND m.mes = ? AND NOT {ES_DELEG} AND co.emp" in parte
    assert "m.obride AS obride" in parte
    assert "JOIN con co ON co.ide = m.obride " in parte
    assert "h.obride" not in parte and "h.ano" not in parte
    assert f"AND h.ano = ? AND h.mes = ? AND {ES_DELEG} AND co.emp" in deleg
    assert "h.obride AS obride" in deleg
    assert "JOIN con co ON co.ide = h.obride " in deleg
    assert "m.obride" not in deleg and "m.ano = ?" not in deleg
    assert mod._ES_DELEG == ES_DELEG


@pytest.mark.parametrize("solo_m", [True, False])
def test_f086_r3_cada_rama_con_los_filtros_de_hoy(solo_m):
    cli = ClienteSQL([], marca_delegacion=MARCA)
    cli.lineas_mensuales_del_periodo(1, 2026, 11, resides=[7, 5],
                                     solo_m=solo_m)
    [(sql, _)] = cli.llamadas
    assert sql == _union(_rama_mensual(PARTE, solo_m, 2),
                         _rama_mensual(DELEG, solo_m, 2))
    for rama in sql.split(" UNION ALL "):
        assert ("a.cod LIKE 'M%'" in rama) is solo_m
        assert "AND h.reside IN (?,?)" in rama


def test_f086_r4_parametros_por_rama_en_el_orden_de_sus_marcadores():
    cli = ClienteSQL([], marca_delegacion=MARCA)
    cli.lineas_mensuales_del_periodo("2", "2026", "10", resides=["9", 4, None])
    [(sql, params)] = cli.llamadas
    assert params == [*_rama_params(2, 2026, 10, [4, 9]),
                      *_rama_params(2, 2026, 10, [4, 9])]
    assert all(type(p) is int for p in params if not isinstance(p, str))
    assert sql.count("?") == len(params) == 16


def test_f086_r5_un_order_by_ide_al_final_y_union_all():
    cli = ClienteSQL([], marca_delegacion=MARCA)
    cli.lineas_mensuales_del_periodo(1, 2026, 11)
    [(sql, params)] = cli.llamadas
    assert sql.endswith(" ORDER BY ide") and sql.count("ORDER BY") == 1
    assert " UNION " not in sql.replace(" UNION ALL ", "")
    assert sql == _union(_rama_mensual(PARTE), _rama_mensual(DELEG))
    assert params == _rama_params(1, 2026, 11) * 2


def test_f086_r6_un_trozo_lleno_y_el_siguiente():
    cli = ClienteSQL([], marca_delegacion=MARCA)
    cli.lineas_mensuales_del_periodo(1, 2026, 11, resides=range(1, 502))
    (sql1, p1), (sql2, p2) = cli.llamadas
    assert len(p1) == sql1.count("?") == 1012
    assert p1 == [*_rama_params(1, 2026, 11, range(1, 501))] * 2
    assert sql1 == _union(_rama_mensual(PARTE, n_res=500),
                          _rama_mensual(DELEG, n_res=500))
    assert p2 == _rama_params(1, 2026, 11, [501]) * 2
    assert sql2 == _union(_rama_mensual(PARTE, n_res=1),
                          _rama_mensual(DELEG, n_res=1))


@pytest.mark.parametrize("resides", [[], [None, 0]])
def test_f086_r6_sin_ningun_recurso_no_lee(resides):
    cli = ClienteSQL([{"ide": 1}], marca_delegacion=MARCA)
    assert cli.lineas_mensuales_del_periodo(1, 2026, 11, resides) == []
    assert cli.llamadas == []


def test_f086_r6_quinientos_recursos_una_lectura():
    cli = ClienteSQL([], marca_delegacion=MARCA)
    cli.lineas_mensuales_del_periodo(1, 2026, 11, resides=range(1, 501))
    [(sql, params)] = cli.llamadas
    assert len(params) == sql.count("?") == 1012


# ------------------------- R13: el oráculo ----------------------------- #

def _lite(sql: str) -> str:
    """El dialecto de SQL Server a SQLite, igual para los dos SQL."""
    return sql.replace("ISNULL(", "IFNULL(").replace("? + CAST(", "? || CAST(")


#: obras 100-103 y 999 no existe; partes tip 35 (17 de otro tip). Casos de
#: design §7: 10 normal con líneas de otro mes y de otras obras (una de otra
#: empresa, que cuenta por la obra del parte); 11 de delegación por la marca, con líneas de otro mes, de otra empresa, de una
#: obra inexistente y con `ano` nulo; 12 renombrado (por su `synckey`); 13
#: `synckey` de otro año; 14 normal con `ano` del parte nulo; 15 de
#: delegación por la marca con `ano` del parte nulo; 16 `res` y `synckey`
#: nulos; 17 otro `tip`; 18 parte de recurso; 19 `reside` nulo; 20 de otra
#: empresa.
TABLAS = """
CREATE TABLE con (ide INT, emp INT, tip INT, est INT, cod TEXT, res TEXT);
CREATE TABLE hmo (ide INT, obride INT, reside INT, ano INT, mes INT,
                  synckey TEXT);
CREATE TABLE hmores (ide INT, hmoide INT, reside INT, obride INT, paride INT,
                     horide INT, can REAL, fec INT, ano INT, mes INT,
                     synckey TEXT, tex TEXT);
CREATE TABLE auxhor (ide INT, cod TEXT);
CREATE TABLE obrparpar (ide INT, cod TEXT, res TEXT);
INSERT INTO auxhor VALUES (1, 'MDEL'), (2, 'HN');
INSERT INTO obrparpar VALUES (3, 'CP.7', 'DELEG');
INSERT INTO con VALUES
 (100, 1, 0, 0, '0694', NULL), (101, 1, 0, 0, 'GG', NULL),
 (102, 2, 0, 0, '0900', NULL), (103, 1, 0, 0, '0404', NULL),
 (10, 1, 35, 1, 'PT26/1', 'Parte noviembre'),
 (11, 1, 35, 1, 'PT26/2', 'Parte GG (coste delegacion)'),
 (12, 1, 35, 2, 'PT26/3', 'Parte GG 2026'),
 (13, 1, 35, 1, 'PT25/4', 'Parte GG 2025'),
 (14, 1, 35, 1, 'PT26/5', 'Sin ano'),
 (15, 1, 35, 1, 'PT26/6', 'COSTE DELEGACION sin ano'),
 (16, 1, 35, 1, 'PT26/7', NULL), (17, 1, 36, 1, 'PT26/8', 'Otro tip'),
 (18, 1, 35, 1, 'PT26/9', 'De recurso'), (19, 1, 35, 1, 'PT26/10', 'Nulo'),
 (20, 2, 35, 1, 'PT26/11', 'Otra empresa');
INSERT INTO hmo VALUES
 (10, 100, 0, 2026, 11, NULL), (11, 101, 0, 2026, 12, NULL),
 (12, 101, NULL, 2026, 12, 'porcentajes:delegacion:2026'),
 (13, 101, 0, 2025, 12, 'porcentajes:delegacion:2026'),
 (14, 100, 0, NULL, 11, NULL), (15, 101, 0, NULL, 12, NULL),
 (16, 103, 0, 2026, 11, NULL), (17, 100, 0, 2026, 11, NULL),
 (18, 100, 5, 2026, 11, NULL), (19, 100, NULL, 2026, 11, NULL),
 (20, 102, 0, 2026, 11, NULL);
INSERT INTO hmores VALUES
 (1, 10, 5, 100, 3, 1, 0.2, 20261130, 2026, 11, 'porcentajes:1', 'a'),
 (2, 10, 5, 100, 0, 2, 0.1, 20261031, 2026, 10, 'porcentajes:vin:1:5', 'v'),
 (3, 10, 6, 100, 0, 1, 0, 20261130, 2026, 11, NULL, NULL),
 (4, 10, 6, 100, 0, 1, NULL, 20261130, 2026, 11, NULL, NULL),
 (22, 10, 7, 103, 0, 1, 0.3, 20261130, 2026, 11, NULL, NULL),
 (23, 10, 7, 102, 0, 2, 0.3, 20261130, 2026, 11, 'porcentajes:vin:9:7', NULL),
 (5, 11, 5, 100, 3, 1, 0.3, 20261130, 2026, 11, NULL, 'deleg'),
 (6, 11, 5, 102, 0, 1, 0.3, 20261130, 2026, 11, 'porcentajes:vin:9:5', NULL),
 (7, 11, 5, 100, 0, 1, 0.3, 20261031, 2026, 10, NULL, NULL),
 (8, 11, 6, 103, 0, 2, 0.4, 20261130, 2026, 11, 'porcentajes:vin:2:6', 't'),
 (9, 11, 6, 100, 0, 1, 0.4, 20261130, NULL, 11, NULL, NULL),
 (10, 11, 7, 100, 0, 1, 0.5, 20261231, 2026, 12, NULL, NULL),
 (21, 11, 7, 999, 0, 1, 0.5, 20261130, 2026, 11, NULL, NULL),
 (11, 12, 7, 100, 0, 1, 0.4, 20261130, 2026, 11, 'porcentajes:vin:3:7',
  NULL),
 (12, 13, 8, 100, 0, 1, 0.4, 20261130, 2026, 11, NULL, NULL),
 (13, 14, 8, 100, 0, 1, 0.4, 20261130, 2026, 11, NULL, NULL),
 (14, 15, 8, 103, 0, 1, 0.6, 20261130, 2026, 11, 'porcentajes:vin:4:8',
  NULL),
 (20, 16, 8, 103, 0, 2, 0.7, 20261130, 2026, 11, NULL, NULL),
 (15, 17, 5, 100, 0, 1, 0.5, 20261130, 2026, 11, 'porcentajes:vin:5:5',
  NULL),
 (16, 18, 5, 100, 0, 1, 0.5, 20261130, 2026, 11, 'porcentajes:vin:6:5',
  NULL),
 (17, 19, 6, 100, 0, 1, 0.5, 20261130, 2026, 11, 'porcentajes:vin:7:6',
  NULL),
 (18, 20, 6, 102, 0, 1, 0.5, 20261130, 2026, 11, 'porcentajes:vin:8:6',
  NULL);
"""


@pytest.fixture
def db():
    con = sqlite3.connect(":memory:")
    con.executescript(TABLAS)
    yield con
    con.close()


class ClienteLite(ClienteSQL):
    """El cliente real con `_read` contra el SQLite: anota y devuelve las
    filas con los nombres de columna en minúscula, como `_read`."""

    def __init__(self, db, **kw) -> None:
        super().__init__(marca_delegacion=MARCA, **kw)
        self.db = db

    def _read(self, sql, params):
        self.llamadas.append((sql, list(params)))
        return _ejecutar(self.db, sql, params)


def _ejecutar(db, sql, params) -> list[dict]:
    cur = db.execute(_lite(sql), list(params))
    cols = [c[0].lower() for c in cur.description]
    return [dict(zip(cols, fila)) for fila in cur.fetchall()]


def _filas(db, sentencias) -> list[dict]:
    return [f for sql, p in sentencias for f in _ejecutar(db, sql, p)]


PERIODOS = [(1, 2026, 11), (1, 2026, 10), (1, 2026, 12), (1, 2025, 12),
            (2, 2026, 11), (1, 2026, 9)]
RECURSOS = [None, [5, 6, 7, 8], [6], list(range(1, 600)), []]


@pytest.mark.parametrize("solo_m", [True, False])
@pytest.mark.parametrize("resides", RECURSOS)
@pytest.mark.parametrize("empresa,ano,mes", PERIODOS)
def test_f086_r13_mensuales_mismas_filas_que_f053(db, empresa, ano, mes,
                                                  resides, solo_m):
    esperadas = _filas(db, _f053_mensuales(empresa, ano, mes, resides,
                                           solo_m))
    cli = ClienteLite(db)
    lineas = cli.lineas_mensuales_del_periodo(empresa, ano, mes, resides,
                                              solo_m)
    leidas = _filas(db, cli.llamadas)
    assert leidas == esperadas
    assert lineas == [cli._linea_mensual(f) for f in esperadas]


@pytest.mark.parametrize("empresa,ano,mes", PERIODOS)
def test_f086_r13_vinculados_mismas_filas_que_f053(db, empresa, ano, mes):
    esperadas = _filas(db, _f053_vinculados(empresa, ano, mes, VIN))
    cli = ClienteLite(db)
    lineas = cli.lineas_por_synckey_del_periodo(empresa, ano, mes, VIN)
    assert _filas(db, cli.llamadas) == esperadas
    assert [(l.hmores_ide, l.recurso_ide, l.synckey, l.tex)
            for l in lineas] == [
        (f["ide"], f["reside"], f["synckey"], f["tex"]) for f in esperadas]


def test_f086_r13_el_juego_de_casos_distingue(db):
    """El juego no es trivial: noviembre trae líneas de las dos ramas, y
    leer la rama del parte por el periodo de la línea, o no filtrar la
    empresa de la obra de la línea, cambiaría las filas."""
    filas = _filas(db, _f053_mensuales(1, 2026, 11, None, False))
    assert [(f["ide"], f["obride"], f["parte_ide"]) for f in filas] == [
        (1, 100, 10), (2, 100, 10), (5, 100, 11), (8, 103, 11),
        (11, 100, 12), (14, 103, 15), (17, 100, 19), (20, 103, 16),
        (22, 100, 10), (23, 100, 10)]
    otros = {p: [(f["ide"], f["obride"]) for f in _filas(
        db, _f053_mensuales(*p, None, False))]
        for p in ((1, 2026, 10), (1, 2026, 12), (1, 2025, 12), (2, 2026, 11))}
    assert otros == {(1, 2026, 10): [(7, 100)], (1, 2026, 12): [(10, 100)],
                     (1, 2025, 12): [(12, 101)],
                     (2, 2026, 11): [(6, 102), (18, 102)]}
    vin = _filas(db, _f053_vinculados(1, 2026, 11, VIN))
    assert [f["ide"] for f in vin] == [2, 8, 11, 14, 17, 23]


def test_f086_r7_la_linea_de_delegacion_con_su_obra_y_su_parte(db):
    cli = ClienteLite(db)
    lineas = {l.hmores_ide: l
              for l in cli.lineas_mensuales_del_periodo(1, 2026, 11)}
    l5, l1 = lineas[5], lineas[1]
    assert isinstance(l5, LineaMensualSigrid)
    assert (l5.obra_ide, l5.obra_cod, l5.parte_ide, l5.parte_cod) == (
        100, "0694", 11, "PT26/2")
    assert (l5.partida_cod, l5.tex) == ("CP.7", "deleg")
    assert (lineas[11].obra_ide, lineas[11].parte_cod) == (100, "PT26/3")
    assert lineas[11].en_registro is False
    assert (l1.obra_ide, l1.parte_ide, l1.en_registro) == (100, 10, True)
    assert (lineas[22].obra_ide, lineas[22].obra_cod) == (100, "0694")


# -------------------------------- R8 ----------------------------------- #

def test_f086_r8_vinculados_en_dos_ramas_una_lectura():
    cli = ClienteSQL([{"ide": 70, "reside": 9, "tex": None,
                       "synckey": "porcentajes:vin:1:9"}],
                     marca_delegacion=MARCA)
    (l,) = cli.lineas_por_synckey_del_periodo("1", "2026", "11", VIN)
    [(sql, params)] = cli.llamadas
    assert sql == _union(_rama_vinculados(PARTE), _rama_vinculados(DELEG))
    assert params == _rama_params(1, 2026, 11, [f"{VIN}%"]) * 2
    assert all(type(p) is int for p in params if not isinstance(p, str))
    assert sql.count("?") == len(params) == 14
    assert "CASE" not in sql
    assert (l.hmores_ide, l.recurso_ide, l.synckey) == (
        70, 9, "porcentajes:vin:1:9")


# -------------------------------- R9 ----------------------------------- #

MENSUALES_HOY = (
    "SELECT h.ide AS ide, h.reside AS reside, m.obride AS obride, "
    "co.cod AS obra_cod, m.ide AS parte_ide, c.cod AS parte_cod, "
    "c.est AS parte_est, a.cod AS hora, h.can AS can, h.fec AS fec, "
    "h.paride AS paride, p.cod AS par_cod, p.res AS par_res, "
    "h.synckey AS synckey, CAST(h.tex AS NVARCHAR(400)) AS tex "
    "FROM hmores h JOIN hmo m ON m.ide = h.hmoide JOIN con c ON c.ide = m.ide "
    "JOIN con co ON co.ide = m.obride JOIN auxhor a ON a.ide = h.horide "
    "LEFT JOIN obrparpar p ON p.ide = h.paride "
    "WHERE c.tip = ? AND ISNULL(m.reside, 0) = 0 AND m.ano = ? AND m.mes = ? "
    "AND co.emp = ? AND ISNULL(h.can, 0) <> 0")
VINCULADOS_HOY = (
    "SELECT h.ide AS ide, h.reside AS reside, h.synckey AS synckey, "
    "CAST(h.tex AS NVARCHAR(400)) AS tex "
    "FROM hmores h JOIN hmo m ON m.ide = h.hmoide JOIN con c ON c.ide = m.ide "
    "JOIN con co ON co.ide = m.obride "
    "WHERE c.tip = ? AND ISNULL(m.reside, 0) = 0 AND m.ano = ? AND m.mes = ? "
    "AND co.emp = ? AND h.synckey LIKE ? ORDER BY h.ide")


@pytest.mark.parametrize("marca", [None, "", "   "])
def test_f086_r9_sin_marca_el_sql_de_siempre(marca):
    cli = ClienteSQL([], marca_delegacion=marca)
    cli.lineas_mensuales_del_periodo(1, 2026, 11, resides=[6, 5])
    cli.lineas_mensuales_del_periodo(2, 2026, 10, solo_m=False)
    cli.lineas_por_synckey_del_periodo(1, 2026, 11, VIN)
    assert cli.llamadas == [
        (MENSUALES_HOY + " AND a.cod LIKE 'M%' AND h.reside IN (?,?) "
         "ORDER BY h.ide", [TIP, 2026, 11, 1, 5, 6]),
        (MENSUALES_HOY + " ORDER BY h.ide", [TIP, 2026, 10, 2]),
        (VINCULADOS_HOY, [TIP, 2026, 11, 1, f"{VIN}%"])]


# -------------------------------- R10 ---------------------------------- #

class _Respuesta:
    status_code = 200

    def __init__(self, cuerpo):
        self._c, self.text = cuerpo, str(cuerpo)

    def json(self):
        return self._c


@pytest.mark.parametrize("lee", [
    lambda c: c.lineas_mensuales_del_periodo(1, 2026, 11),
    lambda c: c.lineas_mensuales_del_periodo(1, 2026, 11, resides=[5]),
    lambda c: c.lineas_por_synckey_del_periodo(1, 2026, 11, VIN)])
def test_f086_r10_truncated_sube_sin_filas(monkeypatch, lee):
    llamadas = []

    def post(*a, **k):
        llamadas.append(k["json"]["sql"])
        return _Respuesta({"ok": True, "columns": ["ide"], "rows": [[1]],
                           "truncated": True})

    monkeypatch.setattr(mod.httpx, "post", post)
    cli = SigridWriteClient(base_url="http://sigrid.invalid",
                            function_key="x", database="ruesma",
                            marca_delegacion=MARCA)
    with pytest.raises(RuntimeError, match="truncada"):
        lee(cli)
    assert len(llamadas) == 1


# -------------------------------- R11 ---------------------------------- #

def test_f086_r11_cada_lectura_con_su_nombre():
    cli = ClienteSQL([], marca_delegacion=MARCA)
    with medir_lecturas() as m:
        cli.lineas_mensuales_del_periodo(1, 2026, 11, resides=range(1, 502))
        cli.lineas_mensuales_del_periodo(1, 2026, 11)
        cli.lineas_por_synckey_del_periodo(1, 2026, 11, VIN)
    assert [l.nombre for l in m.lecturas] == [
        "lineas_mensuales_del_periodo"] * 3 + [
        "lineas_por_synckey_del_periodo"]
    assert [l.filas for l in m.lecturas] == [0, 0, 0, 0]


# -------------------------------- R12 ---------------------------------- #

def test_f086_r12_lo_que_no_cambia():
    assert mod._ES_DELEG == ES_DELEG
    assert not hasattr(mod, "_PERIODO_DELEG")
    cli = ClienteSQL([], marca_delegacion=MARCA)
    assert cli._params_deleg() == D
    firma = inspect.signature(SigridWriteClient.lineas_mensuales_del_periodo)
    assert str(firma) == (
        "(self, empresa: 'int', ano: 'int', mes: 'int', "
        "resides: 'Iterable[int | None] | None' = None, "
        "solo_m: 'bool' = True) -> 'list[LineaMensualSigrid]'")
    firma = inspect.signature(SigridWriteClient.lineas_por_synckey_del_periodo)
    assert str(firma) == (
        "(self, empresa: 'int', ano: 'int', mes: 'int', prefijo: 'str') "
        "-> 'list[LineaVinculadoSigrid]'")
