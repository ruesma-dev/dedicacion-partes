# tests/test_f090_orden_delegacion.py
"""F-090 · En el parte de delegación, cada obra va seguida y al final
(design §2 y §3; ARCHITECTURE.md#regla-orden, «El parte de delegación, por
obra»).

El parte de delegación del año (F-053) junta todas las obras y los meses:
ahí un titular no va junto a su ancla, va al final con los suyos (R1-R6,
R12, R15). Lo demás sigue como en F-079 (R7-R11, R13, R14, R16).

`ClienteF090` es el doble de F-053 (las sentencias, del cliente real) con la
memoria de posiciones de F-079: cada `INSERT` queda en ella y la fase
siguiente lo ve. Tres obras con su `CP.7`. Sin red ni BBDD; los `ide` son
inventados y los delegados, `A` y `B` (sin nombres reales).
"""
from __future__ import annotations

import pytest
from application.pipelines.registro_pipeline import RegistroPipeline
from domain.models.registro_models import (
    ContextoRachas,
    HoraRecurso,
    IncidenciaEntrada,
    LineaIncidenciaSigrid,
    LineaSigrid,
    ObraEntrada,
    ParteSigrid,
    PartidaValida,
    PosicionLinea,
    VinculadoEntrada,
)

from tests import test_f053_pipeline as f053
from tests.test_f053_pipeline import (
    DELEG_RES,
    EMP,
    OTRO,
    REG,
    A,
    B,
    ClienteF053,
    SettingsF053,
)

#: Las tres obras, por código, y la partida de delegación de cada una.
OBRA1 = ObraEntrada(ide=7691, codigo="7691")
OBRA2 = ObraEntrada(ide=7702, codigo="7702")
OBRA3 = ObraEntrada(ide=7725, codigo="7725")
PARIDE = {7691: 76917, 7702: 77027, 7725: 77257}
#: Recursos vinculados de A, de B y la caja que llega después.
VA1, VA2, VB1, CAJA = 701, 702, 703, 704
#: B va antes que A: el orden dentro de una obra lo pone el nombre.
NOMBRE = {A: "Delegado Z", B: "Delegado B", OTRO: "Encargado M"}
HORA_DE = {11: "MDEL", 12: "MENC", 13: "OTEL", 21: "CIV", 22: "CIZ"}
#: El parte de delegación de 2026 y el mensual de la obra 1.
DELEG, MENSUAL = 109, 791


@pytest.fixture(autouse=True)
def _maestros(monkeypatch):
    """Las obras, partidas y horas de este fichero, en el doble de F-053."""
    for o in (OBRA1, OBRA2, OBRA3):
        monkeypatch.setitem(f053.OBRAS, o.codigo,
                            f053._obra(o.ide, o.codigo, o.ide * 10))
        p = PARIDE[o.ide]
        monkeypatch.setitem(f053.PARTIDAS, p, PartidaValida(
            p, o.ide, "CP.7", "COSTES ESTRUCTURA. DELEGACIÓN", True, True,
            f"{o.codigo}.CP0007"))
    monkeypatch.setitem(f053.PARTIDAS, 76911, PartidaValida(
        76911, 7691, "CI.1.1", "ENCARGADO", True, True, "7691.CI0001"))
    for v in (VA1, VA2, VB1, CAJA):
        monkeypatch.setitem(f053.HORAS, v, [HoraRecurso(
            13, "OTEL", None, 100.0, caa_cod="X.CICO13", defecto=True)])


class ClienteF090(ClienteF053):
    """`ClienteF053` con la `pos` de cada línea (`pos`, por parte). Anota
    cada lectura de posiciones; `al_leer` deja que otra persona toque el
    parte justo antes de una, y `falla_v` corta la fase de vinculados."""

    def __init__(self, partes=None, previas=(), *, leidas=(), **kw):
        super().__init__(partes if partes is not None else _partes(), **kw)
        self.pos: dict[int, list[PosicionLinea]] = {}
        self.lecturas_pos: list[list[int]] = []
        self.leidas = list(leidas)
        self.al_leer = None
        self.falla_v = False
        for p, ls in previas:
            self.pos.setdefault(p.hmoide, []).append(p)
            self.lineas.setdefault(p.hmoide, []).append(ls)

    def incidencias_en_ventana(self, resides, *a, **k):
        return [x for x in self.leidas if x.reside in set(resides)]

    def posiciones_de_partes(self, hmoides):
        partes = sorted({int(h) for h in hmoides if h})
        self.lecturas_pos.append(partes)
        if self.al_leer:
            self.al_leer(self, len(self.lecturas_pos))
        return {h: list(self.pos.get(h, [])) for h in partes}

    def escribir(self, statements):
        inserts = [s["parameters"] for s in statements
                   if s["sql"].startswith("INSERT INTO hmores")]
        if self.falla_v and any(":vin:" in p[15] for p in inserts):
            raise RuntimeError("sigrid-api no responde")
        n = super().escribir(statements)
        por_sk = {ls.synckey: ls for _h, ls in self._todas()}
        for p in inserts:
            ls = por_sk[p[15]]
            ls.hora_codigo = HORA_DE[p[7]]
            self.pos.setdefault(p[0], []).append(PosicionLinea(
                p[0], ls.ide, p[5], p[1], ls.hora_codigo, p[15]))
        return n

    # --- ayudas de aserción --- #
    def foto(self, hmoide: int = DELEG) -> dict[int, int]:
        return {p.ide: p.pos for p in self.pos.get(hmoide, [])}

    def dibujo(self, hmoide: int = DELEG) -> list[tuple[str, int]]:
        """El parte como lo enseña Sigrid, por `pos`: `T1` es el titular del
        registro 1, `v1` uno de sus vinculados, `prev` lo que ya había y, en
        las incidencias, su `synckey` sin prefijo."""
        return [(_etiqueta(p), p.pos) for p in sorted(
            self.pos.get(hmoide, []), key=lambda x: (x.pos, x.ide))]

    def nuevas(self, hmoide: int = DELEG) -> list[tuple[str, int]]:
        return [x for x in self.dibujo(hmoide) if x[0] != "prev"]


def _etiqueta(p: PosicionLinea) -> str:
    sk = (p.synckey or "").removeprefix("porcentajes:")
    if p.ide < 5000 or not sk:          # las del doble empiezan en 5001
        return "prev"
    if sk.startswith("vin:"):
        return f"v{sk.split(':')[1]}"
    return f"T{sk}" if sk.isdigit() else sk


def _partes(*, sin_delegacion: bool = False) -> dict:
    partes = {DELEG: (496, 2026, 12, f053.DELEG26),
              MENSUAL: (OBRA1.ide, 2026, 11, ParteSigrid(
                  MENSUAL, "PT26/00791", REG, "Parte OBRA 7691"))}
    if sin_delegacion:
        del partes[DELEG]
    return partes


def _prev(ide: int, pos: int, reside: int = A, *, hora: str = "MDEL",
          sk: str | None = None, mes: int = 10, obride: int = 694,
          can: float = 0.2, paride: int = 6947, hmoide: int = DELEG
          ) -> tuple[PosicionLinea, LineaSigrid]:
    """Una línea que ya estaba en el parte (`ide` < 5000)."""
    horide = next(h for h, c in HORA_DE.items() if c == hora)
    return (PosicionLinea(hmoide, ide, pos, reside, hora, sk),
            LineaSigrid(ide=ide, reside=reside,
                        fecha_int=20260030 + mes * 100, horide=horide,
                        hora_codigo=hora, can=can, tot=can * 1000,
                        synckey=sk, paride=paride, obride=obride, ano=2026,
                        mes=mes))


def _meses_anteriores() -> list:
    """Dos bloques de A, de seis líneas y hasta la `pos` 384: septiembre, de
    esta plataforma, y octubre, de Administración (sin `synckey`)."""
    return [_prev(1001, 64, sk="porcentajes:91", mes=9),
            _prev(1002, 128, VA1, hora="OTEL", mes=9,
                  sk=f"porcentajes:vin:91:{VA1}"),
            _prev(1003, 192, VA2, hora="OTEL", mes=9,
                  sk=f"porcentajes:vin:91:{VA2}"),
            _prev(1004, 256), _prev(1005, 320, VA1, hora="OTEL"),
            _prev(1006, 384, VA2, hora="OTEL")]


def _vin(*recursos: int) -> list[VinculadoEntrada]:
    return [VinculadoEntrada(recurso_ide=r, tipo="TF", cod=f"TF{r}")
            for r in recursos]


def _l(registro_id: int, obra: ObraEntrada, recurso: int = A, vin=(), **kw):
    return f053.linea(registro_id, recurso, **{
        "nombre": NOMBRE[recurso], "propuesta_paride": PARIDE[obra.ide],
        "vinculados": _vin(*vin), **kw})


def _encargado(registro_id: int, vin=()):
    """Un trabajador normal de la obra 1: va a su parte mensual."""
    return _l(registro_id, OBRA1, OTRO, vin, propuesta_paride=76911,
              propuesta_cod="CI.1.1", propuesta_metodo="auto_x")


def _ej(cli, obra, *lineas, incidencias=None, contexto=None, pisar=(), **kw):
    """Una petición: `ejecutar` de UNA obra, como las hace la api."""
    pipe = RegistroPipeline(cliente=cli, settings=SettingsF053(**kw),
                            contexto=contexto)
    extra = {} if incidencias is None else {"incidencias": list(incidencias)}
    return pipe.ejecutar(obra=obra, lineas=list(lineas),
                         pisar_claves=set(pisar), **extra)


def _tres_obras(cli, **kw) -> None:
    """El caso de R3: A en las tres obras y B en la segunda."""
    _ej(cli, OBRA1, _l(1, OBRA1, vin=(VA1, VA2)), **kw)
    _ej(cli, OBRA2, _l(2, OBRA2, vin=(VA1, VA2)),
        _l(3, OBRA2, B, vin=(VB1,)), **kw)
    _ej(cli, OBRA3, _l(4, OBRA3, vin=(VA1, VA2)), **kw)


# ====================== Lo que cambia (T1): R1-R6 ======================== #

@pytest.mark.parametrize("previa", [
    pytest.param({"mes": 10}, id="otro_mes_sin_synckey"),
    pytest.param({"mes": 10, "sk": "porcentajes:91"}, id="otro_mes_nuestra"),
    pytest.param({"mes": 11}, id="otra_obra_sin_synckey"),
    pytest.param({"mes": 11, "sk": "porcentajes:91"}, id="otra_obra_nuestra"),
])
def test_f090_r1_el_titular_al_final_aunque_ya_tenga_lineas(previa):
    cli = ClienteF090(previas=[_prev(1001, 128, **previa),
                               _prev(1002, 640, 999, hora="OTEL")])
    _ej(cli, OBRA1, _l(1, OBRA1, vin=(VA1,)))
    assert cli.dibujo() == [("prev", 128), ("prev", 640), ("T1", 704),
                            ("v1", 768)]


def test_f090_r1_dos_lineas_de_un_delegado_van_seguidas_al_final():
    """La normal y la de postventa de la misma obra: una sola petición."""
    cli = ClienteF090(previas=_meses_anteriores())
    _ej(cli, OBRA1, _l(2, OBRA1, es_postventa=True, propuesta_paride=9007),
        _l(1, OBRA1, vin=(VA1,)))
    assert cli.nuevas() == [("T1", 448), ("v1", 480), ("T2", 512)]


def test_f090_r2_dos_delegados_por_nombre_y_cada_uno_con_los_suyos():
    cli = ClienteF090(previas=[
        _prev(1001, 64), _prev(1002, 128, VA1, hora="OTEL"),
        _prev(1003, 192, B), _prev(1004, 256, VB1, hora="OTEL")])
    _ej(cli, OBRA1, _l(1, OBRA1, vin=(VA1, VA2)), _l(2, OBRA1, B, vin=(VB1,)))
    assert cli.nuevas() == [("T2", 320), ("v2", 352), ("T1", 384),
                            ("v1", 448), ("v1", 512)]


def test_f090_r3_cada_obra_seguida_y_detras_de_los_meses_anteriores():
    cli = ClienteF090(previas=_meses_anteriores())
    antes = cli.foto()
    _tres_obras(cli)
    assert cli.dibujo()[3:] == [
        ("prev", 256), ("prev", 320), ("prev", 384),
        ("T1", 448), ("v1", 512), ("v1", 576),
        ("T3", 640), ("v3", 672), ("T2", 704), ("v2", 768), ("v2", 832),
        ("T4", 896), ("v4", 960), ("v4", 1024)]
    despues = cli.foto()
    assert {i: despues[i] for i in antes} == antes


def test_f090_r4_el_parte_recien_creado_desde_la_primera_linea():
    cli = ClienteF090(_partes(sin_delegacion=True))
    r = _ej(cli, OBRA1, _l(1, OBRA1, vin=(VA1, VA2)),
            _l(2, OBRA1, B, vin=(VB1,)))
    (p,) = [x for x in r.partes if x.delegacion]
    assert p.creado is True
    assert cli.nuevas(p.ide) == [("T2", 64), ("v2", 96), ("T1", 128),
                                 ("v1", 192), ("v1", 256)]


def test_f090_r4_el_parte_que_otro_crea_a_la_vez_tambien_al_final():
    """El `ide` del parte se conoce tras el alta (F-053 R6): si lo creó otra
    persona y ya puso líneas de A, lo nuevo va igualmente al final."""
    cli = ClienteF090(_partes(sin_delegacion=True), alta_ajena=True,
                      previas=[_prev(1001, 64, hmoide=5001),
                               _prev(1002, 640, 999, hora="OTEL",
                                     hmoide=5001)])
    r = _ej(cli, OBRA1, _l(1, OBRA1))
    (p,) = [x for x in r.partes if x.delegacion]
    assert (p.ide, p.creado) == (5001, False)
    assert cli.nuevas(5001) == [("T1", 704)]


def test_f090_r5_una_obra_nueva_al_final_aunque_su_codigo_sea_menor():
    cli = ClienteF090(previas=_meses_anteriores())
    _ej(cli, OBRA2, _l(2, OBRA2, vin=(VA1,)))
    _ej(cli, OBRA3, _l(3, OBRA3, vin=(VA1,)))
    _ej(cli, OBRA1, _l(1, OBRA1, vin=(VA1,)))
    assert cli.nuevas() == [("T2", 448), ("v2", 512), ("T3", 576),
                            ("v3", 640), ("T1", 704), ("v1", 768)]


def test_f090_r6_otro_delegado_de_una_obra_ya_registrada_al_final():
    """B, que ya tiene líneas en el parte, entra en la obra 1 más tarde."""
    cli = ClienteF090(previas=[_prev(1001, 64, B),
                               _prev(1002, 128, VB1, hora="OTEL")])
    _ej(cli, OBRA1, _l(1, OBRA1, vin=(VA1,)))
    _ej(cli, OBRA2, _l(2, OBRA2, vin=(VA1,)))
    r = _ej(cli, OBRA1, _l(1, OBRA1, vin=(VA1,)), _l(5, OBRA1, B, vin=(VB1,)))
    assert r.ya_registradas == [1]
    assert cli.nuevas() == [("T1", 192), ("v1", 256), ("T2", 320),
                            ("v2", 384), ("T5", 448), ("v5", 512)]


def test_f090_r6_otra_linea_del_mismo_delegado_al_final():
    cli = ClienteF090(previas=_meses_anteriores())
    _ej(cli, OBRA1, _l(1, OBRA1, vin=(VA1,)))
    _ej(cli, OBRA2, _l(2, OBRA2, vin=(VA1,)))
    _ej(cli, OBRA1, _l(1, OBRA1, vin=(VA1,)),
        _l(5, OBRA1, es_postventa=True, propuesta_paride=9007, vin=(VA2,)))
    assert cli.nuevas() == [("T1", 448), ("v1", 512), ("T2", 576),
                            ("v2", 640), ("T5", 704), ("v5", 768)]


def test_f090_r6_titular_borrado_a_mano_y_registrado_otra_vez():
    """Al final; sus vinculados, que siguen en Sigrid, no se mueven."""
    cli = ClienteF090()
    _ej(cli, OBRA1, _l(1, OBRA1, vin=(VA1,)))
    _ej(cli, OBRA2, _l(2, OBRA2, vin=(VA1,)))
    cli.pos[DELEG] = [p for p in cli.pos[DELEG]
                      if p.synckey != "porcentajes:1"]
    cli.lineas[DELEG] = [x for x in cli.lineas[DELEG]
                         if x.synckey != "porcentajes:1"]
    _ej(cli, OBRA1, _l(1, OBRA1, vin=(VA1,)))
    assert cli.nuevas() == [("v1", 128), ("T2", 192), ("v2", 256),
                            ("T1", 320)]


# ================= R12 · incidencias en el parte de delegación =========== #

def _inicio(ide: int, fec: int) -> LineaIncidenciaSigrid:
    """Un `CIV` de A, sin `CIZ`, que Administración puso en el parte de
    delegación: la racha se cierra en ese parte (F-062 R5 y R12)."""
    return LineaIncidenciaSigrid(
        ide, A, fec, "CIV", None, "PT26/00109", can=0.0, hmoide=DELEG,
        parte_est=REG, obride=7691, cenide=76910, paride=76917, caaide=0,
        parte_emp=EMP)


def _con_inicio(fec: int) -> list:
    return [_prev(1001, 64), _prev(1002, 128, VA1, hora="OTEL"),
            _prev(1003, 192, hora="CIV", can=0.0, mes=fec // 100 % 100),
            _prev(1004, 640, 999, hora="OTEL")]


def _civ(desde: int, hasta: int) -> IncidenciaEntrada:
    return IncidenciaEntrada(id=7, recurso_ide=A, empresa=EMP, codigo="CIV",
                             ano=2026, mes=11, desde=desde, hasta=hasta,
                             obra_ide=OBRA1.ide)


def test_f090_r12_el_ciz_va_al_final_en_el_bloque_de_su_persona():
    cli = ClienteF090(previas=_con_inicio(20261102),
                      leidas=[_inicio(1003, 20261102)])
    _ej(cli, OBRA1, _l(1, OBRA1, vin=(VA1, VA2)), incidencias=[_civ(3, 5)])
    assert cli.nuevas() == [("T1", 704), ("v1", 725), ("v1", 746),
                            ("inc:7:fin", 768)]


def test_f090_r12_el_cierre_de_racha_va_al_final_en_su_bloque():
    cli = ClienteF090(previas=_con_inicio(20261026),
                      leidas=[_inicio(1003, 20261026)])
    _ej(cli, OBRA1, _l(1, OBRA1, vin=(VA1, VA2)), incidencias=[],
        contexto=ContextoRachas(cierres_recursos=[A]))
    assert [p for _, p in cli.nuevas()] == [704, 725, 746, 768]
    assert [e for e, _ in cli.nuevas()][:3] == ["T1", "v1", "v1"]
    assert cli.insertadas()[1][7] == 22                 # el cierre, un CIZ


def test_f090_r12_el_ciz_con_el_titular_ya_registrado():
    """El parte de delegación consta en la petición aunque su titular salga
    «ya registrada» (design §2)."""
    cli = ClienteF090(previas=[
        *_con_inicio(20261102),
        _prev(1005, 704, sk="porcentajes:1", mes=11, obride=7691,
              paride=76917),
        _prev(1006, 900, 999, hora="OTEL")],
        leidas=[_inicio(1003, 20261102)])
    r = _ej(cli, OBRA1, _l(1, OBRA1), incidencias=[_civ(3, 5)])
    assert r.ya_registradas == [1]
    assert cli.nuevas() == [("inc:7:fin", 964)]


# ======================= R15 · modo pruebas ============================== #

def _partes_pruebas() -> dict:
    return {DELEG: (496, 2026, 12, f053.DELEG26),
            410: (404, 2026, 12, ParteSigrid(
                410, "PT26/00410", REG, f"{DELEG_RES} (PRUEBA-PORC)")),
            411: (404, 2026, 11, ParteSigrid(
                411, "PT26/00411", REG, "Parte OBRA 0404 (PRUEBA-PORC)"))}


def test_f090_r15_en_pruebas_el_de_la_0404_por_obra_y_su_mensual_igual():
    cli = ClienteF090(_partes_pruebas(), previas=[
        _prev(1001, 64, hmoide=410, obride=404),
        _prev(1002, 128, VA1, hora="OTEL", hmoide=410, obride=404),
        _prev(2001, 64, OTRO, hora="MENC", hmoide=411, obride=404),
        _prev(2002, 640, 999, hora="OTEL", hmoide=411, obride=404)])
    _tres_obras(cli, pruebas=True)
    _ej(cli, OBRA1, _encargado(6), pruebas=True)
    assert cli.nuevas(410) == [
        ("T1", 192), ("v1", 256), ("v1", 320),
        ("T3", 384), ("v3", 416), ("T2", 448), ("v2", 512), ("v2", 576),
        ("T4", 640), ("v4", 704), ("v4", 768)]
    # Su parte mensual, con F-079: detrás del ancla de esa persona.
    assert cli.nuevas(411) == [("T6", 128)]
    assert cli.pos.get(DELEG) is None                   # el de GG, intacto
