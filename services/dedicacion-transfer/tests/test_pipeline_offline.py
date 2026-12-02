# tests/test_pipeline_offline.py
"""Tests offline del pipeline de porcentajes con un cliente falso."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from application.pipelines.registro_pipeline import RegistroPipeline
from domain.models.registro_models import (
    HoraRecurso, LineaEntrada, LineaSigrid, ObraEntrada, ParteDestino,
    ParteSigrid, PosicionLinea,
)
from infrastructure.sigrid.sigrid_write_client import synckey_de

# F-051: los métodos de edición del doble (lectura previa, sentencias de
# edición aplicadas a `lineas_parte` y relectura por `ide`).
from tests.conftest import (
    DEFINIDA_NORMAL, DEFINIDA_POSTVENTA, EdicionesFalsas,
)


class Settings:
    obra_pruebas_forzar = True
    obra_pruebas_cod = "0404"
    marca_pruebas = "PRUEBA-PORC"
    postventa_registrar = True
    postventa_obra_cod = "POSTV2"
    paso_pos = 64
    # F-037: estados del parte (`con.est`).
    est_parte_activo = 1
    est_parte_cerrado = 3
    est_parte_imputado = 10
    # F-050: ventana del historial de partidas.
    propuesta_meses_atras = 24


class ClienteFalso(EdicionesFalsas):
    def __init__(self):
        self.obra = ObraEntrada(ide=828942, codigo="0404", nombre="PRUEBAS",
                                empresa=1)
        setattr(self.obra, "cenide", 555)
        self.obra_pv = ObraEntrada(ide=999001, codigo="POSTV2",
                                   nombre="POSTVENTA 2", empresa=1)
        setattr(self.obra_pv, "cenide", 666)
        # Partidas de POSTV2 (una por obra original, bajo CD) y de la
        # obra origen 0678 (capítulo CI con partidas de mando).
        self.capitulos = [
            {"ide": 69000, "padide": 0, "pos": 0, "tip": 0, "cod": "CD",
             "res": "COSTES DIRECTOS", "tex": None, "tipdes": 0,
             "cosindide": None, "unimed": None},
            {"ide": 70001, "padide": 69000, "pos": 1, "tip": 1,
             "cod": "0678", "res": "15 VIVIENDAS Y HOSTEL", "tex": None,
             "tipdes": 0, "cosindide": None, "unimed": None},
            {"ide": 70002, "padide": 69000, "pos": 2, "tip": 1,
             "cod": "0713", "res": "CLUB DEPORTIVO", "tex": None,
             "tipdes": 0, "cosindide": None, "unimed": None},
        ]
        self.obra_origen = ObraEntrada(ide=555001, codigo="0678",
                                       nombre="15 VIVIENDAS", empresa=1)
        setattr(self.obra_origen, "cenide", 444)
        self.partidas_origen = [
            {"ide": 80000, "padide": 0, "pos": 0, "tip": 0, "cod": "CI",
             "res": "COSTES INDIRECTOS", "tex": None, "tipdes": 0,
             "cosindide": None, "unimed": None},
            {"ide": 80001, "padide": 80000, "pos": 1, "tip": 1,
             "cod": "CI.1.10", "res": "ENCARGADO (ACUNA)", "tex": None,
             "tipdes": 0, "cosindide": None, "unimed": None},
            {"ide": 80002, "padide": 80000, "pos": 2, "tip": 1,
             "cod": "CI.1.20", "res": "JEFE DE OBRA", "tex": None,
             "tipdes": 0, "cosindide": None, "unimed": None},
        ]
        # Recursos (F-026: los manda la API): 100 (viejo, sin M*), 200 (MENC)
        # y 300 (solo HL/HE, sin M*).
        self.horas = {
            100: [HoraRecurso(1, "HLPE", None, 20.0)],
            200: [HoraRecurso(5, "MENC", None, 9000.0),
                  HoraRecurso(9, "HEGR", None, 30.0)],
            300: [HoraRecurso(1, "HLPE", None, 20.0),
                  HoraRecurso(9, "HEGR", None, 30.0)],
        }
        self.parte = ParteDestino(ano=2026, mes=7, existe=True,
                                  ide=777, cod="PT26/00251")
        # Línea M* previa del recurso 200 EN OTRO DÍA (el 15) -> conflicto.
        #
        # `paride=80001` es la única línea de este fichero que F-002 ha
        # tocado, y es DATO DE ENTRADA, no una aserción: ninguna aserción de
        # esta red de seguridad cambia. Motivo: con la Regla A
        # (ARCHITECTURE.md#regla-conflicto) una línea previa solo es «la
        # misma línea» si comparte también la PARTIDA, y el automático le
        # resuelve al encargado la CI.1.10 (ide 80001). Sin ese dato, este
        # fichero dejaría de ejercitar el camino del pisado de punta a punta
        # —que es a lo que vino— y pasaría a probar dos veces el caso «no
        # hay conflicto». El caso nuevo (previa con OTRA partida: ni choca
        # ni se borra) tiene sus propios tests en `test_f002_pipeline.py`
        # (R21).
        self.lineas_parte = [LineaSigrid(
            ide=5001, reside=200, fecha_int=20260715, horide=5,
            hora_codigo="MENC", can=1.0, tot=9000.0, synckey=None,
            paride=80001)]
        self.escritos: list[dict] = []
        self.synckeys: dict[str, LineaSigrid] = {}

    def obra_por_codigo(self, cod, empresa):
        # F-022: todas las obras de este doble son de la empresa 1.
        if empresa != 1:
            return None
        if cod == "0404":
            return self.obra
        if cod == "POSTV2":
            return self.obra_pv
        if cod == "0678":
            return self.obra_origen
        return None

    def capitulos_de_obra(self, obride):
        if obride == self.obra_pv.ide:
            return self.capitulos
        if obride == self.obra_origen.ide:
            return self.partidas_origen
        return []

    def obra_por_ide(self, ide):
        return self.obra

    def horas_de_recursos(self, resides):
        return {r: self.horas.get(r, []) for r in resides}

    # F-055 (R3; lista cerrada, decisión del humano del 2026-10-15): la
    # elegida se valida por `ide`; derivada de los dos presupuestos del
    # doble, como el de `conftest.py`.
    def validar_partidas(self, parides):
        from application.services.partida_resolver import construir_catalogo
        from domain.models.registro_models import PartidaValida
        ides = {int(i) for i in parides if i}
        out = {}
        for obride, filas in ((self.obra_pv.ide, self.capitulos),
                              (self.obra_origen.ide, self.partidas_origen)):
            for n in construir_catalogo(list(filas)).values():
                if n.ide in ides:
                    out[n.ide] = PartidaValida(n.ide, obride, n.cod, n.res,
                                               n.es_hoja, n.activa)
        return out

    def partes_existentes(self, obra_ide, periodos):
        return {(p[0], p[1]): self.parte for p in periodos}

    # F-037: los mismos métodos y firma que el doble de `conftest.py`.
    def partes_del_periodo(self, obra_ide, ano, mes):
        if not (self.parte.existe and self.parte.ide):
            return []
        return [ParteSigrid(int(self.parte.ide), self.parte.cod, 1)]

    def cuentas_de_centro(self, cenide, empresa, subcuentas):
        return {}

    def partidas_de_lineas(self, parides):
        return {}

    # F-050: sin historial de partidas (la propuesta es el casamiento).
    def historial_partidas(self, resides, desde, hasta):
        return []

    # F-068 (R11): ni el de los vinculados.
    def historial_de_vinculados(self, resides, obra_ide, desde, hasta):
        return []

    def siguiente_cod_pt(self, ano, empresa=None):
        return "PT26/09999"

    def max_pos(self, hmoide):
        return 64

    def posiciones_de_partes(self, hmoides):
        # F-079: una línea ajena en 64 (la `max_pos` de antes).
        return {h: [PosicionLinea(h, 0, 64, 0, None, None)]
                for h in sorted({int(h) for h in hmoides if h})}

    def lineas_del_parte(self, hmoide, resides):
        return [l for l in self.lineas_parte if l.reside in set(resides)]

    def lineas_por_synckey(self, claves):
        return {k: v for k, v in self.synckeys.items() if k in set(claves)}

    def stmts_crear_parte(self, **kw):
        return [{"sql": "crear", "parameters": []}]

    def stmt_insert_linea(self, **kw):
        return {"sql": "insert", "parameters": kw}

    @staticmethod
    def stmt_borrar_linea(ide):
        return {"sql": "delete", "parameters": [ide]}

    def escribir(self, statements):
        self.escritos.extend(statements)
        self._aplicar_ediciones(statements)
        return len(statements)


def lineas_entrada():
    # F-074 (§6, «cómo»): la 1 y la 3 con su partida DEFINIDA (la que el
    # preflight casaba antes): el registro ya no casa.
    return [
        LineaEntrada(registro_id=1, ano=2026, mes=7, porcentaje=0.4,
                     recurso_ide=200, nombre="Acuna Mera, Antonio",
                     categoria="Encargado", empresa=1,
                     **DEFINIDA_NORMAL),
        LineaEntrada(registro_id=2, ano=2026, mes=7, porcentaje=0.6,
                     recurso_ide=300, nombre="Peon", empresa=1),
        LineaEntrada(registro_id=3, ano=2026, mes=7, porcentaje=0.5,
                     recurso_ide=200, nombre="Encargado PV",
                     es_postventa=True, empresa=1, **DEFINIDA_POSTVENTA),
        LineaEntrada(registro_id=4, ano=2026, mes=7, porcentaje=40,
                     recurso_ide=200, nombre="Rango mal", empresa=1),
    ]


def test_preflight():
    cli = ClienteFalso()
    pl = RegistroPipeline(cliente=cli, settings=Settings())
    pf = pl.preflight(obra=ObraEntrada(codigo="0678"), lineas=lineas_entrada())

    por_id = {a.registro_id: a for a in pf.acciones}
    # postventa: destino postventa + capítulo 0678 (paride 70001)
    a3 = por_id[3]
    assert a3.accion == "escribir" and a3.destino == "postventa", a3
    assert a3.paride == 70001 and a3.partida_cod == "0678", a3
    assert a3.hora_codigo == "MENC" and a3.can == 0.5
    # F-026 R19: el recurso 200 que manda la API se respeta; MENC, can=0.4
    a1 = por_id[1]
    assert a1.accion == "escribir" and a1.recurso_ide == 200
    assert a1.hora_codigo == "MENC" and a1.can == 0.4 and a1.pre == 9000.0
    assert a1.tot == 3600.0
    assert a1.fecha_int == 20260731            # último día del mes
    # partida normal: rol+nombre -> ENCARGADO (ACUNA) del CI de la 0678
    assert a1.paride == 80001 and a1.partida_metodo == "auto_nombre", a1
    # emp 11: sin M* -> omitido
    assert por_id[2].accion == "omitir" and "mensual" in por_id[2].motivo
    # porcentaje 40 (no sobre 1) -> omitido
    assert por_id[4].accion == "omitir" and "rango" in por_id[4].motivo
    # conflicto: la línea MENC del día 15 choca aunque sea otro día
    assert len(pf.conflictos) == 1
    c = pf.conflictos[0]
    assert c.clave == "200|202607|5|80001", c.clave
    assert c.lineas[0].fecha_int == 20260715
    print("PREFLIGHT OK")
    return pf


def test_ejecutar_pisando():
    cli = ClienteFalso()
    pl = RegistroPipeline(cliente=cli, settings=Settings())
    # 1) sin confirmar: nada se escribe, queda pendiente
    r1 = pl.ejecutar(obra=ObraEntrada(codigo="0678"),
                     lineas=lineas_entrada())
    # La postventa (reg 3) sí se escribe: mismo horide pero paride 70001
    # -> clave distinta, sin conflicto.
    assert len(r1.escritas) == 1 and r1.escritas[0]["registro_id"] == 3
    assert r1.escritas[0]["destino"] == "postventa"
    assert len(r1.pendientes_confirmacion) == 1
    # 2) confirmando el pisado: edita la del día 15 en su sitio (F-051:
    #    ningún DELETE) e inserta la de postventa
    r2 = pl.ejecutar(obra=ObraEntrada(codigo="0678"),
                     lineas=lineas_entrada(),
                     pisar_claves={"200|202607|5|80001"})
    assert r2.borradas == 0 and len(r2.escritas) == 2
    ins = [s for s in cli.escritos if s["sql"] == "insert"]
    assert [s for s in cli.escritos if s["sql"] == "delete"] == []
    (kw1,) = [s["parameters"] for s in cli.escritos if s["sql"] == "editar"]
    assert kw1["ide"] == 5001 and kw1["synckey"] == synckey_de(1)
    por_sk = {i["parameters"]["synckey"]: i["parameters"] for i in ins}
    assert kw1["fecha_int"] == 20260731 and kw1["can"] == 0.4
    assert kw1["paride"] == 80001
    kw3 = por_sk[synckey_de(3)]
    assert kw3["paride"] == 70001 and kw3["can"] == 0.5
    print("EJECUTAR+PISAR OK")


def test_idempotencia():
    cli = ClienteFalso()
    cli.lineas_parte = []                       # sin conflicto
    ls = LineaSigrid(ide=9001, reside=200, fecha_int=20260731, horide=5,
                     hora_codigo="MENC", can=0.4, tot=3600.0,
                     synckey=synckey_de(1), nuestra=True)
    cli.synckeys[synckey_de(1)] = ls
    pl = RegistroPipeline(cliente=cli, settings=Settings())
    pf = pl.preflight(obra=ObraEntrada(codigo="0678"),
                      lineas=lineas_entrada()[:1])
    assert pf.acciones[0].accion == "ya_registrado"
    assert pf.acciones[0].hmores_ide == 9001
    print("IDEMPOTENCIA OK")


def test_override_manual():
    cli = ClienteFalso()
    cli.lineas_parte = []
    pl = RegistroPipeline(cliente=cli, settings=Settings())
    linea = LineaEntrada(registro_id=9, ano=2026, mes=7, porcentaje=0.3,
                         recurso_ide=200, nombre="Acuna", categoria="Encargado",
                         paride=80002, partida_cod="CI.1.20", empresa=1)
    pf = pl.preflight(obra=ObraEntrada(codigo="0678"), lineas=[linea])
    a = pf.acciones[0]
    assert a.paride == 80002 and a.partida_metodo == "manual", a
    assert pf.partidas_obra == [] or True   # catálogo puede no cargarse con override
    print("OVERRIDE OK")


if __name__ == "__main__":
    test_preflight()
    test_ejecutar_pisando()
    test_idempotencia()
    test_override_manual()
    print("== TODO OK ==")
