# tests/test_f079_pipeline.py
"""F-079 · T3-T5: la `pos` de lo que `ejecutar` inserta, en el pipeline
(design §2 y §5; ARCHITECTURE.md#regla-orden).

- Fase T (T3, paso 10): titulares, incidencias y cierres en bloques por
  persona (R1, R2), los del final por nombre (R3), con su ancla si cabe
  (R4, R5), con la reserva de sus vinculados (R6), cada parte aparte (R9) y
  una sola lectura de posiciones, solo si se inserta (R14, R15, R16).
- Fase V (T4, `EscrituraVinculados`): cada vinculado detrás de su titular
  (R2, R7), con su propia lectura.
- Lo que no se toca (T5): ninguna `pos` existente (R10, R11), la misma
  `synckey` (R12), ningún `DELETE` (R13) y el mismo contrato (R17).

Con los dobles de `conftest.py` y de F-030 / F-044, más las posiciones de
cada parte (`ClientePos`): cada `INSERT` queda en ellas, así la fase V ve
lo que escribió la T. Sin red ni BBDD; los `ide` son inventados.
"""
from __future__ import annotations

import re
from typing import Any

import pytest
from application.pipelines.registro_pipeline import RegistroPipeline
from application.services.reglas_porcentajes import CAMPOS_CLAVE
from domain.models.registro_models import (
    ContextoRachas,
    HoraRecurso,
    ObraEntrada,
    ParteSigrid,
    PosicionLinea,
)
from infrastructure.sigrid.sigrid_write_client import SigridWriteClient

from tests.conftest import (
    OBRA_ORIGEN,
    SettingsFalso,
    linea,
    linea_definida,
    linea_previa,
)
from tests.test_f030_pipeline_incidencias import ClienteEscribe, _inc
from tests.test_f044_pipeline_vinculados import (
    CUENTAS_VIN,
    HORAS_VIN,
    PRESUPUESTO_VIN,
    _ls_vin,
    _v,
)
from tests.test_f062_pipeline_rachas import ClienteRachas, _ejr
from tests.test_f062_pipeline_rachas import _inc as _inc_racha
from tests.test_f062_pipeline_rachas import _l as _l_racha

OBRA = ObraEntrada(codigo=OBRA_ORIGEN)
#: Nombres (desordenados a propósito: el orden lo pone el nombre).
ZAPATA, ALVAREZ, BUENO = "Zapata Ruiz, Ana", "Álvarez Gil, Eva", "bueno, Luis"
#: Partidas elegidas, hojas del presupuesto de origen del doble.
ENC = {"paride": 80001, "partida_cod": "CI.1.10"}
JEF = {"paride": 80002, "partida_cod": "CI.1.20"}


def _p(pos: int, *, reside: int = 900, hora: str | None = "HLPE",
       synckey: str | None = None, ide: int | None = None,
       hmoide: int = 777) -> PosicionLinea:
    return PosicionLinea(hmoide=hmoide, ide=ide if ide is not None else pos,
                         pos=pos, reside=reside, hora_codigo=hora,
                         synckey=synckey)


#: Una línea diaria de Administración: no es ancla de nadie.
AJENA_64 = _p(64, ide=1)


class ClientePos(ClienteEscribe):
    """`ClienteEscribe` (F-030: incidencias, alta del parte e `INSERT`
    localizables por `synckey`) con los vinculados de F-044, dos
    trabajadores más con `M*` (500 y 600) y las posiciones de cada parte
    (`pos`). `posiciones_de_partes` anota cada lectura; `escribir` deja
    cada `INSERT` en las posiciones de su parte y anota cada llamada."""

    def __init__(self, *, posiciones: dict | None = None,
                 partes_por_mes: dict | None = None, **kw: Any) -> None:
        super().__init__(**kw)
        self.partidas_origen = PRESUPUESTO_VIN
        self.horas = {**self.horas, **HORAS_VIN,
                      500: [HoraRecurso(7, "MOFI", None, 5000.0,
                                        caa_cod="00000.CIMO03")],
                      600: [HoraRecurso(8, "MPEO", None, 4000.0,
                                        caa_cod="00000.CIMO03")]}
        self.pos: dict[int, list[PosicionLinea]] = {
            int(h): list(v) for h, v in (
                posiciones if posiciones is not None
                else {777: [AJENA_64]}).items()}
        self.partes_por_mes = partes_por_mes or {}
        self.lecturas_pos: list[list[int]] = []
        self.llamadas: list[list[dict]] = []

    def cuentas_del_presupuesto(self, obra_ide):
        return dict(CUENTAS_VIN) if obra_ide == self.obra_origen.ide else {}

    def partes_del_periodo(self, obra_ide, ano, mes):
        if mes in self.partes_por_mes:
            return [self.partes_por_mes[mes]]
        return super().partes_del_periodo(obra_ide, ano, mes)

    def lineas_por_synckey(self, claves):
        """Como Sigrid: también la línea del parte que se editó y quedó con
        nuestra `synckey` (en el doble base solo están las insertadas)."""
        out = super().lineas_por_synckey(claves)
        for ls in self.lineas_parte:
            if ls.synckey in set(claves) and ls.synckey not in out:
                out[ls.synckey] = ls
        return out

    def posiciones_de_partes(self, hmoides):
        partes = sorted({int(h) for h in hmoides if h})
        self.lecturas_pos.append(partes)
        return {h: list(self.pos.get(h, [])) for h in partes}

    def escribir(self, statements):
        self.llamadas.append(list(statements))
        n = super().escribir(statements)
        for s in statements:
            if s["sql"] == "insert":
                kw = s["parameters"]
                self.pos.setdefault(int(kw["hmoide"]), []).append(
                    PosicionLinea(int(kw["hmoide"]),
                                  self.synckeys[kw["synckey"]].ide,
                                  int(kw["pos"]), int(kw["reside"]), None,
                                  kw["synckey"]))
        return n

    # --- ayudas de aserción --- #
    def por_pos(self, hmoide: int = 777) -> list[str]:
        """Las `synckey` nuevas del parte, en el orden de pantalla."""
        return [p.synckey for p in sorted(self.pos.get(hmoide, []),
                                          key=lambda x: x.pos)
                if (p.synckey or "").startswith("porcentajes:")]

    def pos_de(self) -> dict[str, int]:
        return {i["synckey"]: i["pos"] for i in self.inserts()}


def _ej(cli, lineas=(), incidencias=None, *, pisar=None, **ajustes):
    pipe = RegistroPipeline(cliente=cli, settings=SettingsFalso(**ajustes))
    kw = {} if incidencias is None else {"incidencias": list(incidencias)}
    return pipe.ejecutar(obra=OBRA, lineas=list(lineas),
                         pisar_claves=pisar or set(), **kw)


# ============================ Fase T (T3) ================================ #

def test_f079_r1_r3_tres_trabajadores_en_bloques_y_por_nombre():
    cli = ClientePos()
    _ej(cli, [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA, **ENC),
              linea(registro_id=2, recurso_ide=400, nombre=ALVAREZ, **JEF),
              linea(registro_id=3, recurso_ide=600, nombre=None, **ENC),
              linea(registro_id=4, recurso_ide=500, nombre=BUENO, **ENC),
              linea(registro_id=5, recurso_ide=200, nombre=ZAPATA,
                    porcentaje=0.3, **JEF)])
    assert cli.pos_de() == {"porcentajes:2": 128, "porcentajes:4": 192,
                            "porcentajes:1": 256, "porcentajes:5": 320,
                            "porcentajes:3": 384}
    assert cli.lecturas_pos[0] == [777]


def test_f079_r2_titular_vinculados_e_incidencias_de_cada_persona():
    cli = ClientePos()
    _ej(cli, [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA,
                    vinculados=_v(10, 11), **ENC),
              linea(registro_id=2, recurso_ide=400, nombre=ALVAREZ, **JEF)],
        [_inc(id=7, recurso_ide=200, paride=80001),
         _inc(id=8, recurso_ide=400, desde=12, hasta=14, paride=80002)])
    assert cli.por_pos() == [
        "porcentajes:2", "porcentajes:inc:8:ini", "porcentajes:inc:8:fin",
        "porcentajes:1", "porcentajes:vin:1:10", "porcentajes:vin:1:11",
        "porcentajes:inc:7:ini", "porcentajes:inc:7:fin"]
    pos = cli.pos_de()
    assert [pos[k] for k in cli.por_pos()] == [
        128, 192, 256, 320, 341, 362, 384, 448]


def test_f079_r2_incidencias_por_fecha_y_el_inicio_antes_que_el_fin():
    cli = ClientePos()
    _ej(cli, [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA, **ENC)],
        [_inc(id=3, recurso_ide=200, desde=20, hasta=22, paride=80001),
         _inc(id=9, recurso_ide=200, desde=5, hasta=5, paride=80001)])
    # Por fecha, no por `id`; la de un día, el inicio antes que su fin.
    assert cli.por_pos() == [
        "porcentajes:1", "porcentajes:inc:9:ini", "porcentajes:inc:9:fin",
        "porcentajes:inc:3:ini", "porcentajes:inc:3:fin"]


def test_f079_r2_el_titular_va_antes_aunque_su_registro_id_sea_mayor():
    """El titular va antes que sus incidencias por su grupo dentro del
    bloque, no porque su `registro_id` sea menor que la fecha de ellas
    (O2 de la review, E1)."""
    cli = ClientePos()
    _ej(cli, [linea(registro_id=99999999, recurso_ide=200, nombre=ZAPATA,
                    **ENC)],
        [_inc(id=7, recurso_ide=200, desde=5, hasta=9, paride=80001)])
    assert cli.por_pos() == ["porcentajes:99999999", "porcentajes:inc:7:ini",
                             "porcentajes:inc:7:fin"]


def test_f079_r2_las_incidencias_antes_que_el_cierre_de_la_persona():
    """Una incidencia de noviembre y el cierre del 31 de octubre (F-062),
    de la misma persona y en el mismo parte: incidencias y luego cierres
    (design §2.4), aunque el cierre tenga una fecha anterior (O2 de la
    review, E2). La misma fecha no se da: las incidencias son del mes que
    se registra y el cierre, del último día del anterior."""
    octubre = [_l_racha(51, 20261027, sk="porcentajes:inc:5:ini",
                        hmoide=777, parte="PT26/00251", obride=555001,
                        cenide=555101, paride=0, caaide=0, parte_emp=1)]
    cli = ClienteRachas(octubre)
    _ejr(cli, [_inc_racha(i=8, desde=3, hasta=4, mes=11)],
         lineas=[linea_definida(registro_id=1, mes=11)],
         contexto=ContextoRachas(cierres_recursos=[200]))
    assert [(i["reside"], i["synckey"]) for i in
            sorted(cli.inserts(), key=lambda i: i["pos"])] == [
        (200, "porcentajes:1"), (200, "porcentajes:inc:8:ini"),
        (200, "porcentajes:inc:8:fin"), (200, "porcentajes:inc:5:fin")]


def test_f079_r3_las_incidencias_sin_linea_toman_su_sitio_por_recurso():
    """Sin línea de % de esa persona en la petición, su bloque no tiene
    nombre: va detrás de los que lo tienen."""
    cli = ClientePos()
    _ej(cli, [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA, **ENC)],
        [_inc(id=8, recurso_ide=400, desde=12, hasta=14, paride=80002)])
    assert cli.por_pos() == ["porcentajes:1", "porcentajes:inc:8:ini",
                             "porcentajes:inc:8:fin"]


def test_f079_r4_persona_ya_en_el_parte_va_detras_de_su_ancla():
    posiciones = {777: [AJENA_64,
                        _p(128, ide=6001, reside=200, hora="MENC",
                           synckey="porcentajes:9"),
                        _p(640, ide=6002)]}
    cli = ClientePos(posiciones=posiciones)
    _ej(cli, [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA, **ENC),
              linea(registro_id=2, recurso_ide=400, nombre=ALVAREZ, **JEF)])
    assert cli.pos_de() == {"porcentajes:1": 192, "porcentajes:2": 704}


def test_f079_r4_ancla_por_su_vinculado_del_mismo_registro():
    posiciones = {777: [AJENA_64,
                        _p(300, ide=6003, reside=10, hora="OTEL",
                           synckey="porcentajes:vin:1:10"),
                        _p(400, ide=6004)]}
    cli = ClientePos(posiciones=posiciones)
    _ej(cli, [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA, **ENC)])
    assert cli.pos_de() == {"porcentajes:1": 350}


def test_f079_r5_sin_sitio_tras_su_ancla_va_al_final():
    posiciones = {777: [AJENA_64,
                        _p(128, ide=6001, reside=200, hora="MENC"),
                        _p(129, ide=6002)]}
    cli = ClientePos(posiciones=posiciones)
    _ej(cli, [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA, **ENC)])
    assert cli.pos_de() == {"porcentajes:1": 193}


def test_f079_r6_reserva_los_vinculados_del_titular_en_el_hueco():
    posiciones = {777: [AJENA_64,
                        _p(100, ide=6001, reside=200, hora="MENC"),
                        _p(200, ide=6002)]}
    cli = ClientePos(posiciones=posiciones)
    _ej(cli, [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA,
                    vinculados=_v(10, 11), **ENC),
              linea(registro_id=5, recurso_ide=200, nombre=ZAPATA,
                    porcentaje=0.3, **JEF)])
    # Pesos 3 (el 1 y sus dos vinculados) y 1 (el 5): 100 // 5 = 20.
    assert cli.pos_de() == {"porcentajes:1": 120, "porcentajes:5": 180,
                            "porcentajes:vin:1:10": 140,
                            "porcentajes:vin:1:11": 160}
    assert cli.por_pos() == ["porcentajes:1", "porcentajes:vin:1:10",
                             "porcentajes:vin:1:11", "porcentajes:5"]


def test_f079_r6_el_vinculado_al_cero_no_reserva():
    """El vinculado que edita su línea al 0 % no se inserta: no cuenta en
    la reserva del titular."""
    posiciones = {777: [AJENA_64,
                        _p(100, ide=6001, reside=200, hora="MENC"),
                        _p(102, ide=6002)]}
    cli = ClientePos(posiciones=posiciones,
                     lineas_parte=[_ls_vin(5201, 10, 0.0, paride=81001)])
    _ej(cli, [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA,
                    vinculados=_v(10), **ENC)])
    # Sin reserva cabe (2 // 2 = 1); con la del vinculado, no (2 // 3 = 0).
    assert cli.pos_de() == {"porcentajes:1": 101}
    assert [e["ide"] for e in cli.ediciones()] == [5201]
    # R15 en la fase V: el vinculado no se inserta, así que no hay lectura.
    assert cli.lecturas_pos == [[777]]


def test_f079_r9_cada_parte_con_sus_anclas_y_su_final():
    julio = ParteSigrid(777, "PT26/00251", 1)
    agosto = ParteSigrid(778, "PT26/00300", 1)
    posiciones = {777: [AJENA_64, _p(5000, ide=7001)],
                  778: [_p(64, ide=8001, hmoide=778),
                        _p(500, ide=8002, reside=400, hora="MJEFO",
                           hmoide=778),
                        _p(1000, ide=8003, hmoide=778)]}
    cli = ClientePos(posiciones=posiciones,
                     partes_por_mes={7: julio, 8: agosto})
    _ej(cli, [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA, **ENC),
              linea(registro_id=2, recurso_ide=400, nombre=ALVAREZ, **JEF),
              linea(registro_id=3, recurso_ide=400, nombre=ALVAREZ, mes=8,
                    **JEF),
              linea(registro_id=4, recurso_ide=200, nombre=ZAPATA, mes=8,
                    **ENC)])
    ins = {i["synckey"]: (i["hmoide"], i["pos"]) for i in cli.inserts()}
    assert ins == {"porcentajes:2": (777, 5064), "porcentajes:1": (777, 5128),
                   "porcentajes:3": (778, 564), "porcentajes:4": (778, 1064)}
    assert cli.lecturas_pos[0] == [777, 778]


def test_f079_r14_una_lectura_de_posiciones_por_fase():
    cli = ClientePos()
    _ej(cli, [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA,
                    vinculados=_v(10), **ENC),
              linea(registro_id=2, recurso_ide=400, nombre=ALVAREZ, **JEF)],
        [_inc(id=7, recurso_ide=200, paride=80001)])
    assert cli.lecturas_pos == [[777], [777]]


def test_f079_r15_si_todas_editan_no_se_leen_posiciones():
    cli = ClientePos(lineas_parte=[linea_previa(ide=410600, can=0.0,
                                                tot=0.0, paride=80001)])
    res = _ej(cli, [linea(registro_id=1, **ENC)])
    assert [e["editada"] for e in res.escritas] == [True]
    assert cli.lecturas_pos == [] and cli.inserts() == []


def test_f079_r15_sin_nada_que_escribir_no_se_leen_posiciones():
    previa = linea_previa(ide=6001, can=0.4, paride=80001,
                          synckey="porcentajes:1")
    cli = ClientePos(synckeys={"porcentajes:1": previa})
    res = _ej(cli, [linea(registro_id=1, **ENC)])
    assert res.ya_registradas == [1]
    assert cli.lecturas_pos == [] and cli.llamadas == []


def test_f079_r16_lectura_que_falla_no_escribe_nada_de_la_fase():
    class Falla(ClientePos):
        def posiciones_de_partes(self, hmoides):
            raise RuntimeError("sigrid-api devolvio una respuesta truncada")

    cli = Falla()
    with pytest.raises(RuntimeError, match="truncada"):
        _ej(cli, [linea(registro_id=1, recurso_ide=200, **ENC)])
    assert cli.llamadas == []


def test_f079_r16_lectura_que_falla_en_la_fase_v_no_escribe_vinculados():
    """La lectura de la fase V falla: el error sube, y solo queda la
    llamada de la fase T, sin ningún vinculado."""
    class FallaV(ClientePos):
        def posiciones_de_partes(self, hmoides):
            if self.lecturas_pos:
                raise RuntimeError("sigrid-api devolvio una respuesta truncada")
            return super().posiciones_de_partes(hmoides)

    cli = FallaV()
    with pytest.raises(RuntimeError, match="truncada"):
        _ej(cli, [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA,
                        vinculados=_v(10), **ENC)])
    assert cli.lecturas_pos == [[777]]
    assert [[s["parameters"]["synckey"] for s in ll if s["sql"] == "insert"]
            for ll in cli.llamadas] == [["porcentajes:1"]]


# ============================ Fase V (T4) ================================ #
#: Una línea de la persona 200 que copió Administración y que ya escribimos
#: (F-051 R15): la nuestra por `ide`, con la `synckey` de otro sistema.
SK_AJENA = "partes:2026-07-03:410931"


def test_f079_r7_vinculado_de_titular_editado_con_synckey_ajena():
    """La línea al 0 % se edita en su sitio y conserva su `synckey` ajena
    (F-051 D11): su ancla es su `ide`."""
    posiciones = {777: [AJENA_64,
                        _p(100, ide=410600, reside=200, hora="MENC",
                           synckey=SK_AJENA),
                        _p(300, ide=6002)]}
    cli = ClientePos(posiciones=posiciones, lineas_parte=[linea_previa(
        ide=410600, can=0.0, tot=0.0, paride=80001, synckey=SK_AJENA)])
    res = _ej(cli, [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA,
                          vinculados=_v(10), **ENC)])
    assert [(e["editada"], e["hmores_ide"]) for e in res.escritas] == [
        (True, 410600)]
    assert cli.pos_de() == {"porcentajes:vin:1:10": 164}
    assert cli.lecturas_pos == [[777]]          # solo la fase V inserta


def test_f079_r7_vinculado_de_titular_ya_registrado_por_su_ide():
    posiciones = {777: [AJENA_64,
                        _p(128, ide=6001, reside=200, hora="MENC",
                           synckey=SK_AJENA),
                        _p(640, ide=6002)]}
    cli = ClientePos(posiciones=posiciones, lineas_parte=[linea_previa(
        ide=6001, can=0.4, tot=3600.0, paride=80001, synckey=SK_AJENA)])
    res = _ej(cli, [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA,
                          hmores_ide=6001, vinculados=_v(11, 10), **ENC)])
    assert res.ya_registradas == [1]
    # Detrás de su titular y por `recurso_ide`: 512 // 3 = 170 > 64.
    assert cli.pos_de() == {"porcentajes:vin:1:10": 192,
                            "porcentajes:vin:1:11": 256}


def test_f079_r7_vinculado_tras_sus_vinculados_ya_escritos():
    previa = linea_previa(ide=6001, can=0.4, paride=80001,
                          synckey="porcentajes:1")
    posiciones = {777: [AJENA_64,
                        _p(128, ide=6001, reside=200, hora="MENC",
                           synckey="porcentajes:1"),
                        _p(150, ide=6003, reside=10, hora="OTEL",
                           synckey="porcentajes:vin:1:10"),
                        _p(250, ide=6002)]}
    cli = ClientePos(posiciones=posiciones,
                     synckeys={"porcentajes:1": previa})
    _ej(cli, [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA,
                    vinculados=_v(11), **ENC)])
    assert cli.pos_de() == {"porcentajes:vin:1:11": 200}


def test_f079_r7_sin_sitio_tras_su_titular_va_al_final():
    previa = linea_previa(ide=6001, can=0.4, paride=80001,
                          synckey="porcentajes:1")
    posiciones = {777: [AJENA_64,
                        _p(128, ide=6001, reside=200, hora="MENC",
                           synckey="porcentajes:1"),
                        _p(130, ide=6002)]}
    cli = ClientePos(posiciones=posiciones,
                     synckeys={"porcentajes:1": previa})
    _ej(cli, [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA,
                    vinculados=_v(10, 11), **ENC)])
    assert cli.pos_de() == {"porcentajes:vin:1:10": 194,
                            "porcentajes:vin:1:11": 258}


def test_f079_r3_vinculados_al_final_por_la_persona_de_su_titular():
    """Titulares ya registrados sin línea en el parte leído: sus vinculados
    van al final, por el nombre de la persona y no por `registro_id`."""
    cli = ClientePos(synckeys={
        "porcentajes:1": linea_previa(ide=6001, can=0.4, paride=80001,
                                      synckey="porcentajes:1"),
        "porcentajes:2": linea_previa(ide=6002, reside=400, horide=6,
                                      hora_codigo="MJEFO", can=0.4,
                                      paride=80002,
                                      synckey="porcentajes:2")})
    _ej(cli, [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA,
                    vinculados=_v(10), **ENC),
              linea(registro_id=2, recurso_ide=400, nombre=ALVAREZ,
                    vinculados=_v(10), **JEF)])
    assert cli.pos_de() == {"porcentajes:vin:2:10": 128,
                            "porcentajes:vin:1:10": 192}


# ===================== Lo que no se toca (T5) ============================ #


def _caso_completo() -> tuple[ClientePos, list, list]:
    """Una petición que edita (la línea al 0 % del 200, F-051) e inserta
    titulares, vinculados e incidencias."""
    posiciones = {777: [AJENA_64,
                        _p(100, ide=410600, reside=200, hora="MENC"),
                        _p(500, ide=6002)]}
    cli = ClientePos(posiciones=posiciones, lineas_parte=[
        linea_previa(ide=410600, can=0.0, tot=0.0, paride=80001)])
    lineas = [linea(registro_id=1, recurso_ide=200, nombre=ZAPATA,
                    vinculados=_v(10), **ENC),
              linea(registro_id=5, recurso_ide=200, nombre=ZAPATA,
                    porcentaje=0.3, **JEF),
              linea(registro_id=2, recurso_ide=400, nombre=ALVAREZ,
                    vinculados=_v(11), **JEF)]
    return cli, lineas, [_inc(id=7, recurso_ide=200, paride=80001)]


def test_f079_r10_r11_lo_existente_conserva_ide_y_pos():
    cli, lineas, incidencias = _caso_completo()
    antes = {p.ide: p.pos for p in cli.pos[777]}
    res = _ej(cli, lineas, incidencias)
    # R11: la línea al 0 % se edita en su sitio: mismo `ide`, sin `pos`.
    assert [(e["registro_id"], e["editada"], e.get("hmores_ide"))
            for e in res.escritas][:1] == [(1, True, 410600)]
    assert [e["ide"] for e in cli.ediciones()] == [410600]
    # R10: ninguna sentencia que no sea un INSERT lleva `pos`.
    for s in (s for x in cli.llamadas for s in x):
        assert ("pos" in s["parameters"]) == (s["sql"] == "insert"), s
    despues = {p.ide: p.pos for p in cli.pos[777]}
    assert {i: despues[i] for i in antes} == antes
    # Lo nuevo de esa persona va tras su ancla (R4, R7), no al final.
    assert cli.pos_de() == {
        "porcentajes:5": 164, "porcentajes:inc:7:ini": 228,
        "porcentajes:inc:7:fin": 292, "porcentajes:vin:1:10": 132,
        "porcentajes:2": 564, "porcentajes:vin:2:11": 628}


def test_f079_r10_ningun_update_del_cliente_lleva_pos():
    cli = SigridWriteClient(base_url="http://sigrid.invalid",
                            function_key="sin-clave", database="ruesma")
    guarda = {"ide": 1, "reside": 200, "can_leido": 0.0, "synckey_leida": None}
    sentencias = [
        cli.stmt_editar_linea(**guarda, horide=5, can=0.4, pre=1.0,
                              paride=1, caaide=1, fecha_int=20260731,
                              synckey="porcentajes:1", tex="x"),
        cli.stmt_editar_linea(**guarda, horide=5, can=0.4, pre=1.0,
                              paride=1, caaide=1, fecha_int=20260731,
                              synckey="porcentajes:1", tex=None, hora="OTEL"),
        cli.stmt_poner_a_cero(**guarda),
        cli.stmt_editar_fecha_incidencia(
            ide=1, reside=200, hora_codigo="CIV", synckey_leida=None,
            fecha_int=20260705, fec_leida=20260704),
        cli.stmt_editar_tex(**guarda, tex="x", obride=3)]
    for s in sentencias:
        sql = " ".join(s["sql"].split()).lower()
        assert sql.startswith("update hmores set "), sql
        assert not re.search(r"\bpos\b", sql), sql


def test_f079_r12_misma_synckey_y_campos_clave_sin_pos():
    assert CAMPOS_CLAVE == ("recurso", "periodo", "hora", "paride")
    cli, lineas, incidencias = _caso_completo()
    _ej(cli, lineas, incidencias)
    assert sorted(cli.pos_de()) == sorted([
        "porcentajes:5", "porcentajes:2", "porcentajes:inc:7:ini",
        "porcentajes:inc:7:fin", "porcentajes:vin:1:10",
        "porcentajes:vin:2:11"])
    assert cli.ediciones()[0]["synckey"] == "porcentajes:1"


def test_f079_r12_registrar_otra_vez_no_inserta_ni_mueve_nada():
    """Titulares (uno editado) y vinculados. Las incidencias se reconocen
    por la traza que guarda la api (F-030), que este doble no simula."""
    cli, lineas, _ = _caso_completo()
    _ej(cli, lineas)
    posiciones = {p.ide: p.pos for p in cli.pos[777]}
    lecturas, llamadas = len(cli.lecturas_pos), len(cli.llamadas)
    res = _ej(cli, lineas)
    assert sorted(res.ya_registradas) == [1, 2, 5]
    assert cli.lecturas_pos[lecturas:] == []
    assert [s for x in cli.llamadas[llamadas:] for s in x] == []
    assert {p.ide: p.pos for p in cli.pos[777]} == posiciones


def test_f079_r13_ningun_delete():
    cli, lineas, incidencias = _caso_completo()
    res = _ej(cli, lineas, incidencias)
    assert cli.borrados() == [] and res.borradas == 0
    assert not any("DELETE" in str(s["sql"]).upper()
                   for x in cli.llamadas for s in x)
    assert cli.ediciones() != [] and cli.inserts() != []


# ======================= R17 · el mismo contrato ======================== #
CLAVES_EJECUTAR = {
    "ok", "obra_destino", "forzada_pruebas", "partes", "escritas",
    "omitidas", "ya_registradas", "pisadas", "borradas", "editadas",
    "a_cero", "ya_registradas_ide", "pendientes_confirmacion", "error",
    "tex_actualizadas", "incidencias", "vinculados"}
CLAVES_PREFLIGHT = {
    "ok", "obra_destino", "obra_postventa", "capitulo_postventa",
    "partidas_obra", "partidas_postventa", "forzada_pruebas", "partes",
    "acciones", "conflictos", "resumen", "incidencias", "vinculados"}
CLAVES_ESCRITA = {"registro_id", "hmoide", "parte_cod", "obra_cod",
                  "destino", "hora_codigo", "partida_cod", "caa_cod", "can",
                  "pre", "tot", "editada", "hmores_ide"}


def _claves(x) -> set[str]:
    """Todas las claves de un JSON, a cualquier profundidad."""
    if isinstance(x, dict):
        return set(x) | {k for v in x.values() for k in _claves(v)}
    if isinstance(x, list):
        return {k for v in x for k in _claves(v)}
    return set()


def test_f079_r17_mismas_respuestas_y_ninguna_pos(monkeypatch):
    from types import SimpleNamespace

    from fastapi.testclient import TestClient
    from interface_adapters.api import app as modulo_app

    from tests.test_f050_endpoint_propuesta import AJUSTES

    cli = ClientePos()
    monkeypatch.setattr(modulo_app, "SigridWriteClient", lambda **kw: cli)
    c = TestClient(modulo_app.build_app(
        SimpleNamespace(**AJUSTES, sigrid_lecturas_paralelas=4,
                        incidencias_meses_atras=12)))
    cuerpo = {"obra": {"codigo": OBRA_ORIGEN}, "lineas": [
        {"registro_id": 1, "ano": 2026, "mes": 7, "porcentaje": 0.4,
         "recurso_ide": 200, "nombre": ZAPATA, "empresa": 1, **ENC,
         "vinculados": [{"recurso_ide": 10, "tipo": "TF", "cod": "TF-10",
                         "paride": 81001, "partida_cod": "CICO13"}]},
        {"registro_id": 2, "ano": 2026, "mes": 7, "porcentaje": 0.4,
         "recurso_ide": 400, "nombre": ALVAREZ, "empresa": 1, **JEF}],
        "incidencias": [{"id": 7, "recurso_ide": 200, "empresa": 1,
                         "codigo": "CIV", "ano": 2026, "mes": 7,
                         "desde": 5, "hasta": 9, "paride": 80001}]}
    pre = c.post("/api/registro/preflight", json=cuerpo).json()
    assert set(pre) == CLAVES_PREFLIGHT
    eje = c.post("/api/registro/ejecutar", json=cuerpo).json()
    assert set(eje) == CLAVES_EJECUTAR
    assert [set(e) for e in eje["escritas"]] == [CLAVES_ESCRITA] * 2
    for respuesta in (pre, eje):
        assert not {k for k in _claves(respuesta)
                    if k == "pos" or k.startswith("posicion")}
    # Y sí se agrupó: el titular, su vinculado y sus incidencias, juntos.
    assert cli.por_pos() == [
        "porcentajes:2", "porcentajes:1", "porcentajes:vin:1:10",
        "porcentajes:inc:7:ini", "porcentajes:inc:7:fin"]


def test_f079_r17_sin_variable_nueva_paso_pos_sigue():
    from config.settings import Settings

    assert [k for k in Settings.model_fields
            if "pos" in k.split("_")] == ["paso_pos"]
    assert Settings.model_fields["paso_pos"].alias == "PASO_POS"
    assert Settings.model_fields["paso_pos"].default == 64


def test_f079_r3_la_linea_sin_recurso_no_es_una_persona():
    """La línea omitida «sin recurso» no da nombre ni registros a nadie
    (ni rompe la fase T)."""
    cli = ClientePos()
    res = _ej(cli, [linea(registro_id=9, recurso_ide=None, nombre="Abad",
                          **ENC),
                    linea(registro_id=1, recurso_ide=200, nombre=ZAPATA,
                          **ENC)])
    assert [o["registro_id"] for o in res.omitidas] == [9]
    assert cli.pos_de() == {"porcentajes:1": 128}
