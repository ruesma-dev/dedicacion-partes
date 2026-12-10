# tests/test_f088_excel_al_registrar.py
"""F-088 · Al pulsar «Registrar», el navegador descarga solo el Excel de lo
que se manda a registrar (front; specs/F-088-incidencias-registro-excel).

- R3: `pfParaExportar` (puro) recorta el `pf` a lo que el Excel necesita.
- R7: el pie del modal sigue con «Cancelar» y «Registrar», sin botón nuevo.
- R1, R2, R4-R6: `registroEjecutar` lanza `POST …/registro/enviado.xlsx`
  justo antes de `registro/ejecutar` y sin esperarla; `ejecutar` sale con el
  mismo cuerpo y su desenlace no cambia, vaya el Excel bien, mal o siga en
  vuelo; bien, se descarga con el nombre de la cabecera; mal, un aviso.

Se ejecuta el código REAL de `conEmpresa`, `api`, `esCorteDelProxy`,
`esperarRegistroCortado`, `registroEjecutar`, `pfParaExportar`,
`descargarExcelRegistro` y `descargarExcel` en node con dobles de `fetch`,
`$`, `document`, `URL`, `toast`, `cerrarModal`, `cargarPeriodo` y
`setTimeout`. Sin red ni BBDD; sin `node` se saltan (el reviewer los exige
`passed`).
"""
from __future__ import annotations

import json
import re

import pytest

from tests.test_f042_sugerencias import JS, _funcion, _node
from tests.test_f050_modal_registro import _modal
from tests.test_f050_modal_registro import _obra as _obra_modal

URL_EXCEL = "/api/v1/periodos/2026/10/registro/enviado.xlsx"
URL_EJECUTAR = "/api/v1/periodos/2026/10/registro/ejecutar"


def _constante(nombre: str) -> str:
    m = re.search(rf"^const {nombre} = .*?;$", JS, re.MULTILINE)
    assert m, f"no existe la constante {nombre} en app.js"
    return m.group(0)


def _si_existe(trozo) -> str:
    """El código de app.js si existe; si no, nada: antes del cambio, los
    tests fallan por lo que hace la pantalla y no por lo que falta."""
    try:
        return trozo()
    except AssertionError:
        return ""


# ================================ R3 ===================================== #
PF = {
    "ok": True, "no_vigentes": [3], "extra": {"x": 1},
    "obras": [{
        "obra": {"ide": 100, "codigo": "0101", "nombre": "Norte"},
        "ok": True, "error": None, "forzada_pruebas": False,
        "obra_destino": {"codigo": "0101"}, "partes": [{"cod": "P"}],
        "acciones": [{"registro_id": 1}], "vinculados": [],
        "conflictos": [{"clave": "k"}], "incidencias": [], "rachas": [],
        "cierres_racha": [], "no_coincide": [],
        "partidas_obra": [{"ide": 1}] * 3, "partidas_postventa": [{"ide": 2}],
        "inventada": 7,
    }],
    "sobrantes": [{"clave": "cero:1"}],
}
CLAVES_OBRA = ["obra", "ok", "error", "forzada_pruebas", "obra_destino",
               "partes", "acciones", "vinculados", "conflictos",
               "incidencias", "rachas", "cierres_racha", "no_coincide"]


def test_f088_r3_recorte_del_pf():
    r = _node("\n".join([
        _constante("CLAVES_PF_OBRA"), _funcion("pfParaExportar"),
        "const pf = " + json.dumps(PF) + ";",
        "const antes = JSON.stringify(pf);",
        "const salida = pfParaExportar(pf);",
        "process.stdout.write(JSON.stringify({ salida,"
        " intacto: JSON.stringify(pf) === antes }));"]))
    assert r["intacto"] is True
    assert list(r["salida"]) == ["obras", "sobrantes"]
    [obra] = r["salida"]["obras"]
    assert list(obra) == CLAVES_OBRA
    assert all(obra[k] == PF["obras"][0][k] for k in CLAVES_OBRA)
    assert r["salida"]["sobrantes"] == PF["sobrantes"]


def test_f088_r3_recorte_de_un_pf_vacio():
    r = _node("\n".join([
        _constante("CLAVES_PF_OBRA"), _funcion("pfParaExportar"),
        "process.stdout.write(JSON.stringify([pfParaExportar(null),"
        " pfParaExportar({ obras: [{ ok: false }] })]));"]))
    assert r == [{"obras": [], "sobrantes": []},
                 {"obras": [{"ok": False}], "sobrantes": []}]


def test_f088_r3_es_pura():
    cuerpo = re.sub(r"//[^\n]*", "", _funcion("pfParaExportar"))
    for prohibido in ("document.", "$(", "state.", "registro.", "fetch"):
        assert prohibido not in cuerpo, prohibido


# ================================ R7 ===================================== #
def test_f088_r7_el_pie_sigue_con_cancelar_y_registrar():
    html = _modal([_obra_modal([])])["html"]
    pie = html[html.index('<div class="pie-modal">'):]
    assert re.findall(r"<button[^>]*>([^<]*)</button>", pie) == [
        "Cancelar", "Registrar"]


# ============================ R1, R2, R4-R6 ============================== #
#: Respuestas de `fetch` por fase: `{status, cuerpo}` (cuerpo `None`: no es
#: JSON), `'red'` (rechaza) o `'colgada'` (no resuelve nunca). El Excel bien
#: lleva `blob` y su `Content-Disposition` (`cabecera`); `lenta`, la respuesta
#: llega tras unas vueltas del bucle (después de la de `ejecutar`).
FETCH = r"""
async function fetch(url, op) {
  const fase = url.includes("enviado.xlsx") ? "excel"
    : url.includes("ejecutar") ? "ejecutar" : "otra";
  log.push([fase, url, op && op.method, op && op.body ? JSON.parse(op.body) : null]);
  const r = RESP[fase];
  if (r === "red") throw new TypeError("Failed to fetch");
  if (r === "colgada") return new Promise(() => {});
  if (r.lenta) for (let i = 0; i < 5; i++) await tick();
  return { ok: r.status >= 200 && r.status < 300, status: r.status,
    headers: { get: (h) => h.toLowerCase() === "content-disposition"
      ? (r.cabecera === undefined ? null : r.cabecera) : null },
    blob: async () => ({ blob: "xlsx" }),
    json: async () => { if (r.cuerpo === null) throw new SyntaxError("no json");
      return r.cuerpo; } };
}
"""

ARNES = r"""
var state = { anio: 2026, mes: 10, empresa: 28 };
var log = []; var avisos = []; var recargas = []; var temporizadores = [];
var descargas = []; var revocadas = []; var modal = { cerrado: false };
function El(t) { return { disabled: false, textContent: t }; }
var botones = { '#btn-ejecutar-registro': El('Registrar'),
                '#btn-registro': El('Registrar en Sigrid') };
function $(sel) { return botones[sel]; }
var marcadas = { '.chk-pisar:checked': [{ value: 'k1' }, { value: 'cierre:9' }],
                 '.chk-cero:checked': [{ value: 'cero:5' }] };
var document = {
  querySelectorAll: (s) => marcadas[s] || [],
  body: { dataset: { usuario: 'u' }, appendChild(a) { a.enDom = true; } },
  createElement: (t) => ({ tag: t, enDom: false, remove() { this.enDom = false; },
    click() { descargas.push({ href: this.href, download: this.download,
      enDom: this.enDom, modalCerrado: modal.cerrado }); } }),
};
var URL = { createObjectURL: (b) => "blob:1", revokeObjectURL: (u) => revocadas.push(u) };
function toast(m, e = false, fijo = false) {
  const a = { m, e: !!e, fijo: !!fijo }; avisos.push(a);
  return { remove() { a.quitado = true; } }; }
function cerrarModal() { modal.cerrado = true; }
async function cargarPeriodo(a, m) { recargas.push([a, m]); }
function setTimeout(f, ms) { temporizadores.push({ f, ms }); }
function nTrabajadores(n) { return `${n} trabajadores`; }
const tick = () => new Promise((r) => setImmediate(r));
"""

PF_MODAL = {"ok": True, "obras": [{"obra": {"codigo": "0101"}, "ok": True,
                                   "partidas_obra": [1, 2],
                                   "acciones": [{"registro_id": 1}]}],
            "sobrantes": [{"clave": "cero:5", "hmores_ide": 5},
                          {"clave": "cero:6", "hmores_ide": 6}]}

EXCEL_BIEN = {"status": 200, "cuerpo": None,
              "cabecera": 'attachment; filename="registro_sigrid_202610_emp28_'
                          '20261210-090507.xlsx"'}
EJECUTAR_BIEN = {"status": 200, "cuerpo": {"ok": True, "obras": [
    {"escritas": [1, 2], "omitidas": [], "pendientes_confirmacion": []}]}}


def _programa(resp: dict, cuerpo_js: str, paquete: bool = False) -> dict:
    return _node("\n".join([
        ARNES, FETCH, "const RESP = " + json.dumps(resp) + ";",
        _constante("ESPERA_RECARGA_TRAS_CORTE"), _constante("registro"),
        _si_existe(lambda: _constante("CLAVES_PF_OBRA")),
        _funcion("conEmpresa"), _funcion("api"), _funcion("esCorteDelProxy"),
        _funcion("esperarRegistroCortado"), _funcion("registroEjecutar"),
        _si_existe(lambda: _funcion("pfParaExportar")),
        _si_existe(lambda: _funcion("descargarExcelRegistro")),
        _si_existe(lambda: _funcion("descargarExcel")),
        "registro.pf = " + json.dumps(PF_MODAL) + ";",
        "registro.trabajadorIde = 14;",
        ("registro.paquete = { ides: [14, 15] };" if paquete else ""),
        "function foto() { return JSON.parse(JSON.stringify({ log, avisos,",
        "  recargas, modal, descargas, revocadas, botones,",
        "  esperas: temporizadores.map((t) => t.ms) })); }",
        "(async () => {", cuerpo_js, "})();",
    ]))


def _registrar(resp: dict, paquete: bool = False) -> dict:
    return _programa(resp, "\n".join([
        "await registroEjecutar();",
        "for (let i = 0; i < 10; i++) await tick();",
        "process.stdout.write(JSON.stringify(foto()));"]), paquete)


def _cuerpo_ejecutar_de_hoy(paquete: bool = False) -> dict:
    cuerpo = {"pisar_claves": ["k1", "cierre:9"], "trabajador_ide": 14,
              "usuario": "u",
              "sobrantes_a_cero": [{"clave": "cero:5", "hmores_ide": 5}]}
    if paquete:
        cuerpo["trabajador_ides"] = [14, 15]
    return cuerpo


@pytest.mark.parametrize("paquete", [False, True])
def test_f088_r1_r2_el_excel_sale_antes_que_ejecutar_y_con_el_cuerpo(paquete):
    r = _registrar({"excel": EXCEL_BIEN, "ejecutar": EJECUTAR_BIEN}, paquete)
    fases = [x[0] for x in r["log"]]
    assert fases == ["excel", "ejecutar"]
    _, url, metodo, cuerpo = r["log"][0]
    assert (url, metodo) == (URL_EXCEL + "?empresa=28", "POST")
    assert cuerpo == {
        "preflight": {"obras": [{"obra": {"codigo": "0101"}, "ok": True,
                                 "acciones": [{"registro_id": 1}]}],
                      "sobrantes": PF_MODAL["sobrantes"]},
        "pisar_claves": ["k1", "cierre:9"], "cero_claves": ["cero:5"]}
    # R4: `ejecutar` con el mismo cuerpo que hoy.
    _, url_e, metodo_e, cuerpo_e = r["log"][1]
    assert (url_e, metodo_e) == (URL_EJECUTAR + "?empresa=28", "POST")
    assert cuerpo_e == _cuerpo_ejecutar_de_hoy(paquete)


def test_f088_r4_ejecutar_no_espera_al_excel_colgado():
    r = _registrar({"excel": "colgada", "ejecutar": EJECUTAR_BIEN})
    assert [x[0] for x in r["log"]] == ["excel", "ejecutar"]
    assert r["modal"]["cerrado"] is True
    assert r["avisos"] == [{"m": "Sigrid: 2 escritas · 0 omitidas · 0 "
                                 "pendientes de confirmar", "e": False,
                            "fijo": False}]
    assert r["descargas"] == []


@pytest.mark.parametrize("excel", [
    pytest.param(EXCEL_BIEN, id="excel-bien"),
    pytest.param({"status": 500, "cuerpo": {"error": "fallo"}}, id="excel-mal"),
    pytest.param("red", id="excel-red"),
    pytest.param("colgada", id="excel-colgado"),
])
@pytest.mark.parametrize("ejecutar, esperado", [
    pytest.param(EJECUTAR_BIEN, "bien", id="ejecutar-bien"),
    pytest.param({"status": 502, "cuerpo": {"error": "Backend inaccesible"}},
                 "corte", id="ejecutar-502"),
    pytest.param({"status": 422, "cuerpo": {"error": "líneas inválidas"}},
                 "error", id="ejecutar-422"),
])
def test_f088_r4_el_desenlace_de_ejecutar_es_el_de_hoy(excel, ejecutar,
                                                       esperado):
    r = _registrar({"excel": excel, "ejecutar": ejecutar})
    # Lo del registro: sin los avisos del Excel.
    avisos = [a for a in r["avisos"] if "Excel" not in a["m"]]
    if esperado == "bien":
        assert r["modal"]["cerrado"] is True
        assert avisos == [{"m": "Sigrid: 2 escritas · 0 omitidas · 0 "
                                "pendientes de confirmar", "e": False,
                           "fijo": False}]
    elif esperado == "corte":
        assert r["modal"]["cerrado"] is True
        assert r["esperas"] == [60000]
        [aviso] = avisos
        assert aviso["fijo"] is True
        assert "El registro sigue en curso en el servidor" in aviso["m"]
        assert r["botones"]["#btn-registro"]["disabled"] is True
    else:
        assert r["modal"]["cerrado"] is False
        assert avisos == [{"m": "líneas inválidas", "e": True, "fijo": False}]
        assert r["botones"]["#btn-ejecutar-registro"] == {
            "disabled": False, "textContent": "Registrar"}
    # Ni preflight ni un segundo ejecutar.
    assert [x[0] for x in r["log"]] == ["excel", "ejecutar"]


def test_f088_r5_descarga_con_el_nombre_de_la_cabecera_tras_cerrar():
    r = _registrar({"excel": {**EXCEL_BIEN, "lenta": True},
                    "ejecutar": EJECUTAR_BIEN})
    assert r["descargas"] == [{
        "href": "blob:1", "enDom": True, "modalCerrado": True,
        "download": "registro_sigrid_202610_emp28_20261210-090507.xlsx"}]
    assert not [a for a in r["avisos"] if "Excel" in a["m"]]


def test_f088_r5_sin_cabecera_el_nombre_por_defecto():
    excel = {"status": 200, "cuerpo": None}
    r = _programa({"excel": excel, "ejecutar": "colgada"}, "\n".join([
        "registroEjecutar(); await tick(); await tick();",
        "process.stdout.write(JSON.stringify(foto()));"]))
    [d] = r["descargas"]
    assert d["download"] == "registro_sigrid.xlsx"
    assert d["modalCerrado"] is False       # el registro sigue en vuelo
    assert r["revocadas"] == ["blob:1"]


@pytest.mark.parametrize("excel, motivo", [
    ({"status": 500, "cuerpo": {"error": "fallo concreto"}}, "fallo concreto"),
    ({"status": 404, "cuerpo": None}, "Error HTTP 404"),
    ("red", "Failed to fetch"),
])
def test_f088_r6_el_excel_que_falla_solo_avisa(excel, motivo):
    r = _registrar({"excel": excel, "ejecutar": EJECUTAR_BIEN})
    assert {"m": f"No se pudo descargar el Excel del registro: {motivo}",
            "e": True, "fijo": False} in r["avisos"]
    assert r["descargas"] == []
    assert len(r["avisos"]) == 2            # el del Excel y el del registro


def test_f088_r6_la_descarga_nunca_rechaza():
    r = _programa({"excel": "red", "ejecutar": "colgada"}, "\n".join([
        "let rechazo = null;",
        "await descargarExcelRegistro({ preflight: {} })"
        ".catch((e) => { rechazo = String(e); });",
        "process.stdout.write(JSON.stringify({ rechazo, avisos }));"]))
    assert r["rechazo"] is None
    assert r["avisos"] == [{"m": "No se pudo descargar el Excel del registro: "
                                 "Failed to fetch", "e": True, "fijo": False}]


def test_f088_r1_sin_empresa_la_ruta_sin_query():
    r = _programa({"excel": EXCEL_BIEN, "ejecutar": EJECUTAR_BIEN}, "\n".join([
        "state.empresa = null;",
        "await registroEjecutar(); await tick();",
        "process.stdout.write(JSON.stringify(foto()));"]))
    assert r["log"][0][1] == URL_EXCEL
