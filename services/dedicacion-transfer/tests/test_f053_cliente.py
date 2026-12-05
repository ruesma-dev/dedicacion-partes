# tests/test_f053_cliente.py
"""F-053 · Cliente de Sigrid de los delegados (design §6).

R1 (tipo en `horas_de_recursos`), R9 (partes de delegación en UNA lectura,
`truncated` es error), R12 (`caa_cod` en `validar_partidas`), R20
(`obride`/`ano`/`mes` de las líneas del parte), R23 (líneas mensuales del
parte de delegación por el mes y la obra de la línea) y R5-R7 (el alta del
parte de delegación, condicional y en un lote). Todo parametrizado; alias
exactos.

Sin red ni BBDD: `_read` sustituido por un doble que anota SQL y
parámetros, o `httpx.post` por una sigrid-api emulada (el `truncated`). Los
`ide` son inventados.
"""
from __future__ import annotations

import re

import pytest
from domain.models.registro_models import ObraEntrada, ParteSigrid
from infrastructure.sigrid import sigrid_write_client as mod
from infrastructure.sigrid.sigrid_write_client import SigridWriteClient

TIP, EST = 35, 1
MARCA = "COSTE DELEGACI"
#: F-053 (R23, D2 bis): «es el parte de delegación» en SQL, por la marca o
#: por la `synckey` del alta de su año, y sus dos parámetros.
ES_DELEG = ("(ISNULL(c.res, '') LIKE ? OR ISNULL(m.synckey, '') = "
            "? + CAST(m.ano AS VARCHAR(4)))")
D = ["%COSTE DELEGACI%", "porcentajes:delegacion:"]


class ClienteSQL(SigridWriteClient):
    """El cliente real con `_read` y `escribir` sustituidos."""

    def __init__(self, filas: list[dict] | None = None, **kw) -> None:
        super().__init__(base_url="http://sigrid.invalid", function_key="x",
                         database="ruesma", tip_parte=TIP, est_parte=EST,
                         **kw)
        self.filas = list(filas or [])
        self.llamadas: list[tuple[str, list]] = []

    def _read(self, sql, params):
        self.llamadas.append((sql, list(params)))
        return list(self.filas)


def _marcas(sql: str) -> int:
    return sql.count("?")


# ------------------------------- R1 -------------------------------- #

def test_f053_r1_horas_traen_el_tipo_del_recurso_en_la_misma_lectura():
    cli = ClienteSQL([
        {"reside": 5, "horide": 1, "cod": "MDEL", "res": "DELEGADO ZONA",
         "pre": 100.0, "caacod": None, "defecto": 1, "tipocod": " 99 "},
        {"reside": 6, "horide": 2, "cod": "MENC", "res": "ENCARGADO",
         "pre": 50.0, "caacod": None, "defecto": 1, "tipocod": None}])
    horas = cli.horas_de_recursos([5, 6])
    assert len(cli.llamadas) == 1
    sql, params = cli.llamadas[0]
    assert "LEFT JOIN auxrestip t ON t.ide = res.restipide" in sql
    assert "t.cod AS tipocod" in sql
    assert params == [5, 6] and _marcas(sql) == 2
    assert horas[5][0].tipo_cod == "99"
    assert horas[6][0].tipo_cod is None


def test_f053_r1_tipo_numerico_se_lee_como_texto():
    cli = ClienteSQL([{"reside": 5, "horide": 1, "cod": "MDEL", "res": None,
                       "pre": 1.0, "caacod": None, "defecto": 1,
                       "tipocod": 99}])
    assert cli.horas_de_recursos([5])[5][0].tipo_cod == "99"


# ------------------------------- R22 -------------------------------- #

def test_f053_r22_partes_del_periodo_traen_la_descripcion():
    cli = ClienteSQL([{"ide": 9, "cod": "PT26/00109", "est": 1,
                       "res": "Parte (COSTE DELEGACION)"}])
    (p,) = cli.partes_del_periodo(496687, 2026, 12)
    assert "con.res AS res" in cli.llamadas[0][0]
    assert p == ParteSigrid(9, "PT26/00109", 1, "Parte (COSTE DELEGACION)")


def test_f053_r22_partes_de_periodos_traen_la_descripcion():
    cli = ClienteSQL([{"ide": 9, "cod": "PT26/00109", "est": 1,
                       "res": "Parte (COSTE DELEGACION)", "obride": 4,
                       "ano": 2026, "mes": 12}])
    out = cli.partes_de_periodos([4], [(2026, 12)])
    assert "con.res AS res" in cli.llamadas[0][0]
    assert out[(4, 2026, 12)][0].res == "Parte (COSTE DELEGACION)"


# ------------------------------- R9 -------------------------------- #

FILAS_GG = [
    {"ide": 11, "cod": "PT27/00003", "est": 1, "res": "Parte X",
     "obride": 4, "ano": 2027},
    {"ide": 9, "cod": "PT26/00109", "est": 1,
     "res": "Parte GASTOS GENERALES (COSTE DELEGACION)", "obride": 4,
     "ano": 2026},
    {"ide": 8, "cod": "PT26/00037", "est": 3, "res": None, "obride": 4,
     "ano": 2026},
]


def test_f053_r9_partes_de_delegacion_una_lectura_parametrizada():
    cli = ClienteSQL(FILAS_GG)
    out = cli.partes_de_delegacion([(4, 2026), (4, 2027), (5, 2026),
                                    (4, 2026)])
    assert len(cli.llamadas) == 1
    sql, params = cli.llamadas[0]
    assert re.search(r"hmo\.obride IN \(\?,\?\)", sql)
    assert re.search(r"hmo\.ano IN \(\?,\?\)", sql)
    assert "ISNULL(hmo.reside, 0) = 0" in sql and "con.tip = ?" in sql
    for alias in ("hmo.ide AS ide", "con.cod AS cod", "con.est AS est",
                  "con.res AS res", "hmo.obride AS obride",
                  "hmo.ano AS ano"):
        assert alias in sql
    # Sin filtro por mes ni por la marca: la marca se mira en Python.
    assert "hmo.mes" not in sql.split("WHERE")[1] and "LIKE" not in sql
    assert params == [4, 5, 2026, 2027, TIP] and _marcas(sql) == 5
    assert sorted(out) == [(4, 2026), (4, 2027), (5, 2026)]
    assert [p.ide for p in out[(4, 2026)]] == [9, 8]
    assert out[(4, 2026)][0].res.endswith("(COSTE DELEGACION)")
    assert [p.cod for p in out[(4, 2027)]] == ["PT27/00003"]
    assert out[(5, 2026)] == []


def test_f053_r9_sin_pares_no_lee():
    cli = ClienteSQL(FILAS_GG)
    assert cli.partes_de_delegacion([]) == {}
    assert cli.llamadas == []


class _Respuesta:
    status_code = 200

    def __init__(self, cuerpo):
        self._c, self.text = cuerpo, str(cuerpo)

    def json(self):
        return self._c


def test_f053_r9_truncated_es_error(monkeypatch):
    monkeypatch.setattr(mod.httpx, "post", lambda *a, **k: _Respuesta({
        "ok": True, "columns": ["ide"], "rows": [[1]], "truncated": True}))
    cli = SigridWriteClient(base_url="http://sigrid.invalid",
                            function_key="x", database="ruesma")
    with pytest.raises(RuntimeError, match="truncada"):
        cli.partes_de_delegacion([(4, 2026)])


# ------------------------------- R12 -------------------------------- #

def test_f053_r12_validar_partidas_trae_el_codigo_de_su_cuenta():
    cli = ClienteSQL([
        {"ide": 1, "obride": 7, "cod": "03.07", "res": "DELEG",
         "tipdes": 0, "hoja": 1, "caacod": " 0699.CP0007 "},
        {"ide": 2, "obride": 7, "cod": "CP.7", "res": "DELEG",
         "tipdes": 0, "hoja": 1, "caacod": None}])
    out = cli.validar_partidas([1, 2])
    sql = cli.llamadas[0][0]
    # La cuenta, en la misma fila (`con.ide` es único): sin JOIN que pueda
    # duplicar la partida.
    assert ("(SELECT pc.cod FROM con pc WHERE pc.ide = p.caaide AND "
            "ISNULL(p.caaide,0) <> 0) AS caacod FROM obrparpar p WHERE "
            "p.ide IN (?,?)") in sql
    assert out[1].caa_cod == "0699.CP0007"
    assert out[2].caa_cod is None


# ------------------------------- R20 -------------------------------- #

FILA_LINEA = {"ide": 40, "hmoide": 9, "pos": 64, "reside": 5, "fec": 20261130,
              "horide": 1, "paride": 3, "hora": "MDEL", "can": 0.2,
              "tot": 20.0, "synckey": None, "obride": 7, "ano": 2026,
              "mes": 11}


@pytest.mark.parametrize("metodo,args", [
    ("lineas_del_parte", (9, [5])),
    ("lineas_de_partes", ([9], [5])),
])
def test_f053_r20_lineas_traen_obra_y_periodo_de_la_linea(metodo, args):
    cli = ClienteSQL([FILA_LINEA])
    out = getattr(cli, metodo)(*args)
    ls = out[0] if isinstance(out, list) else out[9][0]
    sql = cli.llamadas[0][0]
    for alias in ("hmores.obride AS obride", "hmores.ano AS ano",
                  "hmores.mes AS mes"):
        assert alias in sql
    assert (ls.obride, ls.ano, ls.mes) == (7, 2026, 11)


# ------------------------------- R23 -------------------------------- #

FILA_MENSUAL = {"ide": 40, "reside": 5, "obride": 7, "obra_cod": "0694",
                "parte_ide": 9, "parte_cod": "PT26/00109", "parte_est": 1,
                "hora": "MDEL", "can": 0.2, "fec": 20261130, "paride": 3,
                "par_cod": "CP.7", "par_res": "DELEG", "synckey": None,
                "tex": "NOVIEMBRE"}


def test_f053_r23_sin_marca_la_consulta_de_siempre():
    antes = ClienteSQL([FILA_MENSUAL])
    antes.lineas_mensuales_del_periodo(1, 2026, 11, resides=[5])
    sql, params = antes.llamadas[0]
    assert "m.ano = ?" in sql and "LIKE ?" not in sql
    assert params == [TIP, 2026, 11, 1, 5]


def test_f053_r23_el_parte_de_delegacion_por_el_mes_y_la_obra_de_la_linea():
    cli = ClienteSQL([FILA_MENSUAL], marca_delegacion=MARCA)
    (l,) = cli.lineas_mensuales_del_periodo(1, 2026, 11, resides=[5])
    sql, params = cli.llamadas[0]
    # La obra: la de la línea en el parte de delegación; si no, la del parte.
    # El parte, por la marca o por la `synckey` del alta (D2 bis).
    # F-086 (D1): en dos ramas con `UNION ALL`.
    parte, deleg = sql.removesuffix(" ORDER BY ide").split(" UNION ALL ")
    assert "JOIN con co ON co.ide = m.obride " in parte
    assert f"m.ano = ? AND m.mes = ? AND NOT {ES_DELEG}" in parte
    assert "JOIN con co ON co.ide = h.obride " in deleg
    assert f"h.ano = ? AND h.mes = ? AND {ES_DELEG}" in deleg
    assert "m.ano = ? AND m.mes = ? AND co.emp" not in sql
    assert params == [TIP, 2026, 11, *D, 1, 5, TIP, 2026, 11, *D, 1, 5]
    assert _marcas(sql) == len(params)
    assert (l.obra_ide, l.obra_cod, l.parte_cod) == (7, "0694", "PT26/00109")


def test_f053_r23_con_marca_sin_recursos_tambien():
    cli = ClienteSQL([], marca_delegacion=MARCA)
    cli.lineas_mensuales_del_periodo(1, 2026, 11, solo_m=False)
    sql, params = cli.llamadas[0]
    assert _marcas(sql) == len(params) == 12
    assert "a.cod LIKE 'M%'" not in sql


def test_f053_r23_vinculados_registrados_sin_marca_la_consulta_de_siempre():
    cli = ClienteSQL([])
    cli.lineas_por_synckey_del_periodo(1, 2026, 11, "porcentajes:vin:")
    sql, params = cli.llamadas[0]
    assert "m.ano = ? AND m.mes = ?" in sql and "c.res" not in sql
    assert params == [TIP, 2026, 11, 1, "porcentajes:vin:%"]


def test_f053_r23_vinculados_registrados_por_el_mes_de_la_linea():
    """Review B3: los vinculados de un delegado viven en el parte de
    delegación (mes 12): se leen por `h.ano/h.mes` en los partes con la
    marca, como `lineas_mensuales_del_periodo`; los demás, por el parte."""
    cli = ClienteSQL([{"ide": 70, "reside": 9, "tex": None,
                       "synckey": "porcentajes:vin:1:9"}],
                     marca_delegacion=MARCA)
    (l,) = cli.lineas_por_synckey_del_periodo(1, 2026, 11,
                                               "porcentajes:vin:")
    sql, params = cli.llamadas[0]
    # F-086 (D1): en dos ramas con `UNION ALL`.
    parte, deleg = sql.removesuffix(" ORDER BY ide").split(" UNION ALL ")
    assert f"m.ano = ? AND m.mes = ? AND NOT {ES_DELEG}" in parte
    assert "JOIN con co ON co.ide = m.obride " in parte
    assert f"h.ano = ? AND h.mes = ? AND {ES_DELEG}" in deleg
    assert "JOIN con co ON co.ide = h.obride " in deleg
    assert params == [TIP, 2026, 11, *D, 1, "porcentajes:vin:%",
                      TIP, 2026, 11, *D, 1, "porcentajes:vin:%"]
    assert _marcas(sql) == len(params)
    assert (l.hmores_ide, l.recurso_ide, l.synckey) == (
        70, 9, "porcentajes:vin:1:9")


# ----------------------------- R5, R6, R7 ----------------------------- #

def _obra_gg() -> ObraEntrada:
    o = ObraEntrada(ide=496687, codigo="GG", nombre="GENERALES", empresa=1)
    o.cenide = 496414
    return o


def _alta(**kw):
    cli = ClienteSQL()
    datos = {"obra": _obra_gg(), "ano": 2027, "cod": "PT27/00012",
             "desc": "Parte GASTOS GENERALES (COSTE DELEGACION)",
             "marca": MARCA, "synckey": "porcentajes:delegacion:2027"}
    datos.update(kw)
    return cli.stmts_crear_parte_delegacion(**datos)


def test_f053_r5_alta_con_y_hmo_como_el_parte_de_administracion():
    con, hmo = _alta()
    assert con["sql"].startswith(
        "INSERT INTO con (ide, emp, tip, est, cod, res, fec) "
        "SELECT x.n, ?, ?, ?, ?, ?, ? FROM (SELECT ISNULL(MAX(ide),0)+1 AS n "
        "FROM con WITH (UPDLOCK, HOLDLOCK)) x ")
    assert con["parameters"][:6] == [
        1, TIP, EST, "PT27/00012",
        "Parte GASTOS GENERALES (COSTE DELEGACION)", 20271231]
    assert hmo["sql"] == (
        "INSERT INTO hmo (ide, cenide, obride, ano, mes, reside, cenmul, "
        "synckey) SELECT ide, ?, ?, ?, ?, 0, 0, ? FROM con "
        "WHERE cod = ? AND tip = ? AND emp = ? "
        "AND NOT EXISTS (SELECT 1 FROM hmo h WHERE h.ide = con.ide)")
    assert hmo["parameters"] == [496414, 496687, 2027, 12,
                                 "porcentajes:delegacion:2027",
                                 "PT27/00012", TIP, 1]
    assert _marcas(hmo["sql"]) == len(hmo["parameters"])
    # Ni `ico` ni ninguna otra columna de la cabecera.
    assert "ico" not in con["sql"]


def test_f053_r6_alta_condicional_con_bloqueo_por_codigo_marca_y_synckey():
    con, _ = _alta()
    sql = con["sql"]
    assert ("WHERE NOT EXISTS (SELECT 1 FROM con c WITH (UPDLOCK, HOLDLOCK) "
            "WHERE c.cod = ? AND c.emp = ? AND c.tip = ?) ") in sql
    assert ("AND NOT EXISTS (SELECT 1 FROM hmo h WITH (UPDLOCK, HOLDLOCK) "
            "JOIN con r WITH (UPDLOCK, HOLDLOCK) ON r.ide = h.ide "
            "WHERE h.obride = ? AND h.ano = ? AND ISNULL(h.reside, 0) = 0 "
            "AND r.tip = ? AND r.emp = ? "
            "AND (ISNULL(r.res, '') LIKE ? OR ISNULL(h.synckey, '') = ?))"
            ) in sql
    # Ni el mes ni el estado: un parte de delegación en cualquier mes y
    # estado ya impide el alta.
    assert "h.mes" not in sql and "r.est" not in sql
    assert con["parameters"][6:] == [
        "PT27/00012", 1, TIP, 496687, 2027, TIP, 1, f"%{MARCA}%",
        "porcentajes:delegacion:2027"]
    assert _marcas(sql) == len(con["parameters"])


def test_f053_r7_la_descripcion_del_alta_se_recorta_como_la_de_partes():
    # Review B5: la configuración exige la marca en los primeros 128
    # caracteres, así que el recorte nunca se la lleva.
    con, _ = _alta(desc="Parte GG (COSTE DELEGACION) " + "X" * 200)
    assert len(con["parameters"][4]) == 128
    assert MARCA in con["parameters"][4]


def test_f053_r7_el_recorte_del_alta_es_el_de_la_regla_de_arranque(
        monkeypatch):
    """Review O8: el alta corta con `delegacion.LARGO_RES_PARTE`, la misma
    constante con la que `config_incompleta` exige la marca: si cambia una,
    cambia la otra."""
    from application.services import delegacion
    monkeypatch.setattr(delegacion, "LARGO_RES_PARTE", 40)
    con, _ = _alta(desc="Parte GG (COSTE DELEGACION) " + "X" * 200)
    assert len(con["parameters"][4]) == 40


def test_f053_r5_alta_sin_empresa_no_se_genera():
    o = _obra_gg()
    o.empresa = None
    with pytest.raises(ValueError, match="empresa"):
        _alta(obra=o)


def test_f053_r5_alta_sin_marca_no_se_genera():
    with pytest.raises(ValueError, match="marca"):
        _alta(marca=" ")


def test_f053_r6_stmts_crear_parte_de_partes_no_cambia():
    """`stmts_crear_parte` (copia de `partes`) sigue siendo la de siempre:
    lo vigila `test_f037_copias_partes.py`; aquí, que no lleva synckey."""
    st = ClienteSQL().stmts_crear_parte(obra=_obra_gg(), ano=2026, mes=12,
                                        cod="PT26/00500", desc="Parte GG")
    assert "synckey" not in st[1]["sql"]
