# tests/test_f070_cabecera_fija.py
"""F-070 · La cabecera del cuadrante se queda fija arriba al hacer scroll.

Decisión del humano (D1, 2026-12-04): todo el bloque superior queda quieto y
solo se desplaza la zona de trabajadores (`.panel-tabla`), con la cabecera
de la tabla fija en lo alto de la zona y el scroll horizontal dentro (D2).
D3-D6 en (a): «Registrar en Sigrid» en tres zonas, su repintado conserva el
desplazamiento, AvPág/RePág/Inicio/Fin mueven la zona y en ventanas bajas se
aprietan los márgenes.

Tres familias, como el resto de tests del front:

- **CSS estático** (`styles.css`): las reglas de la disposición (R1-R6, R9,
  R12, R13, R15, R16, R19), leídas con un analizador mínimo que separa las
  reglas de primer nivel de las de cada `@media`.
- **Código REAL de `app.js` en `node`** con dobles mínimos: la medida de la
  cabecera (R7, R8), las teclas de página (R10, R11) y la ventana de
  registro (R16, R17).
- **No regresión** (R14, R18): lo que no debe cambiar.

Sin `node` los de lógica se saltan con su motivo; el reviewer los exige
`passed`. Sin red ni BBDD.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from tests.test_f042_sugerencias import CSS, JS, _funcion, _node, _plano
from tests.test_f050_modal_registro import ESCAPE, _registro
from tests.test_f064_pisado_vinculados import _conflicto

RAIZ = Path(__file__).resolve().parents[1]
HTML = (RAIZ / "templates" / "index.html").read_text(encoding="utf-8")
ARQUITECTURA = (RAIZ.parents[1] / "docs" / "ARCHITECTURE.md").read_text(
    encoding="utf-8")


# ============================ analizador CSS ============================= #
def _sin_comentarios(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)


def _bloques_media(css: str) -> list[tuple[str, str, int]]:
    """Cada `@media`: (condición, texto interior, posición en el fichero)."""
    bloques = []
    for m in re.finditer(r"@media\s*([^{]+)\{", css):
        nivel, i = 1, m.end()
        while nivel:
            nivel += {"{": 1, "}": -1}.get(css[i], 0)
            i += 1
        bloques.append((" ".join(m.group(1).split()), css[m.end():i - 1],
                        m.start()))
    return bloques


def _reglas(texto: str) -> list[tuple[list[str], dict[str, str]]]:
    """Las reglas de `texto` como (selectores, {propiedad: valor})."""
    reglas = []
    for sel, cuerpo in re.findall(r"([^{}]+)\{([^{}]*)\}", texto):
        decl = dict((p.strip(), v.strip()) for p, v in (
            d.split(":", 1) for d in cuerpo.split(";") if ":" in d))
        reglas.append(([" ".join(s.split()) for s in sel.split(",")], decl))
    return reglas


def _primer_nivel() -> list[tuple[list[str], dict[str, str]]]:
    """Las reglas de `styles.css` fuera de todo `@media`."""
    css = _sin_comentarios(CSS)
    for _, interior, _ in _bloques_media(css):
        css = css.replace(interior, "", 1)
    return _reglas(css)


def _regla(selector: str) -> dict[str, str]:
    """La única regla de primer nivel con exactamente ese selector."""
    reglas = [d for s, d in _primer_nivel() if s == [selector]]
    assert len(reglas) == 1, f"falta (o sobra) la regla «{selector}»"
    return reglas[0]


def _media(condicion: str) -> tuple[list[tuple[list[str], dict[str, str]]],
                                    int]:
    css = _sin_comentarios(CSS)
    bloques = [(t, p) for c, t, p in _bloques_media(css) if c == condicion]
    assert len(bloques) == 1, f"falta (o sobra) el @media {condicion}"
    return _reglas(bloques[0][0]), bloques[0][1]


# ================================ R1-R6 ================================== #
def test_f070_r1_la_pagina_es_una_columna_del_alto_de_la_ventana():
    body = _regla("body")
    assert {k: body.get(k) for k in ("display", "flex-direction", "height")} \
        == {"display": "flex", "flex-direction": "column", "height": "100vh"}


def test_f070_r1_el_bloque_superior_toma_su_alto_natural():
    assert _regla(".page-shell > .container > *") == {"flex": "none"}


def test_f070_r2_la_columna_llega_hasta_la_zona():
    shell = _regla(".page-shell")
    assert shell == {"padding": "clamp(22px, 3vw, 34px) 0 16px",
                     "flex": "1 1 auto", "display": "flex",
                     "flex-direction": "column"}
    assert _regla(".page-shell > .container") == {
        "flex": "1 1 auto", "display": "flex", "flex-direction": "column"}


def test_f070_r2_la_zona_ocupa_el_alto_libre_y_se_desplaza_en_los_dos_ejes():
    assert _regla(".page-shell > .container > .panel-tabla") == {
        "flex": "1 1 0", "min-height": "240px"}
    zona = _regla(".panel-tabla")
    assert zona.get("overflow") == "auto"
    assert "overflow-x" not in zona and "overflow-y" not in zona


def test_f070_r3_el_alto_lo_ajusta_css_sin_medirlo_en_js():
    """La columna flexible recalcula sola (ventana, aviso, fichas, fuentes):
    `app.js` no mide ni escribe el alto del bloque ni de la zona."""
    assert _regla(".page-shell > .container > .panel-tabla")["flex"] == "1 1 0"
    for prohibido in ("page-shell", "innerHeight", ".style.height",
                      "--alto-zona"):
        assert prohibido not in JS, prohibido
    assert "panel-tabla" not in _funcion("sincronizarAnchoTabla")


def test_f070_r4_la_cabecera_fija_y_opaca_en_lo_alto_de_la_zona():
    assert _regla(".panel-tabla thead") == {
        "position": "sticky", "top": "0", "z-index": "10",
        "background": "var(--paper)"}
    # Sin franjas: los bordes separados viajan con el `thead` fijo.
    assert _regla("#tabla") == {"border-collapse": "separate",
                                "border-spacing": "0"}
    # Y cada celda de las dos filas, opaca (las reglas de siempre).
    assert _regla(".filterable thead tr:first-child th")["background"] \
        == "var(--brand)"
    assert _regla(".filter-row th")["background"] == "var(--paper)"


def test_f070_r4_la_cabecera_va_dentro_de_la_zona_con_sus_columnas():
    """Horizontal: `thead` y cuerpo en la misma tabla y en el mismo
    contenedor de desplazamiento; `sticky` solo fija el eje vertical."""
    assert re.search(r'<div class="panel panel-tabla">\s*<table [^>]*'
                     r'id="tabla">\s*<thead id="cabecera-tabla"></thead>',
                     HTML)
    assert _regla(".panel-tabla")["overflow"] == "auto"
    assert "left" not in _regla(".panel-tabla thead")


def test_f070_r5_con_la_ventana_baja_vuelve_el_scroll_de_la_pagina():
    """El mínimo de la columna es su contenido (bloque + 240 px de zona):
    ni `.page-shell` ni `.container` llevan `min-height: 0`, y `body` no
    corta lo que desborda."""
    assert _regla(".page-shell > .container > .panel-tabla")["min-height"] \
        == "240px"
    for sel in (".page-shell", ".page-shell > .container"):
        assert "min-height" not in _regla(sel), sel
        assert "overflow" not in _regla(sel), sel
    body = _regla("body")
    assert "overflow" not in body and "overflow-y" not in body


def test_f070_r6_la_topbar_y_el_html_no_cambian():
    topbar = _regla(".topbar")
    assert {k: topbar[k] for k in ("position", "top", "z-index")} == {
        "position": "sticky", "top": "0", "z-index": "20"}
    assert '<header class="topbar">' in HTML
    assert '<main class="page-shell">\n    <div class="container">' in HTML
    assert "zona" not in HTML and "style=" not in HTML


# ================================ R7-R8 ================================== #
MEDIR = r"""
const props = [];
const document = {documentElement: {style: {
  setProperty: (k, v) => props.push([k, v])}}};
let cab = {offsetHeight: 84};
const $ = (s) => (s === "#cabecera-tabla" ? cab : null);
"""


def test_f070_r7_publica_el_alto_de_la_cabecera_en_la_variable():
    obs = _node("\n".join([
        MEDIR, _funcion("medirCabeceraTabla"),
        "medirCabeceraTabla(); cab = {offsetHeight: 131}; medirCabeceraTabla();",
        "process.stdout.write(JSON.stringify(props));"]))
    assert obs == [["--alto-cabecera-tabla", "84px"],
                   ["--alto-cabecera-tabla", "131px"]]


#: `enlazarEventos` REAL con `$` de mentira (como el de F-050 T15e) y un
#: `ResizeObserver` que apunta qué observa y con qué.
EVENTOS = r"""
const escuchas = {}; const observados = []; const nodos = {};
const $ = (s) => nodos[s] || (nodos[s] = {sel: s,
  addEventListener(ev, fn) { escuchas[s + " " + ev] = fn; },
  parentElement: {sel: s + " (su panel)"}});
const window = {addEventListener() {}};
const document = {addEventListener() {}};
const state = {soloPendientes: false};
class ResizeObserver {
  constructor(fn) { this.fn = fn; }
  observe(n) { observados.push([n.sel, this.fn]); }
}
let medidas = 0, anchos = 0;
function medirCabeceraTabla() { medidas += 1; }
function sincronizarAnchoTabla() { anchos += 1; }
function teclas() {} function copiarMesAnterior() {} function abrirCompletar() {}
"""


def test_f070_r7_un_resize_observer_vigila_la_cabecera():
    obs = _node("\n".join([
        EVENTOS, _funcion("enlazarEventos"),
        "enlazarEventos();",
        "const cab = observados.filter(([s]) => s === '#cabecera-tabla');",
        "cab.forEach(([, fn]) => fn());",
        "process.stdout.write(JSON.stringify({observados:",
        "  observados.map(([s]) => s), medidas, anchos}));"]))
    assert obs == {"observados": ["#tabla (su panel)", "#cabecera-tabla"],
                   "medidas": 1, "anchos": 0}


def test_f070_r8_sin_nodo_no_falla_y_la_regla_vale_0px():
    obs = _node("\n".join([
        MEDIR, _funcion("medirCabeceraTabla"),
        "cab = null; medirCabeceraTabla();",
        "process.stdout.write(JSON.stringify(props));"]))
    assert obs == []
    assert _regla(".panel-tabla")["scroll-padding-top"] \
        == "var(--alto-cabecera-tabla, 0px)"


# ================================== R9 =================================== #
def test_f070_r9_la_fila_queda_bajo_la_cabecera_fija():
    """`scrollIntoView` «nearest» mueve la zona (la página ya no tiene a
    dónde) y respeta su `scroll-padding-top`, el alto de la cabecera."""
    assert _regla(".panel-tabla")["scroll-padding-top"] \
        == "var(--alto-cabecera-tabla, 0px)"
    assert 'editor.scrollIntoView({ block: "nearest" });' in _funcion(
        "abrirEditor")
    assert 'if (tr) tr.scrollIntoView({ block: "nearest" });' in _funcion(
        "moverSeleccion")


# =============================== R10-R11 ================================= #
#: `teclas` y `paginarZona` REALES. La zona mide 600 px de alto visible y
#: la cabecera 84: una página son 516 px.
TECLAS = r"""
const state = {periodoEstado: "ABIERTO", editandoIde: null, seleccionIde: 7,
  seleccion: new Set()};
const llamadas = [];
const document = {activeElement: {tagName: "BODY"}};
const zona = {clientHeight: 600, scrollTop: 1000, scrollHeight: 5000};
const modal = {oculto: true};
function $(s) {
  if (s === ".panel-tabla") return zona;
  if (s === "#cabecera-tabla") return {offsetHeight: 84};
  if (s === "#modal-registro") {
    return {classList: {contains: (c) => c === "oculto" && modal.oculto}};
  }
  if (s === "#buscador") return {focus() { llamadas.push("buscador"); }};
  return null;
}
function moverSeleccion(d) { llamadas.push(["mover", d]); }
function abrirEditor() { llamadas.push("editor"); }
function cerrarEditor() { llamadas.push("cerrarEditor"); }
function copiarDeArriba() { llamadas.push("F7"); }
function copiarTrabajador() { llamadas.push("F8"); }
function deshacer() { llamadas.push("deshacer"); }
function fijarSeleccion() { llamadas.push("fijarSeleccion"); }
function abrirCompletar() { llamadas.push("completar"); }
function pulsar(key, desde) {
  if (desde !== undefined) zona.scrollTop = desde;
  const ev = {key, ctrlKey: false, metaKey: false, altKey: false,
    prevenida: false, preventDefault() { this.prevenida = true; }};
  teclas(ev);
  return [ev.prevenida, zona.scrollTop];
}
"""


def _teclas(cuerpo: str) -> dict:
    return _node("\n".join([
        TECLAS, _funcion("teclas"), _funcion("paginarZona"),
        "const obs = {};", cuerpo,
        "obs.llamadas = llamadas; obs.cursor = state.seleccionIde;",
        "process.stdout.write(JSON.stringify(obs));"]))


def test_f070_r10_avpag_y_repag_mueven_la_zona_una_pagina():
    obs = _teclas("""
      obs.abajo = pulsar("PageDown", 1000);
      obs.arriba = pulsar("PageUp", 1000);
      obs.tope = pulsar("PageUp", 200);
    """)
    assert obs["abajo"] == [True, 1516]
    assert obs["arriba"] == [True, 484]
    assert obs["tope"] == [True, 0]
    # El cursor no se mueve.
    assert obs["llamadas"] == [] and obs["cursor"] == 7


def test_f070_r10_inicio_y_fin_llevan_al_principio_y_al_final():
    obs = _teclas("""
      obs.inicio = pulsar("Home", 1000);
      obs.fin = pulsar("End", 1000);
    """)
    assert obs["inicio"] == [True, 0]
    assert obs["fin"] == [True, 5000]
    assert obs["llamadas"] == [] and obs["cursor"] == 7


def test_f070_r10_sin_cabecera_la_pagina_es_el_alto_visible():
    obs = _node("\n".join([
        TECLAS.replace('return {offsetHeight: 84};', "return null;"),
        _funcion("paginarZona"),
        "zona.scrollTop = 100; paginarZona('PageDown');",
        "process.stdout.write(JSON.stringify(zona.scrollTop));"]))
    assert obs == 700


def test_f070_r11_con_el_foco_en_un_campo_no_se_interceptan():
    obs = _teclas("""
      document.activeElement = {tagName: "INPUT"};
      obs.r = ["PageDown", "PageUp", "Home", "End"].map((k) => pulsar(k, 1000));
    """)
    assert obs["r"] == [[False, 1000]] * 4


def test_f070_r11_con_el_editor_abierto_no_se_interceptan():
    obs = _teclas("""
      state.editandoIde = 7;
      obs.r = ["PageDown", "PageUp", "Home", "End"].map((k) => pulsar(k, 1000));
    """)
    assert obs["r"] == [[False, 1000]] * 4


def test_f070_r11_con_una_ventana_abierta_no_se_interceptan():
    obs = _teclas("""
      modal.oculto = false;
      obs.r = ["PageDown", "PageUp", "Home", "End"].map((k) => pulsar(k, 1000));
    """)
    assert obs["r"] == [[False, 1000]] * 4
    assert obs["llamadas"] == []


# ================================= R12 =================================== #
def test_f070_r12_los_paneles_flotantes_por_encima_de_la_cabecera():
    z = int(_regla(".panel-tabla thead")["z-index"])
    for sel in (".topbar", ".sugerencias", ".panel-partida"):
        assert z < int(_regla(sel)["z-index"]), sel
    for sel in (".sugerencias", ".panel-partida"):
        assert _regla(sel)["position"] == "fixed", sel


def test_f070_r12_cuelgan_de_body_y_siguen_a_su_campo_al_desplazar():
    """El `scroll` de la zona no burbujea: llega a `window` en captura."""
    for nombre in ("montarAutocompletado", "montarSelectorPartida"):
        cuerpo = _funcion(nombre)
        assert "document.body.appendChild(panel);" in cuerpo, nombre
        assert 'window.addEventListener("scroll", recolocar, true);' \
            in cuerpo, nombre


# ================================= R13 =================================== #
def test_f070_r13_una_sola_raya_entre_subfilas_y_entre_trabajadores():
    """Con bordes separados, la raya entre subfilas saldría doble (el
    `border-bottom` de una y el `border-top` discontinuo de la siguiente):
    se quita el de abajo de las celdas por línea de la fila que precede a
    una subfila; las del trabajador (`rowspan`) bajan hasta el final."""
    assert _regla("#tabla")["border-collapse"] == "separate"
    assert _regla("#cuerpo tr:has(+ tr.subfila) > td:not([rowspan])") == {
        "border-bottom": "none"}
    assert _regla("tr.fila.subfila td") == {
        "border-top": "1px dashed var(--line)"}
    # Ninguna otra regla del cuerpo pone borde arriba: entre trabajadores,
    # solo el `border-bottom` de la última subfila.
    for sel, decl in _primer_nivel():
        for s in sel:
            if s != "tr.fila.subfila td" and re.search(
                    r"(#cuerpo|tbody|tr\.fila)\b.*\btd\b", s):
                assert not {"border", "border-top"} & set(decl), (s, decl)


# ================================= R14 =================================== #
def test_f070_r14_lo_que_no_cambia_de_la_tabla():
    anchos = _plano(_funcion("sincronizarAnchoTabla"))
    assert "const disponible = tabla.parentElement.clientWidth;" in anchos
    assert ('new ResizeObserver(() => sincronizarAnchoTabla())'
            '.observe($("#tabla").parentElement);') in _plano(
        _funcion("enlazarEventos"))
    # El cursor, el editor y los paneles siguen como estaban.
    assert _funcion("moverSeleccion").count("scrollIntoView") == 1
    assert "scrollPadding" not in JS
    for nombre in ("renderCabeceraTabla", "construirFila", "abrirEditor",
                   "colocarSugerencias", "posicionSugerencias"):
        cuerpo = _funcion(nombre)
        assert "paginarZona" not in cuerpo and "alto-cabecera" not in cuerpo


# ================================= R15 =================================== #
def test_f070_r15_en_ventanas_bajas_mas_alto_para_la_zona():
    reglas, posicion = _media("(max-height: 800px)")
    assert reglas == [
        ([".pie-ayuda"], {"display": "none"}),
        ([".page-shell"], {"padding-top": "12px"}),
        ([".page-header"], {"margin-bottom": "10px"}),
        ([".toolbar"], {"margin-bottom": "10px"}),
    ]
    # Después de las reglas que aprieta (misma especificidad: si no, pierde).
    css = _sin_comentarios(CSS)
    for sel in (".page-shell {", ".page-header {", ".toolbar {",
                ".pie-ayuda {"):
        assert css.index(sel) < posicion, sel


# =============================== R16-R17 ================================= #
SELECTORES_R16 = {
    ".modal:has(> .zona-registro)": {
        "display": "flex", "flex-direction": "column", "overflow": "hidden"},
    ".modal:has(> .zona-registro) > *": {"flex": "none"},
    ".modal:has(> .zona-registro) > .zona-registro": {
        "flex": "0 1 auto", "min-height": "0", "overflow": "auto"},
    ".zona-registro thead": {"position": "sticky", "top": "0",
                             "z-index": "2", "background": "var(--paper)"},
    ".zona-registro .tabla-reg": {"border-collapse": "separate",
                                  "border-spacing": "0"},
}


def test_f070_r16_las_reglas_de_las_tres_zonas_del_registro():
    for sel, decl in SELECTORES_R16.items():
        assert _regla(sel) == decl, sel
    con_zona = [s for s, _ in _primer_nivel()
                if any("zona-registro" in x for x in s)]
    assert sorted(x for s in con_zona for x in s) == sorted(SELECTORES_R16)
    # Tras `.modal .tabla-reg` (misma especificidad: si fuera antes, perdería).
    selectores = [s for s, _ in _primer_nivel()]
    assert selectores.index([".zona-registro .tabla-reg"]) > \
        selectores.index([".modal .tabla-reg"])


#: `pintarModalPreflight` REAL; las secciones de cada obra que no se miran
#: aquí, con un marcador (lo que importa es dónde caen).
MODAL = r"""
const MESES = ['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'];
const state = {anio: 2026, mes: 9, trabajadores: [{ide: 77, nombre: "ANA"}]};
const dom = {html: null};
function abrirModal(h) { dom.html = h; }
function $(s) { return {addEventListener() {}}; }
const document = {querySelectorAll: () => []};
function cabeceraPaquete() {
  return {titulo: " · 3 trabajadores", detalle: '<p class="detalle-paquete">D</p>'};
}
function seccionIncidencias() { return "<h4>INCIDENCIAS</h4>"; }
function pintarRachas() { return "<h4>RACHAS</h4>"; }
function pintarCierresRacha() { return "<h4>CIERRES</h4>"; }
function pintarNoCoincide() { return "<h4>NO COINCIDE</h4>"; }
function pintarSobrantes() { return "<h3>SOBRANTES</h3>"; }
function registroEjecutar() {} function repreflightPartida() {}
function abrirSelectorPartida() {}
"""

FUNCIONES_MODAL = ("fmtPct", "pctNuevas", "rotuloConflicto",
                   "textoPartidaAccion", "rotuloOrigen", "diaMes",
                   "nombreTrabajador", "pintarModalPreflight")

ZONA = '<div class="zona-registro" id="registro-zona">'


def _obra_completa(ide: int) -> dict:
    return {"obra": {"ide": ide, "codigo": f"0{ide}", "nombre": "Obra"},
            "ok": True, "forzada_pruebas": True,
            "obra_destino": {"codigo": "0404"}, "partes": [],
            "acciones": [], "conflictos": [_conflicto(f"{ide}|202609|31|1")],
            "incidencias": [1], "rachas": [1], "cierres_racha": [1],
            "no_coincide": [1]}


def _modal(pf: dict, paquete: bool = True) -> str:
    return _node("\n".join([
        _registro(), ESCAPE, MODAL, *(_funcion(f) for f in FUNCIONES_MODAL),
        f"registro.paquete = {'{nombres: []}' if paquete else 'null'};",
        "pintarModalPreflight(" + json.dumps(pf, ensure_ascii=False) + ");",
        "process.stdout.write(JSON.stringify(dom.html));"]))


def _zonas(pagina: str) -> tuple[str, str, str]:
    assert pagina.count(ZONA) == 1, "la zona, una vez"
    antes, resto = pagina.split(ZONA)
    i = resto.rindex('<div class="pie-modal">')
    dentro, despues = resto[:i], resto[i:]
    assert dentro.endswith("</div>"), "el pie, justo después de la zona"
    return antes, dentro[:-len("</div>")], despues


def test_f070_r16_titulo_arriba_obras_en_la_zona_y_pie_abajo():
    pagina = _modal({"ok": True, "obras": [_obra_completa(694),
                                            _obra_completa(700)],
                     "sobrantes": [1]})
    antes, dentro, despues = _zonas(pagina)
    assert antes == ("<h2>Registrar en Sigrid · sep 2026 · 3 trabajadores"
                     '</h2><p class="detalle-paquete">D</p>')
    assert dentro.startswith("<h3>Obra 0694 · Obra</h3>")
    assert dentro.count("<h3>Obra 0700 · Obra</h3>") == 1
    for texto in ('<div class="aviso-pruebas">',
                  '<table class="tabla-reg"><thead>', '<div class="conflicto">',
                  "<h4>INCIDENCIAS</h4>", "<h4>RACHAS</h4>",
                  "<h4>CIERRES</h4>"):
        assert dentro.count(texto) == 2, texto
    assert dentro.endswith("<h4>NO COINCIDE</h4><h3>SOBRANTES</h3>")
    assert despues.startswith('<div class="pie-modal">')
    assert "Cancelar" in despues and 'id="btn-ejecutar-registro"' in despues
    assert "<table" not in antes + despues


def test_f070_r16_sin_paquete_ni_obras_la_zona_vacia_y_el_pie():
    pagina = _modal({"ok": True, "obras": []}, paquete=False)
    antes, dentro, despues = _zonas(pagina)
    assert antes == "<h2>Registrar en Sigrid · sep 2026</h2>"
    assert dentro == ""
    assert despues.startswith('<div class="pie-modal">')


def test_f070_r16_la_zona_es_hija_directa_del_modal():
    """`.modal:has(> .zona-registro)`: lo pintado va tal cual dentro de
    `.modal` (`abrirModal`); antes de la zona, todo `<div>` está cerrado."""
    pagina = _modal({"ok": True, "obras": [_obra_completa(694)]})
    antes, _, _ = _zonas(pagina)
    assert antes.count("<div") == antes.count("</div>")
    assert '<div class="modal">${html}</div>' in _funcion("abrirModal")


def _arnes_repintado() -> str:
    from tests.test_f054_modal_cero import ARNES
    arnes = ARNES.replace(
        "function $(sel) {\n",
        'function $(sel) {\n  if (sel === "#registro-zona") return dom.zona;\n')
    arnes = arnes.replace(
        "  dom.oculto = false; dom.html = h;\n",
        "  dom.oculto = false; dom.html = h;\n"
        "  dom.zona = h.includes('id=\"registro-zona\"')\n"
        "    ? {scrollTop: 0, n: (dom.nz = (dom.nz || 0) + 1)} : null;\n")
    assert arnes.count("registro-zona") == 2, "el arnés de F-054 cambió"
    return arnes


def _repintado(cuerpo: str) -> dict:
    from tests.test_f054_modal_cero import FUNCIONES, _pf
    return _node("\n".join([
        _registro(), ESCAPE, _arnes_repintado(),
        *(_funcion(f) for f in FUNCIONES),
        "const D = " + json.dumps({"pf": _pf()}, ensure_ascii=False) + ";",
        "(async () => { const obs = {};", cuerpo,
        "process.stdout.write(JSON.stringify(obs)); })();"]))


def test_f070_r17_repintar_tras_cambiar_una_partida_conserva_el_scroll():
    obs = _repintado("""
      await abrir(D.pf);
      dom.zona.scrollTop = 345;
      await repetir(694, D.pf);
      obs.zona = [dom.zona.n, dom.zona.scrollTop];
    """)
    assert obs == {"zona": [2, 345]}


def test_f070_r17_un_preflight_nuevo_empieza_arriba():
    obs = _repintado("""
      await abrir(D.pf);
      dom.zona.scrollTop = 345;
      await abrir(D.pf);
      obs.zona = [dom.zona.n, dom.zona.scrollTop];
    """)
    assert obs == {"zona": [2, 0]}


# ================================= R18 =================================== #
def test_f070_r18_sincronizar_y_completar_no_cambian():
    assert "zona-registro" not in _funcion("pintarTraerSigrid")
    assert "zona-registro" not in _funcion("abrirCompletar")
    assert _regla(".modal") == {
        "background": "var(--paper)", "border-radius": "var(--radius)",
        "width": "min(1060px, calc(100% - 40px))", "max-height": "86vh",
        "overflow": "auto",
        "box-shadow": "0 24px 60px -20px rgba(29,32,36,.6)",
        "padding": "22px 26px"}
    assert _regla(".modal .completar-candidatas") == {
        "max-height": "220px", "overflow-y": "auto",
        "border": "1px solid var(--line-strong)", "border-radius": "8px",
        "margin-top": "6px"}
    assert _regla(".zona-traer thead") == {
        "position": "sticky", "top": "0", "z-index": "2",
        "background": "var(--paper)"}


# ================================= R19 =================================== #
def test_f070_r19_lista_cerrada_de_reglas_sticky():
    fijas = [s for s, d in _reglas(_sin_comentarios(CSS))
             if "sticky" in d.get("position", "")]
    assert fijas == [[".topbar"], [".panel-tabla thead"],
                     [".zona-traer thead"], [".zona-registro thead"]]


# ================================= R20 =================================== #
def test_f070_r20_la_arquitectura_lo_cuenta():
    seccion = ARQUITECTURA.split("### `dedicacion-front`")[1].split("\n### ")[0]
    texto = _plano(seccion)
    for frase in ("F-070", "la página no se desplaza",
                  "zona de trabajadores", "cabecera", "fija",
                  "horizontal", "AvPág", "RePág", "Inicio", "Fin",
                  "Registrar en Sigrid", "zona-registro"):
        assert frase in texto, frase
