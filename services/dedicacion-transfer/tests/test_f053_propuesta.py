# tests/test_f053_propuesta.py
"""F-053 · La propuesta de los delegados (design §7.6).

R10 (la partida de delegación de la obra, método `delegacion`, antes que
los pasos de `#regla-partida`), R11 (sin ella o con varias, sin propuesta y
con el motivo), R15 (postventa: la de la obra de postventa) y R2 (con
F-053 apagada, la propuesta de siempre y ninguna lectura más), en
`RegistroPipeline.proponer` y en `RegistroLote.proponer` (propuesta-lote).

Sin red ni BBDD: el `ClienteF053` de `test_f053_pipeline` con los
presupuestos y sus cuentas. Los `ide` son inventados.
"""
from __future__ import annotations

from application.pipelines.registro_lote import RegistroLote
from application.pipelines.registro_pipeline import RegistroPipeline
from domain.models.registro_models import ObraEntrada

from tests.conftest import _fila
from tests.test_f053_pipeline import A, OTRO, ClienteF053, SettingsF053

#: Presupuestos: la 0694 con `CP.7` (y una CI), la POSTV2 con la obra 0694
#: como hoja y su `CP.7`, la GG sin partida de delegación y la VAR con dos.
PRESUPUESTOS = {
    694: [_fila(6940, 0, 0, "CP", "COSTES ESTRUCTURA"),
          _fila(6947, 6940, 1, "CP.7", "DELEGACIÓN"),
          _fila(6942, 0, 1, "CI", "COSTES INDIRECTOS"),
          _fila(6941, 6942, 1, "CI.1.1", "ENCARGADO")],
    900: [_fila(9001, 0, 0, "0694", "OBRA 0694"),
          _fila(9007, 0, 1, "CP.7", "DELEGACIÓN")],
    496: [_fila(4961, 0, 0, "GG.1", "GASTOS GENERALES")],
    800: [_fila(8007, 0, 0, "CP.7", "DELEGACIÓN"),
          _fila(8090, 0, 1, "03.07", "DELEGACIÓN ZONA")],
}
CUENTAS = {694: {6947: "0694.CP0007", 6941: "0694.CI0001"},
           900: {}, 496: {4961: "GG.GG0001"}, 800: {8090: "VAR.CP0007"}}


class ClientePresupuesto(ClienteF053):
    def capitulos_de_obra(self, obride):
        self._anota("capitulos_de_obra")
        return PRESUPUESTOS.get(int(obride), [])

    def cuentas_del_presupuesto(self, obra_ide):
        self._anota(f"cuentas_del_presupuesto:{int(obra_ide)}")
        return dict(CUENTAS.get(int(obra_ide), {}))

    def historial_partidas(self, resides, desde, hasta):
        self._anota("historial_partidas")
        return []


def _l(clave: str, recurso: int, *, pv: bool = False,
       categoria: str = "Encargado") -> dict:
    return {"clave": clave, "recurso_ide": recurso, "nombre": f"R{recurso}",
            "categoria": categoria, "es_postventa": pv}


def _proponer(cli, obra_ide: int, lineas: list[dict], **kw) -> dict:
    return RegistroPipeline(cliente=cli, settings=SettingsF053(**kw)).proponer(
        empresa=1, obra=ObraEntrada(ide=obra_ide), ano=2026, mes=11,
        lineas=lineas)


def test_f053_r10_el_delegado_propone_la_partida_de_delegacion():
    cli = ClientePresupuesto()
    out = _proponer(cli, 694, [_l("a", A), _l("o", OTRO)])
    assert out["propuestas"]["a"] == {
        "paride": 6947, "cod": "CP.7", "res": "DELEGACIÓN",
        "metodo": "delegacion", "origen": "CP.7"}
    assert (out["propuestas"]["o"] or {}).get("metodo") != "delegacion"
    assert "a" not in out.get("motivos", {})
    assert cli.lecturas.count("horas_de_recursos") == 1
    assert cli.lecturas.count("cuentas_del_presupuesto:694") == 1


def test_f053_r10_por_la_cuenta_cuando_el_codigo_no_lo_dice():
    cli = ClientePresupuesto()
    PRESUPUESTOS[700] = [_fila(7001, 0, 0, "03.07", "DELEGACIÓN")]
    CUENTAS[700] = {7001: "0699.CP0007"}
    obra_0699 = ObraEntrada(ide=700, codigo="0699", empresa=1)
    try:
        cli.obra_por_ide = lambda ide: obra_0699
        out = _proponer(cli, 700, [_l("a", A)])
    finally:
        del PRESUPUESTOS[700], CUENTAS[700]
    assert out["propuestas"]["a"]["paride"] == 7001
    assert out["propuestas"]["a"]["metodo"] == "delegacion"


def test_f053_r11_sin_partida_de_delegacion_no_hay_propuesta():
    cli = ClientePresupuesto()
    out = _proponer(cli, 496, [_l("a", A)])
    assert out["propuestas"]["a"] is None
    assert out["motivos"]["a"] == (
        "la obra GG no tiene ninguna partida de delegación (CP.7/CP.07 o "
        "cuenta CP0007): no hay propuesta")


def test_f053_r11_con_varias_no_hay_propuesta_y_las_nombra():
    cli = ClientePresupuesto()
    out = _proponer(cli, 800, [_l("a", A)])
    assert out["propuestas"]["a"] is None
    assert "tiene varias partidas (CP.7, 03.07)" in out["motivos"]["a"]
    assert "VAR" in out["motivos"]["a"]


def test_f053_r15_postventa_la_de_delegacion_de_la_obra_de_postventa():
    cli = ClientePresupuesto()
    out = _proponer(cli, 694, [_l("p", A, pv=True), _l("q", OTRO, pv=True)])
    assert out["propuestas"]["p"]["paride"] == 9007
    assert out["propuestas"]["p"]["metodo"] == "delegacion"
    # El que no es delegado, el casado de postventa de siempre.
    assert out["propuestas"]["q"]["paride"] == 9001
    assert out["propuestas"]["q"]["metodo"] == "postventa"
    assert cli.lecturas.count("cuentas_del_presupuesto:900") == 1
    assert "cuentas_del_presupuesto:694" not in cli.lecturas


def test_f053_r2_apagada_la_propuesta_de_siempre_sin_lecturas_nuevas():
    cli = ClientePresupuesto()
    apagada = _proponer(cli, 694, [_l("a", A)], tipos="")
    assert "horas_de_recursos" not in cli.lecturas
    assert not any(x.startswith("cuentas_del_presupuesto")
                   for x in cli.lecturas)
    assert (apagada["propuestas"]["a"] or {}).get("metodo") != "delegacion"


def test_f053_r2_sin_delegados_no_lee_cuentas():
    cli = ClientePresupuesto()
    _proponer(cli, 694, [_l("o", OTRO)])
    assert cli.lecturas.count("horas_de_recursos") == 1
    assert not any(x.startswith("cuentas_del_presupuesto")
                   for x in cli.lecturas)


def test_f053_r10_propuesta_lote_lo_mismo_y_las_horas_una_vez():
    cli = ClientePresupuesto()
    peticiones = [
        {"empresa": 1, "obra": ObraEntrada(ide=694), "ano": 2026, "mes": 11,
         "lineas": [_l("a", A), _l("o", OTRO)]},
        {"empresa": 1, "obra": ObraEntrada(ide=496), "ano": 2026, "mes": 11,
         "lineas": [_l("b", A)]}]
    lote = RegistroLote(cliente=cli, settings=SettingsF053(), limite=2)
    r694, r496 = lote.proponer(peticiones)
    assert r694["propuestas"]["a"]["paride"] == 6947
    assert r496["propuestas"]["b"] is None and "GG" in r496["motivos"]["b"]
    assert cli.lecturas.count("horas_de_recursos") == 1
    suelta = _proponer(ClientePresupuesto(), 694,
                       [_l("a", A), _l("o", OTRO)])
    assert r694["propuestas"] == suelta["propuestas"]
