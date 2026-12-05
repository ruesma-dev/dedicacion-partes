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

import sqlite3

import pytest

from tests.test_f053_cliente import MARCA, ClienteSQL, D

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


# ------------------------- R13: el oráculo ----------------------------- #

def _lite(sql: str) -> str:
    """El dialecto de SQL Server a SQLite, igual para los dos SQL."""
    return sql.replace("ISNULL(", "IFNULL(").replace("? + CAST(", "? || CAST(")


#: obras 100-103 y 999 no existe; partes tip 35 (17 de otro tip). Casos de
#: design §7: 10 normal con línea de otro mes y de otra obra; 11 de
#: delegación por la marca, con líneas de otro mes, de otra empresa, de una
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
 (5, 11, 5, 100, 3, 1, 0.3, 20261130, 2026, 11, NULL, 'deleg'),
 (6, 11, 5, 102, 0, 1, 0.3, 20261130, 2026, 11, NULL, NULL),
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
        (22, 100, 10)]
    otros = {p: [(f["ide"], f["obride"]) for f in _filas(
        db, _f053_mensuales(*p, None, False))]
        for p in ((1, 2026, 10), (1, 2026, 12), (1, 2025, 12), (2, 2026, 11))}
    assert otros == {(1, 2026, 10): [(7, 100)], (1, 2026, 12): [(10, 100)],
                     (1, 2025, 12): [(12, 101)],
                     (2, 2026, 11): [(6, 102), (18, 102)]}
    vin = _filas(db, _f053_vinculados(1, 2026, 11, VIN))
    assert [f["ide"] for f in vin] == [2, 8, 11, 14, 17]
