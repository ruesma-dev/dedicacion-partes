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

from typing import Any

import pytest
from application.pipelines.registro_pipeline import RegistroPipeline
from domain.models.registro_models import (
    HoraRecurso,
    ObraEntrada,
    ParteSigrid,
    PosicionLinea,
)

from tests.conftest import OBRA_ORIGEN, SettingsFalso, linea, linea_previa
from tests.test_f030_pipeline_incidencias import ClienteEscribe, _inc
from tests.test_f044_pipeline_vinculados import (
    CUENTAS_VIN,
    HORAS_VIN,
    PRESUPUESTO_VIN,
    _ls_vin,
    _v,
)

OBRA = ObraEntrada(codigo=OBRA_ORIGEN)
#: Nombres (desordenados a propósito: el orden lo pone el nombre).
ZAPATA, ALVAREZ, BUENO = "Zapata Ruiz, Ana", "Álvarez Gil, Eva", "bueno, Luis"
#: Partidas elegidas, hojas del presupuesto de origen del doble.
ENC = dict(paride=80001, partida_cod="CI.1.10")
JEF = dict(paride=80002, partida_cod="CI.1.20")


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
