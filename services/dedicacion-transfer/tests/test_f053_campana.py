# tests/test_f053_campana.py
"""F-053 · T17: los supervivientes de la campaña de mutación que tenían un
comportamiento observable sin test (`progress/mutacion_F-053.md`).

Cada test nombra el superviviente que mata (número del informe). Sin red ni
BBDD: los clientes falsos de `test_f053_pipeline`, `test_f053_cliente` y
`test_f053_script`. Los `ide` son inventados.
"""
from __future__ import annotations

import logging
from types import SimpleNamespace

import prueba_escritura_porcentajes as script
import pytest
from application.services.delegacion import AVISO_SIN_PARTIDA_DELEG
from application.services.reglas_obra_cero import coberturas_de, cubierta
from domain.models.registro_models import (
    LineaMensualSigrid,
    ObraEntrada,
    ParteSigrid,
    VinculadoEntrada,
)
from interface_adapters.api import app as modulo_app

from tests.conftest import OBRA_POSTVENTA, SettingsFalso
from tests.test_f053_cliente import _alta
from tests.test_f053_pipeline import (
    DELEG_RES,
    OBRA,
    OTRO,
    REG,
    VIN,
    A,
    ClienteF053,
    SettingsF053,
    _ml,
    _partes,
    _pl,
    _sin_parte_26,
    linea,
)
from tests.test_f053_propuesta import ClientePresupuesto, _l, _proponer
from tests.test_f053_script import _Cli


# --------------- 3 · el ámbito de delegación es solo del delegado ----------- #
def test_f053_r22_el_que_no_es_delegado_no_cuenta_el_parte_de_delegacion():
    """Superviviente 3 (`and` → `or` en `_ambitos`): una línea de OTRO en
    el parte de delegación (su obra y su mes) no le suma capacidad a OTRO,
    que no es delegado; sí se la suma a A, que lo es (R20)."""
    cli = ClienteF053(_partes(), lineas={
        109: [_ml(60, OTRO, can=0.9, paride=6941),
              _ml(61, A, can=0.9, paride=6941)]})
    pf = _pl(cli).preflight(obra=OBRA, lineas=[linea(1, A),
                                               linea(2, OTRO)])
    sobre = {c.recurso_ide for c in pf.conflictos
             if c.motivo == "sobrecarga"}
    assert sobre == {A}


# ------------- 4 · ni el vinculado del que no es delegado ------------------- #
def test_f053_r22_el_vinculado_del_que_no_es_delegado_tampoco():
    """Superviviente 4 (`and` → `or` en `_ambitos`, vinculados): una línea
    del vinculado de OTRO en el parte de delegación no le choca a ese
    vinculado; la del vinculado de A, sí."""
    def con_vinculado(registro_id, recurso):
        return linea(registro_id, recurso, vinculados=[VinculadoEntrada(
            recurso_ide=VIN, tipo="TF", cod="TF0014")])

    def conflictos(titular, *otras):
        cli = ClienteF053(_partes(), lineas={109: [_ml(
            60, VIN, can=0.9, paride=6947, horide=13, hora="OTEL")]})
        pf = _pl(cli).preflight(obra=OBRA, lineas=[con_vinculado(1, titular),
                                                   *otras])
        return [c for c in pf.conflictos if c.vinculado]

    # Con un delegado en la misma obra y mes (su ámbito existe).
    assert conflictos(OTRO, linea(2, A)) == []
    assert [(c.motivo, c.parte_cod) for c in conflictos(A)] == [
        ("pisado", "PT26/00109")]


# ------------------- 5 · el log del alta dice quién lo creó ------------------ #
def test_f053_r6_el_log_dice_si_el_parte_es_nuestro_o_de_otro(caplog):
    """Superviviente 5 (ternario del log): «creado» si lo creó el transfer
    y «de otro, se usa» si otro lo creó a la vez (R6)."""
    caplog.set_level(logging.INFO)
    _pl(ClienteF053(_sin_parte_26())).ejecutar(obra=OBRA, lineas=[linea(1, A)])
    assert "parte de delegación creado PT26/" in caplog.text
    caplog.clear()
    _pl(ClienteF053(_sin_parte_26(), alta_ajena=True)).ejecutar(
        obra=OBRA, lineas=[linea(1, A)])
    assert "parte de delegación de otro, se usa" in caplog.text


# ------------- 6 · sin método guardado, el método es `delegacion` ------------ #
def test_f053_r12_propuesta_sin_metodo_guardado_es_delegacion():
    """Superviviente 6 (`or` → `and`): la propuesta guardada sin método
    sale con el método `delegacion` (R10, R14)."""
    (a,) = _pl(ClienteF053(_partes())).preflight(obra=OBRA, lineas=[
        linea(1, A, propuesta_metodo=None)]).acciones
    assert (a.accion, a.paride, a.partida_metodo) == (
        "escribir", 6947, "delegacion")


# ------------- 9 · el mayor de la postventa, de su presupuesto --------------- #
def test_f053_r15_el_mayor_de_la_postventa_sale_de_su_presupuesto():
    """Superviviente 9 (`nodos_pv` ↔ `nodos`): el botón del selector de un
    delegado de postventa es el mayor de su partida en el presupuesto de
    la obra de postventa, no en el de la obra."""
    out = _proponer(ClientePresupuesto(), 694, [_l("p", A, pv=True,
                                                   categoria="Peón")])
    assert out["propuestas"]["p"]["paride"] == 9007
    assert out["mayor_inicial"]["p"] == "CP"


# ----------- 12 · el aviso del vinculado de un titular sin partida ------------ #
def test_f053_r17_el_aviso_del_vinculado_solo_si_su_titular_va_sin_partida():
    """Superviviente 12 (`not` quitado): el vinculado lleva el aviso de
    delegado sin partida solo si su titular va sin partida (R17, D5 b)."""
    def vinculado(**kw):
        cli = ClienteF053(_partes())
        (v,) = _pl(cli).preflight(obra=OBRA, lineas=[linea(
            1, A, vinculados=[VinculadoEntrada(recurso_ide=VIN, tipo="TF",
                                               cod="TF0014")], **kw)]
        ).vinculados
        return v

    assert AVISO_SIN_PARTIDA_DELEG in (vinculado(propuesta_paride=None).aviso
                                       or "")
    assert AVISO_SIN_PARTIDA_DELEG not in (vinculado().aviso or "")


# ------------- 16 · el alta, con el centro 0 si la obra no lo tiene ----------- #
def test_f053_r5_alta_sin_centro_lo_deja_a_cero():
    """Superviviente 16 (`or 0` → `or 1`): sin `cenide`, el `hmo` del alta
    va con centro 0, como el alta de `partes`."""
    obra = ObraEntrada(ide=496687, codigo="GG", nombre="GENERALES",
                       empresa=1)
    _, hmo = _alta(obra=obra)
    assert hmo["parameters"][0] == 0


# --------------------------- 19 y 20 · el script ---------------------------- #
def test_f053_t15_delegacion_sin_filas_en_la_cuenta_dice_cero(capsys):
    """Superviviente 19 (`else 0` → `else 1`): si la cuenta no devuelve
    filas, el script dice 0, no 1."""
    class SinCuenta(_Cli):
        def _read(self, sql, params):
            return [] if "COUNT(*) AS n" in sql else super()._read(sql,
                                                                   params)
    script.fase_delegacion(SinCuenta(), SettingsF053(), 2026, False)
    assert "en 2026, en cualquier parte: 0" in capsys.readouterr().out


def test_f053_t15_preflight_marca_el_parte_de_delegacion(capsys):
    """Superviviente 20 (ternario): `fase_preflight` señala el parte de
    delegación con su obra y su aviso, y solo ese."""
    deleg = SimpleNamespace(ano=2026, mes=12, existe=False, cod="PT26/00901",
                            delegacion=True, obra_cod="GG", aviso="alta")
    normal = SimpleNamespace(ano=2026, mes=11, existe=True, cod="PT26/00394",
                             delegacion=False, obra_cod="0694", aviso=None)
    pf = SimpleNamespace(obra_destino=SimpleNamespace(codigo="0694"),
                         forzada_pruebas=False, partes=[deleg, normal],
                         acciones=[], conflictos=[], incidencias=[],
                         vinculados=[], cierres_racha=[], rachas=[],
                         no_coincide=[], sobrantes=[])

    class Pl:
        def preflight(self, **kw):
            return pf
    assert script.fase_preflight(Pl(), SettingsF053(), 2026, 11,
                                 peticion={"obra": OBRA, "lineas": []}) is pf
    out = capsys.readouterr().out
    assert ("Parte 2026/12: existe=False cod=PT26/00901 DELEGACIÓN obra=GG "
            "aviso=alta") in out
    assert "Parte 2026/11: existe=True cod=PT26/00394\n" in out


# ------------------------ 21, 22 y 23 · `main` ------------------------------- #
class _Llamadas:
    def __init__(self, monkeypatch):
        self.pedidas: dict = {}
        monkeypatch.setattr(script, "get_settings", lambda: SettingsF053())
        monkeypatch.setattr(script, "_cliente", lambda st: object())
        monkeypatch.setattr(script, "RegistroPipeline",
                            lambda **kw: "pipeline")
        monkeypatch.setattr(script, "_peticion_recursos",
                            self._anota("peticion"))
        monkeypatch.setattr(script, "fase_preflight", self._anota("preflight"))
        monkeypatch.setattr(script, "fase_verificar", self._anota("verificar"))
        monkeypatch.setattr(script, "fase_ejecutar", self._anota("ejecutar"))

    def _anota(self, nombre):
        def f(*a, **kw):
            self.pedidas[nombre] = (a, kw)
            return {"pedida": nombre}
        return f


def _main(monkeypatch, *argv):
    monkeypatch.setattr("sys.argv", ["prueba_escritura_porcentajes.py",
                                     *argv])
    script.main()


@pytest.mark.parametrize("fase", ["preflight", "ejecutar"])
def test_f053_t15_main_con_la_obra_pedida(monkeypatch, fase):
    """Superviviente 21 (`args.obra[0]` → `[1]` en `ejecutar`): la
    petición se monta con la única obra pedida, en las dos fases."""
    ll = _Llamadas(monkeypatch)
    _main(monkeypatch, fase, "--ano", "2026", "--mes", "11",
          "--obra", "0694", "--recurso", "537", "--recurso", "538")
    a, _ = ll.pedidas["peticion"]
    assert a == ("pipeline", "0694", [537, 538], 0.2,
                 script.REGISTRO_RECURSO, 2026, 11)
    assert ll.pedidas[fase][1]["peticion"] == {"pedida": "peticion"}


def test_f053_t15_main_verificar_registros_seguidos(monkeypatch):
    """Supervivientes 22 y 23: `verificar` relee los registros seguidos
    desde `--registro`, uno por recurso; sin `--obra`, ninguno."""
    ll = _Llamadas(monkeypatch)
    _main(monkeypatch, "verificar", "--mes", "11", "--obra", "0694",
          "--recurso", "537", "--recurso", "538", "--registro", "993101")
    assert ll.pedidas["verificar"][1]["registros"] == [993101, 993102]
    _main(monkeypatch, "verificar", "--mes", "11")
    assert ll.pedidas["verificar"][1]["registros"] is None


# ------- RM7 (b) · la relectura del alta normal tampoco elige el de delegación ------- #
def test_f053_r22_la_relectura_del_alta_normal_no_elige_el_de_delegacion():
    """RM7 (b), `_crear_parte`: entre el preflight y el registro aparece el
    parte de delegación del periodo (en pruebas, el de la 0404 en
    diciembre) y el alta del mensual no inserta (su condición ve un En
    registro). La relectura no lo elige: el registro falla sin escribir
    ninguna línea, en vez de meter la de un no delegado en él (R22)."""
    class Carrera(ClienteF053):
        def escribir(self, statements):
            sql = statements[0]["sql"]
            if sql.startswith("INSERT INTO con") and "LIKE" not in sql:
                self.escrito.append(list(statements))
                if not self.partes:
                    self._ide += 1
                    self.partes[self._ide] = (404, 2026, 12, ParteSigrid(
                        self._ide, "PT26/00990", REG, DELEG_RES))
                return len(statements)
            return super().escribir(statements)

    cli = Carrera({})
    pl = _pl(cli, pruebas=True)
    l = linea(1, OTRO, mes=12)
    (a,) = pl.preflight(obra=OBRA, lineas=[l]).acciones
    assert a.accion == "escribir"
    with pytest.raises(RuntimeError, match="En registro tras el alta"):
        pl.ejecutar(obra=OBRA, lineas=[l])
    assert cli.insertadas() == []


# ------------- la propuesta del script, para la obra (no postventa) ---------- #
def test_f053_t15_la_propuesta_del_script_es_de_obra():
    """Superviviente de la 2.ª campaña (`"es_postventa": False` → `True`):
    el script pide la propuesta de la obra, no la de postventa."""
    class Pl:
        def proponer(self, **kw):
            self.pedido = kw
            return {"ok": True, "propuestas": {}, "motivos": {}}
    pl = Pl()
    script._peticion_recursos(pl, "0694", [537, 538], 0.2, 993001, 2026, 11)
    assert [l["es_postventa"] for l in pl.pedido["lineas"]] == [False, False]


# --------- el arranque del transfer le pasa la marca al cliente (R23) -------- #
@pytest.mark.parametrize(("ajustes", "marca"), [
    (SettingsF053, "COSTE DELEGACI"), (SettingsFalso, None)])
def test_f053_r23_build_app_le_da_la_marca_al_cliente(monkeypatch, ajustes,
                                                      marca):
    """`app.py` (sin mutantes en la campaña): `build_app` construye el
    cliente de Sigrid con la marca de los ajustes, y sin ella con F-053
    apagada. Sin esa línea, el cliente lee las líneas mensuales del parte de
    delegación por el mes del parte y no por el de la línea (R23)."""
    pedido = {}

    def cliente(**kw):
        pedido.update(kw)
        return SimpleNamespace()
    monkeypatch.setattr(modulo_app, "SigridWriteClient", cliente)
    st = ajustes()
    for k, v in {"sigrid_api_base_url": "http://sigrid.invalid",
                 "sigrid_api_function_key": "sin-clave",
                 "sigrid_api_database": "ruesma",
                 "sigrid_api_timeout_s": 1.0, "sigrid_max_statements": 15,
                 "sigrid_max_rows": 1000, "tip_parte_trabajo": 35,
                 "est_parte_activo": 1}.items():
        if not hasattr(st, k):
            setattr(st, k, v)
    modulo_app.build_app(st)
    assert pedido["marca_delegacion"] == marca


# ------ 3 (campaña 3) · el delegado de postventa omitido sigue en la 0 ------- #
def test_f053_r15_postventa_sin_definida_omitida_cubre_sus_partidas():
    """Superviviente 3 de la 3.ª campaña (`{"ide": 0}` → `{"ide": 1}`), que
    cazó la review de evidencias. El delegado de postventa sin definida que
    se omite DESPUÉS de resolver su destino (aquí, porcentaje fuera de
    rango) lleva la partida 0 de la Regla C: `_partida_delegado` solo pisa
    las que se escriben. Y con partida 0 cubre cualquier partida de ese
    recurso en la obra de postventa (F-054 D19): con otra, esas líneas
    saldrían como sobrantes al traer de Sigrid."""
    cli = ClienteF053(_partes())
    lineas = [linea(1, A, es_postventa=True, propuesta_paride=None,
                    porcentaje=1.5)]
    pf = _pl(cli).preflight(obra=OBRA, lineas=lineas)
    (a,) = pf.acciones
    assert (a.accion, a.destino, a.paride) == ("omitir", "postventa", 0)
    m = LineaMensualSigrid(
        hmores_ide=1, recurso_ide=A, obra_ide=900, obra_cod=OBRA_POSTVENTA,
        parte_ide=1, parte_cod="PT26/00001", parte_est=REG, en_registro=True,
        hora="MADM", can=0.2, fec=20261130, paride=7001)
    assert cubierta(m, coberturas_de(pf, lineas)[A], cod_pv=OBRA_POSTVENTA,
                    cod_var="VAR", modo_pruebas=False, reconocidas=set())


# =============== campaña 5 (D2 bis, b36098a): sus supervivientes ============= #
# ---- 1 · el cierre de racha de M−1 mira la `synckey` del año (no el mes) ---- #
def test_f053_d2bis_el_cierre_de_racha_no_cae_en_el_renombrado():
    """Superviviente 1 de la 5.ª campaña (`ano=k[1]` → `k[2]`): la clave de
    los partes de M−1 es `(obride, ano, mes)`; con el mes, la `synckey` del
    alta no casaría y el cierre elegiría el parte de delegación renombrado,
    de `ide` mayor."""
    from application.pipelines.registro_pipeline import RegistroPipeline
    from domain.models.registro_models import ContextoRachas

    from tests.conftest import linea_definida
    from tests.test_f062_pipeline_rachas import OBRA as OBRA62
    from tests.test_f062_pipeline_rachas import ClienteInc, _cli
    from tests.test_f062_pipeline_rachas import _l as _l62

    class ConRenombrado(ClienteInc):
        def partes_de_periodos(self, obrides, periodos):
            out = super().partes_de_periodos(obrides, periodos)
            return {k: [*v, ParteSigrid(990, "PT26/00990", REG, "Parte GG",
                                        "porcentajes:delegacion:2026")]
                    for k, v in out.items()}

    sep = [_l62(51, 20260915, sk="porcentajes:inc:3:ini", obride=555001,
                cenide=555101, paride=0, caaide=0, parte_emp=1)]
    cli = _cli(sep, ConRenombrado)
    pf = RegistroPipeline(cliente=cli, settings=SettingsF053(),
                          contexto=ContextoRachas(cierres_recursos=[200])
                          ).preflight(obra=OBRA62, lineas=[linea_definida(
                              registro_id=1, mes=11)], incidencias=[])
    [c] = pf.cierres_racha
    assert (c.accion, c.hmoide) == ("escribir", 777)


# ----- 3 · el vinculado solo entra en el ámbito de su parte (obra y mes) ----- #
def test_f053_r22_el_vinculado_no_choca_en_el_parte_de_otro_mes():
    """Superviviente 3 de la 5.ª campaña (`not v.delegado and clave(v) ==
    clave_p` → `or`): el vinculado de una línea de noviembre solo se mide en
    el mensual de noviembre. La identidad no compara obra ni mes (son del
    parte), así que, metido en el ámbito de octubre, chocaría con la línea
    de ese vinculado en el parte de octubre."""
    p10 = ParteSigrid(393, "PT26/00393", REG, "Parte OBRA 0694")

    def conflictos(hmo):
        cli = ClienteF053(_partes((694, 2026, 10, p10)), lineas={hmo: [_ml(
            60, VIN, mes=10 if hmo == 393 else 11, can=0.9, paride=6947,
            horide=13, hora="OTEL")]})
        pf = _pl(cli).preflight(obra=OBRA, lineas=[
            linea(1, OTRO, vinculados=[VinculadoEntrada(
                recurso_ide=VIN, tipo="TF", cod="TF0014")]),
            linea(2, OTRO, mes=10)])
        return [(c.motivo, c.parte_cod) for c in pf.conflictos if c.vinculado]

    assert conflictos(393) == []
    assert conflictos(394) == [("pisado", "PT26/00394")]


# ------- 5 · el motivo de una partida que no es de delegación la nombra ------ #
def test_f053_r12_la_partida_ajena_se_nombra_por_su_codigo():
    """Superviviente 5 de la 5.ª campaña (`or` → `and` en el `cod` de
    `_partida_delegado`): una propuesta que no es hoja de la obra se omite
    nombrándola por su código, no por su `ide`."""
    cli = ClienteF053(_partes())
    (a,) = _pl(cli).preflight(obra=OBRA, lineas=[linea(
        1, A, propuesta_paride=99999, propuesta_cod="CP.9")]).acciones
    assert a.accion == "omitir"
    assert a.partida_no_valida == "CP.9"
    assert a.motivo.startswith("la partida CP.9 no es la partida de")


# -------------- 7 · los ajustes de F-053 no se cambian en marcha ------------- #
def test_f053_r3_los_ajustes_de_delegacion_son_inmutables():
    """Superviviente 7 de la 5.ª campaña (`frozen=True` → `False`): los
    ajustes limpios no se pueden cambiar después de leerlos."""
    import dataclasses

    from application.services.delegacion import ajustes_de
    aj = ajustes_de(SettingsF053())
    with pytest.raises(dataclasses.FrozenInstanceError):
        aj.marca = "OTRA"
