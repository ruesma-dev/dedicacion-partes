# tests/test_f053_d2bis.py
"""F-053 · D2 bis (humano, 2026-12-05): el parte de delegación del año se
reconoce por la marca en su descripción **o** por la `hmo.synckey` que le
pone el alta del transfer (`porcentajes:delegacion:A`), aunque se haya
renombrado (R7).

Cubre: el creado por el transfer y renombrado se reconoce (sin alta en el
preflight; `ejecutar` escribe en él); el `PT26/00109` (marca, sin
`synckey`) se sigue reconociendo; uno por marca y otro por `synckey` del
mismo año son ambiguos; la `synckey` de otro año no cuenta. Y nadie más lo
elige (R22): ni los partes del periodo, ni el cierre de racha, ni la
lectura de las líneas mensuales (R23). Sin red ni BBDD; `ide` inventados.
"""
from __future__ import annotations

import prueba_escritura_porcentajes as script
from application.pipelines.poner_a_cero import PonerACero
from application.services import delegacion as dl
from domain.models.registro_models import ParteDestino, ParteSigrid

from tests.test_f053_cliente import ES_DELEG, FILA_MENSUAL, ClienteSQL, D
from tests.test_f053_pipeline import (
    DELEG26,
    EMP,
    GG,
    OBRA,
    OTRO,
    PGG11,
    REG,
    A,
    ClienteF053,
    SettingsF053,
    _deleg,
    _pl,
    _sin_parte_26,
    linea,
)
from tests.test_f053_script import _Cli

MARCA = "COSTE DELEGACI"
SK26 = "porcentajes:delegacion:2026"
#: El que creó el transfer en 2026, con la descripción cambiada a mano.
RENOMBRADO = ParteSigrid(990, "PT26/00990", REG, "Parte GG 2026", SK26)


def _parte(partes, ano=2026):
    return dl.parte_de_delegacion(partes, ano, marca=MARCA, est_registro=REG,
                                  obra_cod="GG")


# ------------------------------- reglas -------------------------------- #
def test_f053_d2bis_el_renombrado_se_reconoce_por_su_synckey():
    p = _parte([PGG11, RENOMBRADO])
    assert isinstance(p, ParteDestino)
    assert (p.existe, p.ide, p.cod) == (True, 990, "PT26/00990")


def test_f053_d2bis_el_109_se_sigue_reconociendo_por_la_marca():
    assert DELEG26.synckey is None
    p = _parte([PGG11, DELEG26])
    assert (p.existe, p.ide, p.cod) == (True, 109, "PT26/00109")


def test_f053_d2bis_uno_por_marca_y_otro_por_synckey_es_ambiguo():
    m = _parte([RENOMBRADO, DELEG26])
    assert m == dl.MOTIVO_PARTE_AMBIGUO.format(
        obra="GG", n=2, ano=2026, cods="PT26/00109, PT26/00990")


def test_f053_d2bis_la_synckey_de_otro_ano_no_cuenta():
    de_2026 = ParteSigrid(991, "PT27/00001", REG, "Parte GG", SK26)
    p = _parte([de_2026], ano=2027)
    assert (p.existe, p.ide) == (False, None)
    # Y para los partes del periodo de 2027 es un parte cualquiera.
    assert dl.sin_partes_de_delegacion([de_2026], MARCA, ano=2027) == [de_2026]
    assert not dl.es_de_delegacion(de_2026, MARCA, 2027)
    assert dl.es_de_delegacion(de_2026, MARCA, 2026)


def test_f053_d2bis_r22_el_renombrado_no_lo_elige_otra_linea():
    assert dl.sin_partes_de_delegacion([PGG11, RENOMBRADO], MARCA,
                                       ano=2026) == [PGG11]
    assert dl.solo_delegacion_en_registro([RENOMBRADO], MARCA, REG, ano=2026)
    assert not dl.solo_delegacion_en_registro([RENOMBRADO, PGG11], MARCA, REG,
                                              ano=2026)


# ------------------------------ pipeline ------------------------------- #
def _con_renombrado() -> dict:
    partes = _sin_parte_26()
    partes[990] = (496, 2026, 12, RENOMBRADO)
    return partes


def test_f053_d2bis_renombrado_sin_alta_y_ejecutar_escribe_en_el():
    """Review B2: antes, el preflight anunciaba un alta cada vez, el alta no
    insertaba (su condición ve la `synckey`) y `ejecutar` fallaba con «no
    hay ninguno tras el alta». Ahora se reconoce y se escribe en él."""
    cli = ClienteF053(_con_renombrado())
    pf = _pl(cli).preflight(obra=OBRA, lineas=[linea(1, A)])
    (d,) = _deleg(pf)
    assert (d.existe, d.ide, d.cod, d.aviso) == (True, 990, "PT26/00990",
                                                 None)
    assert "siguiente_cod_pt" not in cli.lecturas
    r = _pl(cli).ejecutar(obra=OBRA, lineas=[linea(1, A)])
    assert not [s for s in cli.sentencias()
                if s["sql"].startswith("INSERT INTO con")]
    assert [p[0] for p in cli.insertadas()] == [990]
    (p,) = [x for x in r.partes if x.delegacion]
    assert (p.ide, p.creado) == (990, False)


def test_f053_d2bis_r22_en_gg_diciembre_el_renombrado_no_es_mensual():
    cli = ClienteF053(_con_renombrado())
    l = linea(5, OTRO, mes=12, propuesta_paride=None)
    (a,) = _pl(cli).preflight(obra=GG, lineas=[l]).acciones
    assert a.accion == "omitir"
    assert a.motivo == dl.MOTIVO_SIN_MENSUAL.format(
        obra="GG", mes=12, ano=2026, cod="PT26/00990")


def test_f053_d2bis_alta_tras_la_lectura_lo_reconoce_por_la_synckey():
    """La relectura tras el alta: el parte recién creado se reconoce por la
    `synckey` aunque la descripción no llevara la marca (otro lo renombra
    entre el alta y la relectura)."""
    class Renombra(ClienteF053):
        def _alta_delegacion(self, p):
            super()._alta_delegacion(p)
            for k, (o, a, m, pp) in list(self.partes.items()):
                if pp.cod == "PT26/00901":
                    self.partes[k] = (o, a, m, ParteSigrid(
                        pp.ide, pp.cod, pp.est, "Renombrado", pp.synckey))

    cli = Renombra(_sin_parte_26())
    r = _pl(cli).ejecutar(obra=OBRA, lineas=[linea(1, A)])
    (p,) = [x for x in r.partes if x.delegacion]
    assert (p.cod, p.creado) == ("PT26/00901", True)
    assert cli.partes[p.ide][3].synckey == SK26
    assert [i[0] for i in cli.insertadas()] == [p.ide]


def test_f053_d2bis_poner_a_cero_en_pruebas_admite_el_renombrado():
    deleg_pr = ParteSigrid(410, "PT26/00410", REG, "renombrado", SK26)
    cli = ClienteF053({410: (404, 2026, 12, deleg_pr)})
    pz = PonerACero(cliente=cli, settings=SettingsF053(pruebas=True))
    assert pz._partes_pruebas(EMP, 2026, 11) == {410}


# ------------------------------- cliente ------------------------------- #
def test_f053_d2bis_los_partes_traen_su_synckey():
    fila = {"ide": 990, "cod": "PT26/00990", "est": 1, "res": "Parte GG",
            "synckey": f" {SK26} ", "obride": 4, "ano": 2026, "mes": 12}
    cli = ClienteSQL([fila])
    (p,) = cli.partes_del_periodo(4, 2026, 12)
    assert p == ParteSigrid(990, "PT26/00990", 1, "Parte GG", SK26)
    assert cli.partes_de_periodos([4], [(2026, 12)])[(4, 2026, 12)] == [p]
    assert cli.partes_de_delegacion([(4, 2026)])[(4, 2026)] == [p]
    for sql, _ in cli.llamadas:
        assert "hmo.synckey AS synckey" in sql


def test_f053_d2bis_r23_las_mensuales_del_renombrado_por_su_mes():
    cli = ClienteSQL([FILA_MENSUAL], marca_delegacion=MARCA)
    cli.lineas_mensuales_del_periodo(1, 2026, 11, resides=[5])
    sql, params = cli.llamadas[0]
    # F-086 (D1): en dos ramas con `UNION ALL`.
    parte, deleg = sql.removesuffix(" ORDER BY ide").split(" UNION ALL ")
    assert "JOIN con co ON co.ide = m.obride " in parte
    assert f"m.ano = ? AND m.mes = ? AND NOT {ES_DELEG}" in parte
    assert "JOIN con co ON co.ide = h.obride " in deleg
    assert f"h.ano = ? AND h.mes = ? AND {ES_DELEG}" in deleg
    assert params == [35, 2026, 11, *D, 1, 5, 35, 2026, 11, *D, 1, 5]
    assert sql.count("?") == len(params)


def test_f053_d2bis_r23_los_vinculados_del_renombrado_por_su_mes():
    cli = ClienteSQL([], marca_delegacion=MARCA)
    cli.lineas_por_synckey_del_periodo(1, 2026, 11, "porcentajes:vin:")
    sql, params = cli.llamadas[0]
    # F-086 (D1): en dos ramas con `UNION ALL`.
    parte, deleg = sql.removesuffix(" ORDER BY ide").split(" UNION ALL ")
    assert "JOIN con co ON co.ide = m.obride " in parte
    assert f"m.ano = ? AND m.mes = ? AND NOT {ES_DELEG}" in parte
    assert "JOIN con co ON co.ide = h.obride " in deleg
    assert f"h.ano = ? AND h.mes = ? AND {ES_DELEG}" in deleg
    assert params == [35, 2026, 11, *D, 1, "porcentajes:vin:%",
                      35, 2026, 11, *D, 1, "porcentajes:vin:%"]
    assert sql.count("?") == len(params)


# -------------------------------- script ------------------------------- #
def test_f053_d2bis_el_script_cuenta_el_renombrado(capsys):
    class Cli(_Cli):
        def _read(self, sql, params):
            filas = super()._read(sql, params)
            if "FROM hmo JOIN con" in sql:
                filas.append({"ide": 990, "cod": "PT26/00990", "est": 1,
                              "res": "Parte GG 2026", "mes": 12,
                              "fec": 20261231, "synckey": SK26})
            return filas

    cli = Cli()
    script.fase_delegacion(cli, SettingsF053(), 2026, False)
    _partes, lineas, _cuenta = cli.lecturas
    assert lineas[1] == ["porcentajes:%", 109, 990]
    out = capsys.readouterr().out
    assert "de delegación (marca 'COSTE DELEGACI' o synckey del alta): 2" in out
    assert "DELEGACIÓN PT26/00990" in out
