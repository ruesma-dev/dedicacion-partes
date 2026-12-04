# tests/test_f053_pipeline.py
"""F-053 · Pipeline de registro de los delegados (design §7).

R1, R2, R4-R9, R12, R13, R15-R22, R24, R25 sobre `RegistroPipeline` (y R9
sobre `RegistroLote`, R22 sobre `PonerACero`) con `ClienteF053`: el cliente
real con sus LECTURAS sustituidas por un Sigrid en memoria (partes, líneas,
partidas) y `escribir` que aplica las sentencias de alta e inserción a esa
memoria, para que las relecturas vean lo que verían en Sigrid. Las
SENTENCIAS son las del cliente real.

Sin red ni BBDD. `ide`, códigos de parte e importes son inventados; los
delegados son `A` (537) y `B` (538), como en la exploración (sin nombres).
"""
from __future__ import annotations

import re
from dataclasses import replace

import pytest
from application.pipelines.poner_a_cero import PonerACero
from application.pipelines.registro_lote import RegistroLote
from application.pipelines.registro_pipeline import RegistroPipeline
from application.services import delegacion as dl
from application.services.cuenta_analitica import indexar_cuentas
from domain.models.registro_models import (
    HoraRecurso,
    IncidenciaEntrada,
    LineaEntrada,
    LineaSigrid,
    ObraEntrada,
    ParteSigrid,
    PartidaValida,
    VinculadoEntrada,
)
from infrastructure.sigrid.sigrid_write_client import (
    SigridWriteClient,
    synckey_de,
)

from tests.conftest import SettingsFalso

EMP, TIP, REG, CER = 1, 35, 1, 3
A, B, OTRO, VIN = 537, 538, 600, 700
DELEG_RES = "Parte GASTOS GENERALES (COSTE DELEGACION)"


def _obra(ide: int, cod: str, cenide: int) -> ObraEntrada:
    o = ObraEntrada(ide=ide, codigo=cod, nombre=f"OBRA {cod}", empresa=EMP)
    o.cenide = cenide
    return o


OBRAS = {"0694": _obra(694, "0694", 6940), "GG": _obra(496, "GG", 4960),
         "0404": _obra(404, "0404", 4040), "POSTV2": _obra(900, "POSTV2", 9000),
         "VAR": _obra(800, "VAR", 8000)}

#: Partidas (`validar_partidas`): la de delegación de cada obra y otras.
PARTIDAS = {
    6947: PartidaValida(6947, 694, "CP.7", "COSTES ESTRUCTURA. DELEGACIÓN",
                        True, True, "0694.CP0007"),
    6941: PartidaValida(6941, 694, "CI.1.1", "JEFE DE OBRA", True, True,
                        "0694.CI0001"),
    6990: PartidaValida(6990, 694, "03.07", "COSTES ESTRUCTURA. DELEGACIÓN",
                        True, True, "0694.CP0007"),
    9007: PartidaValida(9007, 900, "CP.7", "DELEG", True, True, None),
    9001: PartidaValida(9001, 900, "0694", "OBRA 0694", True, True, None),
    8007: PartidaValida(8007, 800, "CP.7", "DELEG", True, True, None),
    8029: PartidaValida(8029, 800, "29.1", "VAR 29", True, True, None),
    4047: PartidaValida(4047, 404, "CP.7", "DELEG", True, True, None),
}


def _horas(tipo: str | None, cod: str, horide: int, pre: float,
           caa: str) -> list[HoraRecurso]:
    return [HoraRecurso(horide, cod, None, pre, caa_cod=caa, defecto=True,
                        tipo_cod=tipo)]


HORAS = {
    A: _horas("99", "MDEL", 11, 1000.0, "X.CIMO01")
    + [HoraRecurso(21, "CIV", None, 0.0, tipo_cod="99"),
       HoraRecurso(22, "CIZ", None, 0.0, tipo_cod="99")],
    B: _horas("99", "MDEL", 11, 900.0, "X.CIMO01"),
    OTRO: _horas("01", "MENC", 12, 500.0, "X.CIMO02"),
    VIN: _horas(None, "OTEL", 13, 100.0, "X.CICO13"),
}


class ClienteF053(SigridWriteClient):
    """Sigrid en memoria: `partes` `{ide: (obra, ano, mes, ParteSigrid)}` y
    `lineas` `{hmoide: [LineaSigrid]}`. Anota las lecturas y lo escrito."""

    def __init__(self, partes=None, lineas=None, *, alta_falla: int = 0,
                 alta_ajena: bool = False):
        super().__init__(base_url="http://sigrid.invalid", function_key="x",
                         database="ruesma", tip_parte=TIP, est_parte=REG)
        self.partes: dict[int, tuple] = dict(partes or {})
        self.lineas: dict[int, list[LineaSigrid]] = {
            h: list(v) for h, v in (lineas or {}).items()}
        self.lecturas: list[str] = []
        self.escrito: list[list[dict]] = []
        self.alta_falla = alta_falla        # altas que no insertan nada
        self.alta_ajena = alta_ajena        # otro crea el parte a la vez
        self._cod = 900
        self._ide = 5000

    # ------------------------------ lecturas --------------------------- #
    def _read(self, sql, params):
        raise AssertionError(f"lectura no prevista: {sql[:70]}")

    def _anota(self, nombre):
        self.lecturas.append(nombre)

    def obra_por_ide(self, ide):
        self._anota("obra_por_ide")
        return next((o for o in OBRAS.values() if o.ide == int(ide)), None)

    def obras_por_ide(self, ides):
        self._anota("obras_por_ide")
        return {int(i): self.obra_por_ide(i) for i in ides}

    def obra_por_codigo(self, cod, empresa):
        self._anota(f"obra_por_codigo:{cod}")
        return OBRAS.get(cod)

    def horas_de_recursos(self, resides):
        self._anota("horas_de_recursos")
        return {int(r): HORAS[int(r)] for r in resides if int(r) in HORAS}

    def validar_partidas(self, parides):
        self._anota("validar_partidas")
        return {int(p): PARTIDAS[int(p)] for p in parides
                if int(p) in PARTIDAS}

    def partidas_de_lineas(self, parides):
        self._anota("partidas_de_lineas")
        return {}

    def cuentas_de_centro(self, cenide, empresa, subcuentas):
        self._anota("cuentas_de_centro")
        return indexar_cuentas((cenide * 10 + i, f"C{cenide}.{s}")
                               for i, s in enumerate(sorted(subcuentas)))

    def partes_del_periodo(self, obra_ide, ano, mes):
        self._anota("partes_del_periodo")
        return sorted((p for o, a, m, p in self.partes.values()
                       if (o, a, m) == (int(obra_ide), int(ano), int(mes))),
                      key=lambda p: -p.ide)

    def partes_de_periodos(self, obrides, periodos):
        self._anota("partes_de_periodos")
        return {(int(o), int(a), int(m)): self.partes_del_periodo(o, a, m)
                for o in obrides for a, m in periodos}

    def partes_de_delegacion(self, pares):
        self._anota("partes_de_delegacion")
        return {(int(o), int(a)): sorted(
            (p for ob, an, _, p in self.partes.values()
             if (ob, an) == (int(o), int(a))), key=lambda p: -p.ide)
            for o, a in pares}

    def siguiente_cod_pt(self, ano, empresa):
        self._anota("siguiente_cod_pt")
        self._cod += 1
        return f"PT{str(ano)[-2:]}/{self._cod:05d}"

    def _todas(self):
        for h, ls in self.lineas.items():
            for ls_ in ls:
                yield h, ls_

    def lineas_del_parte(self, hmoide, resides):
        self._anota("lineas_del_parte")
        rs = {int(r) for r in resides if r}
        return [ls for ls in self.lineas.get(int(hmoide), [])
                if ls.reside in rs]

    def lineas_de_partes(self, hmoides, resides):
        self._anota("lineas_de_partes")
        return {int(h): self.lineas_del_parte(h, resides) for h in hmoides}

    def lineas_registradas(self, claves, ides=(), *, con_tex=False):
        self._anota("lineas_registradas")
        ks, ids = set(claves), {int(i) for i in ides if i}
        por_sk, por_ide = {}, {}
        for h, ls in self._todas():
            ls = replace(ls, hmoide=h)
            if ls.synckey in ks:
                por_sk[ls.synckey] = ls
            if ls.ide in ids:
                por_ide[ls.ide] = ls
        return por_sk, por_ide

    def lineas_para_editar(self, ides):
        self._anota("lineas_para_editar")
        out = {}
        for h, ls in self._todas():
            if ls.ide in {int(i) for i in ides if i}:
                p = self.partes[h][3]
                out[ls.ide] = replace(ls, hmoide=h, parte_cod=p.cod,
                                      parte_est=p.est, pre=ls.pre or 0.0,
                                      caaide=0, tex=None)
        return out

    def posiciones_de_partes(self, hmoides):
        self._anota("posiciones_de_partes")
        return {int(h): [] for h in hmoides if h}

    def incidencias_en_ventana(self, *a, **k):
        self._anota("incidencias_en_ventana")
        return []

    # ------------------------------ escritura -------------------------- #
    def escribir(self, statements):
        self.escrito.append(list(statements))
        for st in statements:
            sql, p = st["sql"], st["parameters"]
            if sql.startswith("INSERT INTO con") and "LIKE" in sql:
                self._alta_delegacion(p)
            elif sql.startswith("INSERT INTO con"):
                self._ide += 1
                self.partes[self._ide] = (p[9], p[10], p[11], ParteSigrid(
                    self._ide, p[3], REG, p[4]))
            elif sql.startswith("INSERT INTO hmores"):
                (hmoide, reside, _cenide, obride, paride, _pos, fec, horide,
                 can, _pre, tot, ano, mes, _caaide, _tex, sk) = p
                self._ide += 1
                self.lineas.setdefault(hmoide, []).append(LineaSigrid(
                    ide=self._ide, reside=reside, fecha_int=fec,
                    horide=horide, hora_codigo=None, can=can, tot=tot,
                    synckey=sk, paride=paride, obride=obride, ano=ano,
                    mes=mes))
            elif sql.startswith("UPDATE hmores SET can = ?,"):
                # [can, pre, tot, horide, paride, caaide, fec, synckey,
                #  (tex), ide, ...]: `stmt_editar_linea`.
                ide = p[9 if ", tex = ?" in sql else 8]
                for h, ls in self._todas():
                    if ls.ide == int(ide):
                        i = self.lineas[h].index(ls)
                        self.lineas[h][i] = replace(ls, can=p[0], tot=p[2],
                                                    paride=p[4], synckey=p[7])
        return len(statements)

    def _alta_delegacion(self, p):
        (_emp, _tip, est, cod, desc, _fec, _c, _e, _t, obra, ano,
         *_resto) = p
        if self.alta_falla:
            self.alta_falla -= 1
            return
        if self.alta_ajena:
            self.alta_ajena = False
            self._ide += 1
            self.partes[self._ide] = (obra, ano, 12, ParteSigrid(
                self._ide, "PT99/00001", REG, DELEG_RES))
            return
        if any(pp.cod == cod for *_x, pp in self.partes.values()):
            return
        if any((o, a) == (obra, ano) and (dl.es_parte_de_delegacion(
                pp.res, "COSTE DELEGACI") or pp.synckey == p[-1])
               for o, a, _m, pp in self.partes.values()):
            return
        self._ide += 1
        self.partes[self._ide] = (obra, ano, 12, ParteSigrid(
            self._ide, cod, est, desc, p[-1]))

    def sentencias(self) -> list[dict]:
        return [st for lote in self.escrito for st in lote]

    def insertadas(self) -> list[list]:
        return [st["parameters"] for st in self.sentencias()
                if st["sql"].startswith("INSERT INTO hmores")]


class SettingsF053(SettingsFalso):
    def __init__(self, *, tipos: str = "99", pruebas: bool = False, **kw):
        super().__init__(obra_pruebas_forzar=pruebas, **kw)
        self.delegado_tipos = tipos
        self.delegacion_obra_cod = "GG"
        self.delegacion_parte_marca = "COSTE DELEGACI"
        self.delegacion_parte_descripcion = DELEG_RES
        self.delegacion_partidas = "CP.7,CP.07"
        self.delegacion_subcuenta = "CP0007"
        self.var_obra_cod = "VAR"
        self.var_partida_desde = 29
        self.tip_parte_trabajo = TIP


#: El parte de delegación de 2026 (como `PT26/00109`) y los mensuales de la
#: 0694 y de GG de noviembre.
DELEG26 = ParteSigrid(109, "PT26/00109", REG, DELEG_RES)
P0694 = ParteSigrid(394, "PT26/00394", REG, "Parte OBRA 0694")
PGG11 = ParteSigrid(429, "PT26/00429", REG, "Parte GASTOS GENERALES")


def _partes(*extra) -> dict:
    base = {109: (496, 2026, 12, DELEG26), 394: (694, 2026, 11, P0694),
            429: (496, 2026, 11, PGG11)}
    base.update({p.ide: (o, a, m, p) for o, a, m, p in extra})
    return base


def linea(registro_id: int = 1, recurso: int = A, **kw) -> LineaEntrada:
    datos = {"registro_id": registro_id, "ano": 2026, "mes": 11,
             "porcentaje": 0.2, "recurso_ide": recurso, "empresa": EMP,
             "nombre": f"R{recurso}", "propuesta_paride": 6947,
             "propuesta_cod": "CP.7",
             "propuesta_res": "COSTES ESTRUCTURA. DELEGACIÓN",
             "propuesta_metodo": "delegacion", "propuesta_origen": "CP.7"}
    datos.update(kw)
    return LineaEntrada(**datos)


def _pl(cli, **kw) -> RegistroPipeline:
    return RegistroPipeline(cliente=cli, settings=SettingsF053(**kw))


OBRA = ObraEntrada(ide=694, codigo="0694")


def _deleg(pf):
    return [p for p in pf.partes if p.delegacion]


def _ml(ide, reside, *, hmo_mes=11, obride=694, mes=11, can=0.3, paride=6947,
        horide=11, hora="MDEL", sk=None) -> LineaSigrid:
    return LineaSigrid(ide=ide, reside=reside, fecha_int=20260000 + mes * 100
                       + 30, horide=horide, hora_codigo=hora, can=can,
                       tot=can * 1000, synckey=sk, paride=paride,
                       obride=obride, ano=2026, mes=mes)


# ================================ R1, R2 ================================ #

def test_f053_r1_marca_al_delegado_y_no_al_resto():
    cli = ClienteF053(_partes())
    pf = _pl(cli).preflight(obra=OBRA, lineas=[
        linea(1, A), linea(2, OTRO, propuesta_paride=6941,
                           propuesta_cod="CI.1.1", propuesta_metodo="auto_x")])
    a, o = pf.acciones
    assert (a.accion, a.delegado) == ("escribir", True)
    assert (o.accion, o.delegado) == ("escribir", False)
    # Las horas se leen UNA vez: el tipo viene en ellas (R1).
    assert cli.lecturas.count("horas_de_recursos") == 1


def test_f053_r2_sin_tipos_el_delegado_es_una_linea_mas():
    cli = ClienteF053(_partes())
    pf = _pl(cli, tipos="").preflight(obra=OBRA, lineas=[
        linea(1, A, propuesta_paride=6941, propuesta_cod="CI.1.1",
              propuesta_metodo="parte_anterior")])
    (a,) = pf.acciones
    assert (a.accion, a.delegado, a.paride) == ("escribir", False, 6941)
    assert [p.cod for p in pf.partes] == ["PT26/00394"]
    assert "partes_de_delegacion" not in cli.lecturas


def test_f053_r2_sin_delegados_no_lee_nada_mas():
    cli = ClienteF053(_partes())
    _pl(cli).preflight(obra=OBRA, lineas=[
        linea(2, OTRO, propuesta_paride=6941, propuesta_cod="CI.1.1",
              propuesta_metodo="auto_x")])
    assert "partes_de_delegacion" not in cli.lecturas
    assert not any(x.startswith("obra_por_codigo:GG") for x in cli.lecturas)


# ============================== R4, R16 ================================ #

def test_f053_r4_r16_la_linea_va_al_parte_de_delegacion_con_su_obra():
    cli = ClienteF053(_partes())
    pl = _pl(cli)
    pf = pl.preflight(obra=OBRA, lineas=[linea(1, A)])
    (a,) = pf.acciones
    assert (a.accion, a.paride, a.partida_cod, a.partida_metodo) == (
        "escribir", 6947, "CP.7", "delegacion")
    assert [(p.cod, p.existe, p.delegacion) for p in pf.partes] == [
        ("PT26/00109", True, True)]
    r = pl.ejecutar(obra=OBRA, lineas=[linea(1, A)])
    (ins,) = cli.insertadas()
    (hmoide, reside, cenide, obride, paride, _pos, fec, horide, can, pre, tot,
     ano, mes, caaide, tex, sk) = ins
    assert (hmoide, reside, cenide, obride, paride) == (109, A, 6940, 694,
                                                        6947)
    assert (fec, horide, can, pre, tot, ano, mes) == (
        20261130, 11, 0.2, 1000.0, 200.0, 2026, 11)
    # La cuenta del recurso en el centro de SU obra (#regla-analitica).
    assert caaide == 69400 and a.caa_cod == "C6940.CIMO01"
    assert (tex, sk) == ("", synckey_de(1))
    assert r.escritas[0]["parte_cod"] == "PT26/00109"
    assert r.escritas[0]["hmores_ide"] is not None


def test_f053_r16_pos_por_regla_orden_en_el_parte_de_delegacion():
    cli = ClienteF053(_partes())
    _pl(cli).ejecutar(obra=OBRA, lineas=[linea(1, A), linea(2, B)])
    pos = [p[5] for p in cli.insertadas()]
    assert len(set(pos)) == 2 and all(x > 0 for x in pos)
    assert {p[0] for p in cli.insertadas()} == {109}


# ============================ R5, R6, R7 =============================== #

def _sin_parte_26():
    partes = _partes()
    del partes[109]
    return partes


def test_f053_r5_sin_parte_del_ano_el_preflight_anuncia_el_alta():
    cli = ClienteF053(_sin_parte_26())
    pf = _pl(cli).preflight(obra=OBRA, lineas=[linea(1, A)])
    (p,) = _deleg(pf)
    assert (p.existe, p.cod, p.ano, p.mes, p.obra_cod) == (
        False, "PT26/00901", 2026, 12, "GG")
    (a,) = pf.acciones
    assert a.accion == "escribir"
    assert dl.AVISO_ALTA_DELEGACION.format(
        obra="GG", ano=2026, cod="PT26/00901", descripcion=DELEG_RES) in a.aviso
    assert not cli.escrito


def test_f053_r5_r7_el_ejecutar_crea_el_parte_antes_de_las_lineas():
    cli = ClienteF053(_sin_parte_26())
    r = _pl(cli).ejecutar(obra=OBRA, lineas=[linea(1, A)])
    alta, lineas = cli.escrito
    assert [s["sql"].split(" (")[0] for s in alta] == ["INSERT INTO con",
                                                       "INSERT INTO hmo"]
    assert alta[0]["parameters"][3:6] == ["PT26/00901", DELEG_RES, 20261231]
    assert alta[1]["parameters"][4] == "porcentajes:delegacion:2026"
    nuevo = next(i for i, (*_x, p) in cli.partes.items()
                 if p.cod == "PT26/00901")
    assert [s["parameters"][0] for s in lineas] == [nuevo]
    (p,) = [x for x in r.partes if x.delegacion]
    assert (p.existe, p.ide, p.creado) == (True, nuevo, True)
    # R7: la segunda vez lo reconoce por la marca y no crea otro.
    cli.escrito.clear()
    pf = _pl(cli).preflight(obra=OBRA, lineas=[linea(2, A)])
    assert [(x.cod, x.existe) for x in _deleg(pf)] == [("PT26/00901", True)]


def test_f053_r6_si_otro_lo_crea_a_la_vez_se_usa_ese():
    cli = ClienteF053(_sin_parte_26(), alta_ajena=True)
    r = _pl(cli).ejecutar(obra=OBRA, lineas=[linea(1, A)])
    (p,) = [x for x in r.partes if x.delegacion]
    assert (p.cod, p.creado) == ("PT99/00001", False)
    assert cli.insertadas()[0][0] == p.ide


def test_f053_r6_un_reintento_con_otro_codigo():
    cli = ClienteF053(_sin_parte_26(), alta_falla=1)
    r = _pl(cli).ejecutar(obra=OBRA, lineas=[linea(1, A)])
    altas = [s for s in cli.sentencias() if s["sql"].startswith(
        "INSERT INTO con")]
    assert [s["parameters"][3] for s in altas] == ["PT26/00901",
                                                   "PT26/00902"]
    (p,) = [x for x in r.partes if x.delegacion]
    assert (p.cod, p.creado) == ("PT26/00902", True)


def test_f053_r6_sin_parte_tras_el_reintento_falla_sin_lineas():
    cli = ClienteF053(_sin_parte_26(), alta_falla=2)
    with pytest.raises(RuntimeError, match="parte de delegación"):
        _pl(cli).ejecutar(obra=OBRA, lineas=[linea(1, A)])
    assert cli.insertadas() == []
    assert len(cli.escrito) == 2


def test_f053_r6_varios_tras_el_alta_no_escribe():
    """Entre el preflight y el alta aparece otro parte de delegación del
    año: tras el alta hay dos y no se escribe en ninguno (R8)."""
    partes = _sin_parte_26()
    partes[7002] = (496, 2026, 1, ParteSigrid(7002, "PT26/07002", REG,
                                              "PARTE COSTE DELEGACIÓN"))
    cli = ClienteF053(partes, alta_ajena=True)
    p = dl.parte_de_delegacion([], 2026, marca="COSTE DELEGACI",
                               est_registro=REG, obra_cod="GG")
    p.cod = "PT26/00950"
    with pytest.raises(RuntimeError, match="ambiguo"):
        _pl(cli)._crear_parte_delegacion(p, OBRAS["GG"], DELEG_RES)
    assert cli.insertadas() == [] and not p.existe


# ================================== R8 ================================== #

def test_f053_r8_cerrado_se_omite_nombrandolo_sin_alta():
    partes = _partes()
    partes[109] = (496, 2026, 12, replace(DELEG26, est=CER))
    cli = ClienteF053(partes)
    pl = _pl(cli)
    pf = pl.preflight(obra=OBRA, lineas=[linea(1, A)])
    (a,) = pf.acciones
    assert a.accion == "omitir"
    assert a.motivo.startswith("parte_cerrado") and "PT26/00109" in a.motivo
    assert a.caa_ide == 0 and a.caa_cod is None
    assert _deleg(pf) == []
    pl.ejecutar(obra=OBRA, lineas=[linea(1, A)])
    assert cli.escrito == []


def test_f053_r8_dos_partes_es_ambiguo():
    cli = ClienteF053(_partes((496, 2026, 4, ParteSigrid(
        200, "PT26/00200", REG, "otro (COSTE DELEGACIÓN)"))))
    (a,) = _pl(cli).preflight(obra=OBRA, lineas=[linea(1, A)]).acciones
    assert a.accion == "omitir" and "ambiguo" in a.motivo


def test_f053_r8_sin_obra_de_delegacion_en_la_empresa():
    cli = ClienteF053(_partes())
    pl = _pl(cli)
    pl._st.delegacion_obra_cod = "NOEXISTE"
    (a,) = pl.preflight(obra=OBRA, lineas=[linea(1, A)]).acciones
    assert a.accion == "omitir" and "NOEXISTE" in a.motivo


# ------------- R8 con vinculados (review B1): omitidos, sin error ----------- #
def _con_vinculado(registro_id: int = 1) -> LineaEntrada:
    return linea(registro_id, A, vinculados=[VinculadoEntrada(
        recurso_ide=VIN, tipo="TF", cod="TF0014")])


def _cerrado():
    partes = _partes()
    partes[109] = (496, 2026, 12, replace(DELEG26, est=CER))
    return ClienteF053(partes), {}


def _ambiguo():
    return ClienteF053(_partes((496, 2026, 4, ParteSigrid(
        200, "PT26/00200", REG, "otro (COSTE DELEGACIÓN)")))), {}


def _sin_obra():
    return ClienteF053(_partes()), {"delegacion_obra_cod": "NOEXISTE"}


@pytest.mark.parametrize("caso,texto", [
    (_cerrado, "parte_cerrado"), (_ambiguo, "ambiguo"),
    (_sin_obra, "NOEXISTE")])
def test_f053_r8_con_vinculados_se_omiten_sin_tumbar_la_peticion(caso, texto):
    cli, ajustes = caso()
    pl = _pl(cli)
    for k, v in ajustes.items():
        setattr(pl._st, k, v)
    pf = pl.preflight(obra=OBRA, lineas=[_con_vinculado()])
    (a,) = pf.acciones
    (v,) = pf.vinculados
    assert a.accion == "omitir" and texto in a.motivo
    assert v.accion == "omitir" and texto in v.motivo
    assert v.caa_ide in (0, None) and _deleg(pf) == []
    res = pl.ejecutar(obra=OBRA, lineas=[_con_vinculado()])
    assert cli.escrito == []
    assert {o["registro_id"] for o in res.omitidas} == {1}


def test_f053_r8_titular_ya_registrado_vinculado_nuevo_y_parte_cerrado():
    """D-n: el titular sale `ya_registrado` (synckey global) aunque su parte
    de delegación esté cerrado; su vinculado nuevo se omite, sin `KeyError`
    en `ejecutar` (`por_ano`)."""
    partes = _partes()
    partes[109] = (496, 2026, 12, replace(DELEG26, est=CER))
    cli = ClienteF053(partes, lineas={109: [_ml(50, A, sk=synckey_de(1),
                                                can=0.2)]})
    pl = _pl(cli)
    pf = pl.preflight(obra=OBRA, lineas=[_con_vinculado()])
    (a,) = pf.acciones
    (v,) = pf.vinculados
    assert a.accion == "ya_registrado"
    assert v.accion == "omitir" and "parte_cerrado" in v.motivo
    pl.ejecutar(obra=OBRA, lineas=[_con_vinculado()])
    assert cli.escrito == []


# ================================== R9 ================================== #

def test_f053_r9_una_lectura_de_partes_de_delegacion_por_peticion():
    cli = ClienteF053(_partes())
    _pl(cli).preflight(obra=OBRA, lineas=[
        linea(1, A), linea(2, B), linea(3, A, ano=2027, mes=1)])
    assert cli.lecturas.count("partes_de_delegacion") == 1


def test_f053_r9_lote_una_lectura_y_ninguna_sin_delegados():
    cli = ClienteF053(_partes())
    lote = RegistroLote(cliente=cli, settings=SettingsF053(), limite=1)
    res = lote.preflight([(OBRA, [linea(1, A)]),
                          (ObraEntrada(ide=900, codigo="POSTV2"),
                           [linea(2, B, propuesta_paride=9007)])])
    assert not any(isinstance(r, Exception) for r in res)
    assert cli.lecturas.count("partes_de_delegacion") == 1
    cli = ClienteF053(_partes())
    RegistroLote(cliente=cli, settings=SettingsF053(), limite=1).preflight(
        [(OBRA, [linea(2, OTRO, propuesta_paride=6941,
                       propuesta_metodo="auto_x")])])
    assert "partes_de_delegacion" not in cli.lecturas


# =========================== R12, R13, R15 ============================= #

def test_f053_r12_una_partida_que_no_es_de_delegacion_se_omite():
    cli = ClienteF053(_partes())
    (a,) = _pl(cli).preflight(obra=OBRA, lineas=[
        linea(1, A, paride=6941, partida_cod="CI.1.1")]).acciones
    assert a.accion == "omitir" and a.partida_no_valida == "CI.1.1"
    assert "CI.1.1" in a.motivo and "0694" in a.motivo and "CP.7" in a.motivo


def test_f053_r12_la_de_delegacion_de_otra_obra_se_omite():
    cli = ClienteF053(_partes())
    (a,) = _pl(cli).preflight(obra=OBRA, lineas=[
        linea(1, A, propuesta_paride=9007, propuesta_cod="CP.7")]).acciones
    assert a.accion == "omitir" and a.partida_no_valida == "CP.7"


def test_f053_r12_la_de_la_cuenta_vale_y_la_elegida_es_manual():
    cli = ClienteF053(_partes())
    (a,) = _pl(cli).preflight(obra=OBRA, lineas=[
        linea(1, A, paride=6990, partida_cod="03.07")]).acciones
    assert (a.accion, a.paride, a.partida_metodo) == ("escribir", 6990,
                                                      "manual")


def test_f053_r13_sin_definida_aviso_y_confirmado_va_sin_partida():
    cli = ClienteF053(_partes())
    pl = _pl(cli)
    sin = linea(1, A, propuesta_paride=None, propuesta_cod=None,
                propuesta_metodo=None)
    pf = pl.preflight(obra=OBRA, lineas=[sin])
    (a,) = pf.acciones
    assert (a.accion, a.paride, a.aviso) == ("escribir", 0,
                                             dl.AVISO_SIN_PARTIDA_DELEG)
    (c,) = pf.conflictos
    assert (c.motivo, c.parte_cod) == ("sin_partida", "PT26/00109")
    r = pl.ejecutar(obra=OBRA, lineas=[sin])
    assert cli.insertadas() == [] and r.omitidas[0]["registro_id"] == 1
    pl.ejecutar(obra=OBRA, lineas=[sin], pisar_claves={c.clave})
    (ins,) = cli.insertadas()
    assert (ins[0], ins[3], ins[4]) == (109, 694, 0)


def test_f053_r15_postventa_a_la_de_delegacion_de_la_obra_de_postventa():
    cli = ClienteF053(_partes())
    pl = _pl(cli)
    l = linea(1, A, es_postventa=True, propuesta_paride=9007)
    (a,) = pl.preflight(obra=OBRA, lineas=[l]).acciones
    assert (a.accion, a.destino, a.paride) == ("escribir", "postventa", 9007)
    pl.ejecutar(obra=OBRA, lineas=[l])
    (ins,) = cli.insertadas()
    assert (ins[0], ins[2], ins[3]) == (109, 9000, 900)


def test_f053_r15_postventa_con_la_partida_de_su_obra_se_omite():
    cli = ClienteF053(_partes())
    (a,) = _pl(cli).preflight(obra=OBRA, lineas=[
        linea(1, A, es_postventa=True, propuesta_paride=9001,
              propuesta_cod="0694")]).acciones
    assert a.accion == "omitir" and a.partida_no_valida == "0694"


def test_f053_r15_postventa_sin_definida_va_a_la_regla_c():
    cli = ClienteF053(_partes())
    pf = _pl(cli).preflight(obra=OBRA, lineas=[
        linea(1, A, es_postventa=True, propuesta_paride=None)])
    (a,) = pf.acciones
    assert (a.accion, a.destino, a.paride) == ("escribir", "postventa", 0)
    assert [c.motivo for c in pf.conflictos] == ["sin_partida"]


def test_f053_r15_var_sin_exigir_var_paride():
    cli = ClienteF053(_partes())
    var = ObraEntrada(ide=800, codigo="VAR")
    pl = _pl(cli)
    l = linea(1, A, var_paride=8029, partida_cod="29.1",
              propuesta_paride=8007)
    (a,) = pl.preflight(obra=var, lineas=[l]).acciones
    assert (a.accion, a.paride, a.partida_metodo) == ("escribir", 8007,
                                                      "delegacion")
    pl.ejecutar(obra=var, lineas=[l])
    (ins,) = cli.insertadas()
    assert (ins[0], ins[3], ins[4]) == (109, 800, 8007)


# ================================= R17 ================================== #

def test_f053_r17_el_vinculado_va_con_su_titular():
    cli = ClienteF053(_partes())
    pl = _pl(cli)
    l = linea(1, A, vinculados=[VinculadoEntrada(
        recurso_ide=VIN, tipo="TF", cod="TF0014", paride=6941,
        partida_cod="CI.1.1")])
    pf = pl.preflight(obra=OBRA, lineas=[l])
    (v,) = pf.vinculados
    assert (v.accion, v.delegado, v.paride, v.partida_metodo, v.parte_cod) == (
        "escribir", True, 6947, "titular", "PT26/00109")
    pl.ejecutar(obra=OBRA, lineas=[l])
    _tit, vin = cli.insertadas()
    assert (vin[0], vin[1], vin[3], vin[4], vin[8], vin[11], vin[12]) == (
        109, VIN, 694, 6947, 0.2, 2026, 11)
    assert vin[15] == f"porcentajes:vin:1:{VIN}"


def test_f053_r17_vinculado_con_titular_sin_partida_queda_sin_partida():
    cli = ClienteF053(_partes())
    pf = _pl(cli).preflight(obra=OBRA, lineas=[linea(
        1, A, propuesta_paride=None, vinculados=[VinculadoEntrada(
            recurso_ide=VIN, tipo="TF", cod="TF0014")])])
    (v,) = pf.vinculados
    assert (v.accion, v.paride) == ("escribir", 0)
    assert {c.motivo for c in pf.conflictos} == {"sin_partida"}
    assert len(pf.conflictos) == 2


def test_f053_r17_vinculado_del_delegado_crea_el_parte_si_falta():
    cli = ClienteF053(_sin_parte_26())
    pl = _pl(cli)
    l = linea(1, A, vinculados=[VinculadoEntrada(recurso_ide=VIN, tipo="TF",
                                                 cod="TF0014")])
    pl.ejecutar(obra=OBRA, lineas=[l])
    nuevo = next(i for i, (*_x, p) in cli.partes.items()
                 if p.cod == "PT26/00901")
    assert [p[0] for p in cli.insertadas()] == [nuevo, nuevo]
    assert sum(s["sql"].startswith("INSERT INTO con")
               for s in cli.sentencias()) == 1


# ================================= R18 ================================== #

def test_f053_r18_nunca_delete_ni_cabecera_existente():
    cli = ClienteF053(_sin_parte_26(), lineas={394: [_ml(50, A, can=0.0)]})
    _pl(cli).ejecutar(obra=OBRA, lineas=[
        linea(1, A, vinculados=[VinculadoEntrada(recurso_ide=VIN, tipo="TF",
                                                 cod="TF0014")]),
        linea(2, OTRO, propuesta_paride=6941, propuesta_metodo="auto_x")])
    for st in cli.sentencias():
        sql = st["sql"].upper()
        assert "DELETE" not in sql
        assert not re.match(r"\s*UPDATE\s+(CON|HMO)\b", sql)
    tocadas = {st["parameters"][1] for st in cli.sentencias()
               if st["sql"].startswith("INSERT INTO hmores")}
    assert tocadas <= {A, VIN, OTRO}


# ============================ R19, R20, R21 ============================ #

def test_f053_r19_ya_registrada_en_cualquier_parte_no_se_mueve():
    cli = ClienteF053(_partes(), lineas={394: [_ml(50, A, sk=synckey_de(1))]})
    (a,) = _pl(cli).preflight(obra=OBRA, lineas=[linea(1, A)]).acciones
    assert (a.accion, a.hmores_ide) == ("ya_registrado", 50)


def test_f053_r20_capacidad_suma_el_parte_de_delegacion_de_esa_obra_y_mes():
    cli = ClienteF053(_partes(), lineas={
        109: [_ml(60, A, can=0.9, paride=6941),
              _ml(61, A, can=0.9, mes=10, paride=6941),     # otro mes
              _ml(62, A, can=0.9, obride=777, paride=6941)],  # otra obra
        394: [_ml(63, A, can=0.05, paride=6941)]})
    pf = _pl(cli).preflight(obra=OBRA, lineas=[linea(1, A)])
    (c,) = [c for c in pf.conflictos if c.motivo == "sobrecarga"]
    assert c.suma_existente == 0.95 and c.parte_cod == "PT26/00109"
    assert sorted(ls.ide for ls in c.contexto) == [60, 63]


def test_f053_r20_otro_mes_u_otra_obra_no_chocan():
    cli = ClienteF053(_partes(), lineas={109: [
        _ml(61, A, can=0.9, mes=10), _ml(62, A, can=0.9, obride=777)]})
    pf = _pl(cli).preflight(obra=OBRA, lineas=[linea(1, A)])
    assert pf.conflictos == [] and pf.acciones[0].accion == "escribir"


def test_f053_r21_linea_a_mano_del_parte_de_delegacion_es_un_pisado():
    cli = ClienteF053(_partes(), lineas={109: [_ml(70, A, can=0.25)]})
    pl = _pl(cli)
    pf = pl.preflight(obra=OBRA, lineas=[linea(1, A)])
    (c,) = pf.conflictos
    assert (c.motivo, c.parte_cod, [ls.ide for ls in c.lineas]) == (
        "pisado", "PT26/00109", [70])
    pl.ejecutar(obra=OBRA, lineas=[linea(1, A)], pisar_claves={c.clave})
    (upd,) = [s for s in cli.sentencias() if s["sql"].startswith("UPDATE")]
    assert upd["parameters"][:2] == [0.2, 1000.0] and cli.insertadas() == []
    assert cli.lineas[109][0].synckey == synckey_de(1)


def test_f053_r21_choque_en_un_parte_cerrado_de_la_obra_es_parte_cerrado():
    partes = _partes()
    partes[394] = (694, 2026, 11, replace(P0694, est=CER))
    cli = ClienteF053(partes, lineas={394: [_ml(80, A, can=0.25)]})
    (a,) = _pl(cli).preflight(obra=OBRA, lineas=[linea(1, A)]).acciones
    assert a.accion == "omitir" and a.motivo.startswith("parte_cerrado")
    assert "PT26/00394" in a.motivo


def test_f053_r21_linea_al_cero_del_parte_de_delegacion_se_edita():
    cli = ClienteF053(_partes(), lineas={109: [_ml(90, A, can=0.0)]})
    pf = _pl(cli).preflight(obra=OBRA, lineas=[linea(1, A)])
    (a,) = pf.acciones
    assert a.linea_cero["ide"] == 90 and a.linea_cero["hmoide"] == 109


# ================================= R22 ================================== #

GG = ObraEntrada(ide=496, codigo="GG")


def test_f053_r22_en_gg_diciembre_sin_mensual_se_omite_sin_alta():
    cli = ClienteF053(_partes())
    pl = _pl(cli)
    l = linea(5, OTRO, mes=12, propuesta_paride=None)
    pf = pl.preflight(obra=GG, lineas=[l])
    (a,) = pf.acciones
    assert a.accion == "omitir"
    assert a.motivo == dl.MOTIVO_SIN_MENSUAL.format(
        obra="GG", mes=12, ano=2026, cod="PT26/00109")
    assert pf.partes == [] and pf.conflictos == []
    pl.ejecutar(obra=GG, lineas=[l])
    assert cli.escrito == []


def test_f053_r22_con_mensual_va_al_mensual_y_no_al_de_delegacion():
    pdic = ParteSigrid(450, "PT26/00450", REG, "Parte GASTOS GENERALES")
    cli = ClienteF053(_partes((496, 2026, 12, pdic)))
    (a,) = _pl(cli).preflight(obra=GG, lineas=[
        linea(5, OTRO, mes=12, propuesta_paride=None)]).acciones
    assert a.accion == "escribir"
    pf = _pl(cli).preflight(obra=GG, lineas=[
        linea(5, OTRO, mes=12, propuesta_paride=None)])
    assert [(p.cod, [x.ide for x in p.del_periodo]) for p in pf.partes] == [
        ("PT26/00450", [450])]


def test_f053_r22_sin_tipos_es_como_antes():
    cli = ClienteF053(_partes())
    pf = _pl(cli, tipos="").preflight(obra=GG, lineas=[
        linea(5, OTRO, mes=12, propuesta_paride=None)])
    assert [p.cod for p in pf.partes] == ["PT26/00109"]


def test_f053_r22_incidencia_en_gg_diciembre_sin_mensual_se_omite():
    cli = ClienteF053(_partes())
    inc = IncidenciaEntrada(id=9, recurso_ide=A, empresa=EMP, codigo="CIV",
                            ano=2026, mes=12, desde=1, hasta=5)
    pf = _pl(cli).preflight(obra=GG, lineas=[], incidencias=[inc])
    assert {a.accion for a in pf.incidencias} == {"omitir"}
    assert all(a.motivo.startswith("el único parte En registro")
               for a in pf.incidencias)


def test_f053_r22_poner_a_cero_en_pruebas_admite_el_parte_de_delegacion():
    deleg_pr = ParteSigrid(410, "PT26/00410", REG, DELEG_RES + " (PRUEBA)")
    cli = ClienteF053({410: (404, 2026, 12, deleg_pr)},
                      lineas={410: [_ml(95, A, obride=404,
                                        sk=synckey_de(3))]})
    st = SettingsF053(pruebas=True)
    pz = PonerACero(cliente=cli, settings=st)
    assert pz._partes_pruebas(EMP, 2026, 11) == {410}
    st.delegado_tipos = ""
    assert pz._partes_pruebas(EMP, 2026, 11) == set()


# ================================= R24 ================================== #

def test_f053_r24_la_incidencia_del_delegado_va_como_hoy():
    cli = ClienteF053(_partes())
    inc = IncidenciaEntrada(id=9, recurso_ide=A, empresa=EMP, codigo="CIV",
                            ano=2026, mes=11, desde=3, hasta=5)
    pf = _pl(cli).preflight(obra=OBRA, lineas=[linea(1, A)],
                            incidencias=[inc])
    assert {(a.accion, a.parte_cod) for a in pf.incidencias} == {
        ("escribir", "PT26/00394")}
    assert pf.acciones[0].delegado is True


# ================================= R25 ================================== #

def test_f053_r25_pruebas_crea_y_usa_el_parte_de_la_obra_de_pruebas():
    cli = ClienteF053(_partes())
    pl = _pl(cli, pruebas=True)
    pf = pl.preflight(obra=OBRA, lineas=[linea(1, A)])
    (p,) = _deleg(pf)
    assert (p.existe, p.obra_cod) == (False, "0404")
    assert not any(x.startswith("obra_por_codigo:GG") for x in cli.lecturas)
    pl.ejecutar(obra=OBRA, lineas=[linea(1, A)])
    alta = [s for s in cli.sentencias() if s["sql"].startswith(
        "INSERT INTO con")]
    assert alta[0]["parameters"][4] == DELEG_RES + " (PRUEBA-PORC)"
    assert alta[0]["parameters"][9:11] == [404, 2026]
    (ins,) = cli.insertadas()
    assert (ins[2], ins[3], ins[14]) == (4040, 404, "PRUEBA-PORC")
    assert cli.partes[ins[0]][0] == 404
    assert cli.partes[109] == (496, 2026, 12, DELEG26)       # GG intacto


# ------------- R22 · el cierre de racha de M−1 tampoco lo elige ------------- #
def test_f053_r22_el_cierre_de_racha_no_cae_en_el_parte_de_delegacion():
    """R22/R24: el parte de M−1 donde se cierra una racha (F-062 D14) es el
    En registro de mayor `ide` de la obra del inicio; el de delegación, aun
    con `ide` mayor, no lo elige (en GG, el mensual de diciembre)."""
    from application.pipelines.registro_pipeline import RegistroPipeline
    from domain.models.registro_models import ContextoRachas

    from tests.conftest import linea_definida as linea
    from tests.test_f062_pipeline_rachas import OBRA, ClienteInc, _cli, _l

    class ConDelegacion(ClienteInc):
        def partes_de_periodos(self, obrides, periodos):
            out = super().partes_de_periodos(obrides, periodos)
            return {k: [*v, ParteSigrid(990, "PT26/00990", REG, DELEG_RES)]
                    for k, v in out.items()}

    sep = [_l(51, 20260915, sk="porcentajes:inc:3:ini", obride=555001,
              cenide=555101, paride=0, caaide=0, parte_emp=1)]
    cli = _cli(sep, ConDelegacion)
    for st in (SettingsF053(), SettingsF053(tipos="")):
        pf = RegistroPipeline(cliente=cli, settings=st, contexto=ContextoRachas(
            cierres_recursos=[200])).preflight(
                obra=OBRA, lineas=[linea(registro_id=1, mes=11)],
                incidencias=[])
        [c] = pf.cierres_racha
        esperado = 777 if st.delegado_tipos else 990       # R2: apagada, igual
        assert (c.accion, c.hmoide) == ("escribir", esperado)
