# tests/test_f084_viajes.py
"""F-084 · T5 (R11-R17, R20): la partida de un viaje vinculado
(`application/services/reglas_vinculados.py` y el paso `proponer` de
`registro_vinculados.py`; design §4).

- R11: los demás vinculados siguen como en F-068, con R3 y R5.
- R12-R15: sin elegida, sin historial y con el titular en `CI*`, un `VIAJE`
  va a la partida de viajes de la obra; varias, a la única del CI.4; sin
  ella, con su titular; sin partida del titular, a la de vehículos.
- R16: nunca por su cuenta, su nombre ni el CI.4 de F-068; postventa, VAR y
  titular fuera de `CI*`, con el titular (F-044 R17).
- R17: al registrar, la propuesta guardada `viaje` es propia.

Los `ide` son inventados. Sin red ni BBDD.
"""
from __future__ import annotations

import pytest
from application.services import reglas_vinculados as rv
from application.services.partida_definida import (
    MOTIVO_GUARDADA_VINCULADO_NO_VALIDA,
    partida_definida_del_vinculado,
)
from application.services.partida_resolver import construir_catalogo
from application.services.propuesta_partida import LineaHistorial, Propuesta
from application.services.reglas_vinculados import (
    AVISO_SIN_PARTIDA_VINCULADO,
    PartidaTitular,
    PartidaVinculado,
    partida_por_cuenta_o_nombre,
    por_que_sin_ci,
)
from domain.models.registro_models import HoraRecurso

from tests.conftest import OBRA_ORIGEN, _fila, linea
from tests.test_f044_pipeline_vinculados import (
    ClientePre,
    _linea,
    _pf,
    _por,
    _proponer,
)
from tests.test_f068_pipeline import OBRA_IDE

# ============================ el presupuesto ============================= #
BASE = [
    _fila(80000, 0, 0, "CI", "COSTES INDIRECTOS"),
    _fila(80001, 80000, 1, "CI.1.10", "ENCARGADO (ACUNA)"),
    _fila(80002, 80000, 2, "CI.1.20", "JEFE DE OBRA"),
    _fila(82200, 80000, 3, "CI.2", "VARIOS"),
    _fila(82210, 82200, 1, "CI.2.10", "GASTOS ESTABLECIMIENTO"),
    _fila(82217, 82200, 2, "CI.2.17", "GASTOS DESPLAZADOS"),
    _fila(82300, 80000, 4, "CI.3", "MEDIOS"),
    _fila(82304, 82300, 1, "CI.3.4", "GASOIL VEHICULOS"),
    _fila(82400, 80000, 5, "CI.4", "OTROS"),
    _fila(82413, 82400, 1, "CI.4.13", "TELEFONIA"),
    _fila(81100, 0, 6, "CD", "COSTES DIRECTOS"),
    _fila(81101, 81100, 1, "CD.1", "ALBANILERIA"),
    # Ni fuera de `CI*`, ni de baja, ni un capítulo son partida de viajes.
    _fila(81102, 81100, 2, "CD.2", "VIAJES DE TIERRAS"),
    _fila(82414, 82400, 2, "CI.4.14", "VIAJES ANTIGUOS", tipdes=1),
    _fila(82500, 80000, 7, "CI.5", "VIAJES Y VEHICULOS"),
    _fila(82501, 82500, 1, "CI.5.1", "MENSAJERIA"),
]
VIAJES_CI4 = _fila(82420, 82400, 3, "CI.4.20", "VIAJES Y DESPLAZAMIENTOS")
VIAJES_CI4_BIS = _fila(82421, 82400, 4, "CI.04.21", "VIAJE Y ALQUILER PISO")
VIAJES_CI0 = _fila(82014, 82200, 3, "CI.0.14", "Viajes y desplazamientos")
VIAJES_F1 = _fila(82015, 82200, 4, "CI_F1.02", "VIAJES FASE 1")
VEHICULOS = _fila(82309, 82300, 2, "CI.3.9", "VEHICULOS")
VEHICULO_BIS = _fila(82310, 82300, 3, "CI.03A.9", "Vehículo")
VEHICULOS_CI4 = _fila(82430, 82400, 5, "CI.4.30", "VEHICULOS")

TITULAR = PartidaTitular(destino="obra", paride=80001, cod="CI.1.10",
                         res="ENCARGADO (ACUNA)", metodo="parte_anterior")
SIN_PARTIDA = PartidaTitular(destino="obra", paride=0)


def _de_viaje(titular, *mas):
    """(ide, origen) o (None, motivo) de `partida_de_viaje`."""
    p, metodo = rv.partida_de_viaje(construir_catalogo([*BASE, *mas]),
                                    titular)
    if p is None:
        return None, metodo
    assert metodo == "viaje"
    return p.paride, p.origen


# ============================ R12-R15 · la regla ========================= #
@pytest.mark.parametrize("titular", [TITULAR, SIN_PARTIDA])
@pytest.mark.parametrize("viajes", [VIAJES_CI4, VIAJES_CI0, VIAJES_CI4_BIS])
def test_f084_r12_la_unica_partida_de_viajes(titular, viajes):
    """Con «VIAJE» o «VIAJES», del capítulo que sea, tenga o no partida el
    titular; y antes que la de vehículos."""
    assert _de_viaje(titular, viajes, VEHICULOS) == (
        viajes["ide"], "partida de viajes")


def test_f084_r12_con_su_codigo_y_su_descripcion():
    p, _ = rv.partida_de_viaje(construir_catalogo([*BASE, VIAJES_CI4]),
                               TITULAR)
    assert (p.cod, p.res) == ("CI.4.20", "VIAJES Y DESPLAZAMIENTOS")


def test_f084_r12_la_palabra_entera():
    """«VIAJEROS» no es «VIAJE»."""
    otra = _fila(82422, 82400, 9, "CI.4.22", "TRANSPORTE DE VIAJEROS")
    assert _de_viaje(TITULAR, otra) == (80001, "la del trabajador")


@pytest.mark.parametrize("otra", [VIAJES_CI0, VIAJES_F1])
def test_f084_r13_varias_la_unica_del_ci4(otra):
    assert _de_viaje(TITULAR, VIAJES_CI4, otra) == (
        82420, "partida de viajes")
    assert _de_viaje(TITULAR, otra, VIAJES_CI4) == (
        82420, "partida de viajes")


@pytest.mark.parametrize("varias", [
    (VIAJES_CI4, VIAJES_CI4_BIS),       # las dos del CI.4
    (VIAJES_CI0, VIAJES_F1),            # ninguna del CI.4
])
def test_f084_r13_varias_sin_desempate_sin_propuesta(varias):
    """Ni con su titular ni a vehículos: el motivo lo dice."""
    assert _de_viaje(TITULAR, *varias, VEHICULOS) == (None, "varias_viajes")


def test_f084_r14_sin_partida_de_viajes_la_del_titular():
    """«GASTOS DESPLAZADOS» no es de viajes; la de vehículos va después."""
    p, metodo = rv.partida_de_viaje(construir_catalogo([*BASE, VEHICULOS]),
                                    TITULAR)
    assert (p.paride, p.cod, p.res, p.origen, metodo) == (
        80001, "CI.1.10", "ENCARGADO (ACUNA)", "la del trabajador", "viaje")


@pytest.mark.parametrize("vehiculos, ide", [
    ((VEHICULOS,), 82309),
    ((VEHICULO_BIS,), 82310),                       # «Vehículo»
    ((VEHICULOS, VEHICULO_BIS, VEHICULOS_CI4), 82430),   # la del CI.4
])
def test_f084_r15_sin_partida_del_titular_la_de_vehiculos(vehiculos, ide):
    assert _de_viaje(SIN_PARTIDA, *vehiculos) == (ide, "vehículos")


@pytest.mark.parametrize("vehiculos", [
    (),                             # «GASOIL VEHICULOS» no es «VEHICULOS»
    (VEHICULOS, VEHICULO_BIS),      # dos, ninguna del CI.4
    (_fila(81103, 81100, 3, "CD.3", "VEHICULOS"),),
    (_fila(82311, 82300, 5, "CI.3.11", "VEHICULOS", tipdes=1),),
])
def test_f084_r15_sin_una_de_vehiculos_sin_propuesta(vehiculos):
    assert _de_viaje(SIN_PARTIDA, *vehiculos) == (None, "sin_viaje")


@pytest.mark.parametrize("tipo, es", [
    ("VIAJE", True), (" viaje ", True), ("VP", False), ("VE", False),
    ("VIAJES", False), ("", False), (None, False)])
def test_f084_r12_que_es_un_viaje(tipo, es):
    assert rv.es_viaje(tipo) is es


# ========================== el paso de la cola =========================== #
#: 30, un viaje cuya hora lleva la cuenta de «GASTOS ESTABLECIMIENTO»; 31,
#: un teléfono; 32, otro viaje.
HORAS = {
    30: [HoraRecurso(51, "VI", None, 1.0, caa_cod="RES.CIIN10",
                     defecto=True)],
    31: [HoraRecurso(52, "OTEL", None, 30.0, caa_cod="RES.CICO13",
                     defecto=True)],
    32: [HoraRecurso(53, "VI", None, 1.0, caa_cod="RES.CICO17",
                     defecto=True)],
}
CUENTAS = {82210: "0678.CIIN10", 82217: "0678.CICO17", 82413: "0678.CICO13"}


class ClienteViajes(ClientePre):
    """`ClientePre` con un presupuesto dado, la cuenta de cada partida y el
    historial de los vinculados; apunta qué se lee."""

    def __init__(self, *mas, historial=(), **kw) -> None:
        super().__init__(**kw)
        self.partidas_origen = [*BASE, *mas]
        self.horas = {**self.horas, **HORAS}
        self.historial = list(historial)
        self.horas_de_vinculados: list[list[int]] = []

    def horas_de_recursos(self, resides):
        pedidos = sorted(resides)
        if set(pedidos) <= set(HORAS):
            self.horas_de_vinculados.append(pedidos)
        return super().horas_de_recursos(resides)

    def cuentas_del_presupuesto(self, obra_ide):
        self.cuentas_leidas.append(int(obra_ide))
        return dict(CUENTAS)

    def historial_de_vinculados(self, resides, obra_ide, desde, hasta):
        return [l for l in self.historial if l.reside in set(resides)]


def _viaje(recurso: int = 30, tipo: str = "VIAJE", **kw) -> dict:
    return {"recurso_ide": recurso, "tipo": tipo, "categoria": None,
            "cod": f"VI/{recurso}", "tipo_res": "GASTOS VIAJES",
            "descripcion": "GASTOS VIAJES PRUEBA", **kw}


def _propuesta(cli, **kw):
    r = _proponer(cli, _linea(**{"vinculados": [_viaje()], **kw}))
    return r["vinculados"]["a"]["30"], r


def _p(ide, cod, res, metodo, origen=None) -> dict:
    return {"paride": ide, "cod": cod, "res": res, "metodo": metodo,
            "origen": origen}


def test_f084_r12_la_cola_propone_la_partida_de_viajes():
    v, _ = _propuesta(ClienteViajes(VIAJES_CI4))
    assert v == _p(82420, "CI.4.20", "VIAJES Y DESPLAZAMIENTOS", "viaje",
                   "partida de viajes")


def test_f084_r12_el_historial_va_delante():
    """Su parte anterior en la obra manda sobre la partida de viajes."""
    hist = [LineaHistorial(
        reside=30, obride=OBRA_IDE, obra_cod=OBRA_ORIGEN,
        parte_cod="PT26/00300", ano=2026, mes=6, can=1.0, paride=82217,
        par_cod="CI.2.17", par_res="GASTOS DESPLAZADOS", hide=9,
        fec=20260630)]
    v, _ = _propuesta(ClienteViajes(VIAJES_CI4, historial=hist))
    assert (v["paride"], v["metodo"]) == (82217, "parte_anterior")


@pytest.mark.parametrize("recurso", [30, 32])
def test_f084_r16_ni_por_su_cuenta_ni_por_su_nombre(recurso):
    """`CIIN10` es de «GASTOS ESTABLECIMIENTO» y `CICO17` de «GASTOS
    DESPLAZADOS»: sin partida de viajes, la del trabajador; y sus horas y
    las cuentas, ni se leen."""
    cli = ClienteViajes()
    r = _proponer(cli, _linea(vinculados=[_viaje(recurso)]))
    assert r["vinculados"]["a"][str(recurso)] == _p(
        80001, "CI.1.10", "ENCARGADO (ACUNA)", "viaje", "la del trabajador")
    assert (cli.cuentas_leidas, cli.horas_de_vinculados) == ([], [])


def test_f084_r16_solo_los_viajes():
    """Un vehículo y un teléfono de la misma línea siguen por su cuenta."""
    cli = ClienteViajes(VIAJES_CI4)
    r = _proponer(cli, _linea(vinculados=[
        _viaje(31, tipo="TF"), _viaje(30), _viaje(32, tipo="VE")]))
    assert {k: (v["paride"], v["metodo"])
            for k, v in r["vinculados"]["a"].items()} == {
        "31": (82413, "ci_tipo"), "30": (82420, "viaje"),
        "32": (82217, "ci_tipo")}


def test_f084_r14_cada_viaje_con_su_titular():
    """Dos líneas: cada viaje, a la partida de SU trabajador."""
    cli = ClienteViajes()
    r = _proponer(
        cli, _linea("a", vinculados=[_viaje(30)]),
        _linea("b", recurso=201, categoria="Jefe de obra", nombre="Nadie",
               vinculados=[_viaje(32)]))
    assert (r["vinculados"]["a"]["30"]["paride"],
            r["vinculados"]["b"]["32"]["paride"]) == (80001, 80002)


def test_f084_r15_titular_sin_partida_a_vehiculos():
    v, _ = _propuesta(ClienteViajes(VEHICULOS), categoria="Astronauta",
                      nombre="Nadie Nunca")
    assert v == _p(82309, "CI.3.9", "VEHICULOS", "viaje", "vehículos")


@pytest.mark.parametrize("mas, titular, motivo", [
    ((VIAJES_CI0, VIAJES_F1), {}, "varias_viajes"),
    ((), {"categoria": "Astronauta", "nombre": "Nadie Nunca"}, "sin_viaje"),
])
def test_f084_r13_r15_sin_propuesta_con_su_motivo_en_palabras(mas, titular,
                                                              motivo):
    v, r = _propuesta(ClienteViajes(*mas), **titular)
    assert v is None
    assert r["motivos_vinculados"]["a"]["30"] == por_que_sin_ci(motivo)


def test_f084_r16_titular_con_elegida_en_cd_va_con_el():
    v, _ = _propuesta(ClienteViajes(VIAJES_CI4), paride=81101)
    assert v == _p(81101, "CD.1", "ALBANILERIA", "titular")


def test_f084_r16_postventa_con_el_titular():
    v, r = _propuesta(ClienteViajes(VIAJES_CI4), pv=True)
    titular = r["propuestas"]["a"]
    assert (v["paride"], v["metodo"]) == (titular["paride"], "titular")


@pytest.mark.parametrize("titular", [
    PartidaTitular(destino="postventa", paride=70001, cod="0678"),
    PartidaTitular(destino="obra", paride=90001, cod="CI.9", metodo="var"),
    PartidaTitular(destino="obra", paride=81101, cod="CD.1"),
])
def test_f084_r16_con_el_titular_sin_llegar_a_la_regla_de_viajes(titular):
    def nunca():
        raise AssertionError("no se llega a la regla de viajes")
    r = rv.partida_del_vinculado(titular, None, True, nunca, nunca)
    assert (r.paride, r.metodo) == (titular.paride, "titular")


# ======================= R13, R15, R18 · los motivos ===================== #
def test_f084_r18_los_motivos_en_palabras():
    assert por_que_sin_ci("varias_viajes") == (
        "la obra tiene varias partidas de viajes y el capítulo CI.4 no "
        "decide")
    assert por_que_sin_ci("sin_viaje") == (
        "la obra no tiene partida de viajes, el trabajador no tiene partida "
        "y no hay una sola de vehículos")


@pytest.mark.parametrize("motivo", ["varias_viajes", "sin_viaje"])
def test_f084_r18_los_motivos_caben_en_sigrid_motivo(motivo):
    assert len(AVISO_SIN_PARTIDA_VINCULADO.format(
        tipo="VIAJE", cod="Y" * 20, por_que=por_que_sin_ci(motivo))) <= 300


# ================= R17 · la propuesta guardada al registrar ============== #
GUARDADA = Propuesta(82420, "CI.4.20", "VIAJES Y DESPLAZAMIENTOS", "viaje",
                     "partida de viajes")


def test_f084_r17_la_guardada_de_viaje_es_propia():
    assert "viaje" in rv.METODOS_PROPUESTA_PROPIA
    d = partida_definida_del_vinculado(TITULAR, None, True, GUARDADA, True)
    assert d.no_valida is None
    assert d.partida == PartidaVinculado(
        paride=82420, cod="CI.4.20", res="VIAJES Y DESPLAZAMIENTOS",
        metodo="viaje", origen="partida de viajes")


def test_f084_r17_la_guardada_que_no_vale_se_omite_nombrandola():
    d = partida_definida_del_vinculado(TITULAR, None, True, GUARDADA, False)
    assert (d.no_valida, d.partida.omitir, d.partida.motivo) == (
        "CI.4.20", True,
        MOTIVO_GUARDADA_VINCULADO_NO_VALIDA.format(cod="CI.4.20"))


def _guardada(**kw) -> dict:
    return dict(propuesta_paride=82420, propuesta_cod="CI.4.20",
                propuesta_res="VIAJES Y DESPLAZAMIENTOS",
                propuesta_metodo="viaje",
                propuesta_origen="partida de viajes", **kw)


def test_f084_r17_el_preflight_escribe_la_guardada_tal_cual():
    from domain.models.registro_models import VinculadoEntrada
    v = VinculadoEntrada(recurso_ide=30, tipo="VIAJE", cod="VI/30",
                         **_guardada())
    cli = ClienteViajes(VIAJES_CI4)
    pf = _pf(cli, linea(paride=80001, partida_cod="CI.1.10", vinculados=[v]))
    av = _por(pf)[(1, 30)]
    assert (av.accion, av.paride, av.partida_cod, av.partida_metodo,
            av.partida_origen) == (
        "escribir", 82420, "CI.4.20", "viaje", "partida de viajes")
    assert cli.cuentas_leidas == []


def test_f084_r17_el_preflight_omite_la_que_ya_no_es_hoja():
    from domain.models.registro_models import VinculadoEntrada
    v = VinculadoEntrada(recurso_ide=30, tipo="VIAJE", cod="VI/30",
                         **_guardada())
    pf = _pf(ClienteViajes(), linea(paride=80001, partida_cod="CI.1.10",
                                    vinculados=[v]))
    av = _por(pf)[(1, 30)]
    assert (av.accion, av.partida_no_valida) == ("omitir", "CI.4.20")


# ================== R11 · los demás vinculados, como en F-068 ============ #
def _por_nombre(tipo_res, descripcion, *mas):
    return partida_por_cuenta_o_nombre(
        construir_catalogo([*BASE, *mas]), {}, None, tipo_res, descripcion)


def test_f084_r11_el_nombre_del_vinculado_hoja_a_hoja():
    """D7 (a): cada hoja por separado: la parecida también casa por nombre
    (fonético) y empata con la exacta; decide el CI.4, como en F-068."""
    exacta = _fila(82601, 82200, 7, "CI.2.31", "FURGONETA TALLER")
    parecida = _fila(82602, 82400, 8, "CI.4.31", "FURGONETAS TALLERES")
    p, metodo = _por_nombre(None, "FURGONETA TALLER", exacta, parecida)
    assert (p.paride, metodo) == (82602, "capitulo_ci4")


def test_f084_r11_el_tex_no_cuenta_para_el_nombre():
    """R3 en el vinculado."""
    con_tex = {**_fila(82603, 82200, 7, "CI.2.32", "OTRA COSA"),
               "tex": "FURGONETA TALLER"}
    assert _por_nombre(None, "FURGONETA TALLER", con_tex) == (
        None, "sin_ci")


def test_f084_r11_las_abreviaturas_tambien():
    """R5 en el vinculado: la categoría es su tipo."""
    admvo = _fila(82604, 82200, 7, "CI.2.33", "MATERIAL ADMVO.")
    p, metodo = _por_nombre("ADMINISTRATIVO", None, admvo)
    assert (p.paride, metodo) == (82604, "auto_categoria")
