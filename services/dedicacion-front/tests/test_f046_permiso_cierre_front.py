# tests/test_f046_permiso_cierre_front.py
"""F-046 · «Cerrar periodo» y «Reabrir» solo para quien la api dice (front).

El front no decide: pinta los dos botones según `puede_cerrar_periodo` del
cuadrante (R16 de la api) y enseña el 403 como cualquier otro error. Sin
lista de usuarios en `app.js`.

Trazabilidad con `specs/F-046-permiso-cerrar-periodo/requirements.md`:

  - R17: sin `puede_cerrar_periodo: true` (`false`, `null` o ausente), los
    dos botones ocultos; el aviso «Periodo cerrado» sigue con el mes cerrado.
  - R18: con `true`, «Cerrar periodo» con el mes abierto y «Reabrir» con el
    mes cerrado, como hoy.
  - R19: el 403 sale en el aviso de error sin recargar el periodo.
  - R20: el resto de la cabecera, igual con y sin permiso.

Se ejecuta el código REAL de `app.js` en `node` (patrón de
`test_f063_filtro_incidencia.py`) con un DOM de mentira que guarda las clases
y el `disabled` de cada nodo. Sin `node`, se saltan con su motivo; el
reviewer los exige `passed`. Sin red ni BBDD; las cuentas, de ejemplo.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess

import pytest

from tests.test_f063_filtro_incidencia import JS, _const, _funcion

#: Lo que carga `renderCabecera` (F-063, F-067).
CABECERA = ("renderCabecera", "tiposIncidenciaDelMes", "tieneIncidencia")

#: DOM de mentira: `classList` de verdad (con `force`), `disabled`, hijos y
#: oyentes. `foto()` devuelve, por selector tocado, si está oculto y si está
#: deshabilitado.
DOM = r"""
function nodo() {
  const clases = new Set();
  return { className: "", textContent: "", title: "", disabled: false,
    hijos: [], oyentes: {}, type: "", checked: false,
    classList: {
      toggle(c, force) {
        const poner = force === undefined ? !clases.has(c) : !!force;
        if (poner) clases.add(c); else clases.delete(c);
        return poner;
      },
      contains(c) { return clases.has(c); },
      add(c) { clases.add(c); }, remove(c) { clases.delete(c); } },
    set innerHTML(v) { this.hijos = []; },
    appendChild(h) { this.hijos.push(h); return h; },
    addEventListener(ev, f) { this.oyentes[ev] = f; } };
}
const nodos = {};
var $ = (sel) => (nodos[sel] = nodos[sel] || nodo());
var document = { createElement: () => nodo() };
function renderTabla() {}
function guardarPrefsTabla() {}
function foto() {
  const f = {};
  Object.keys(nodos).sort().forEach((s) => {
    f[s] = { oculto: nodos[s].classList.contains("oculto"),
             disabled: nodos[s].disabled, texto: nodos[s].textContent,
             clase: nodos[s].className,
             hijos: nodos[s].hijos.map((h) => h.textContent) };
  });
  return f;
}
"""


def _node(programa: str) -> object:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node no está instalado: los tests de lógica de F-046 "
                    "no se ejecutan")
    salida = subprocess.run([node, "-"], input=programa, capture_output=True,
                            text=True, encoding="utf-8", timeout=30,
                            check=False)
    assert salida.returncode == 0, salida.stderr
    return json.loads(salida.stdout)


def _estado(periodo: str, puede: object) -> dict:
    estado = {"anio": 2026, "mes": 11, "periodoEstado": periodo,
              "trabajadores": [], "filtroEstado": None,
              "filtroIncidencia": None, "verVinculados": True,
              "resumen": {"total": 0, "ok": 0, "falta": 0, "exceso": 0,
                          "sin_carga": 0}}
    if puede is not None:
        estado["puedeCerrarPeriodo"] = puede
    return estado


def _cabecera(periodo: str, puede: object) -> dict:
    """Pinta la cabecera con el código real y devuelve la foto del DOM."""
    funciones = [_funcion(f) for f in CABECERA]
    assert all(funciones), "falta en app.js alguna función de la cabecera"
    return _node("\n".join([
        _const("MESES"), *funciones, DOM,
        "var state = " + json.dumps(_estado(periodo, puede)) + ";",
        "renderCabecera();",
        "process.stdout.write(JSON.stringify(foto()));"]))


def _visibles(foto: dict) -> dict[str, bool]:
    """¿Se ve cada uno de los tres elementos del cierre? Uno que la
    cabecera no toca se queda como lo pinta `index.html`: visible."""
    return {s: not foto.get(s, {"oculto": False})["oculto"]
            for s in ("#btn-cerrar", "#btn-reabrir", "#aviso-cerrado")}


# ================================== R17 ================================= #
@pytest.mark.parametrize("puede", [False, None])
def test_f046_r17_sin_permiso_mes_abierto_ningun_boton(puede):
    assert _visibles(_cabecera("ABIERTO", puede)) == {
        "#btn-cerrar": False, "#btn-reabrir": False,
        "#aviso-cerrado": False}


@pytest.mark.parametrize("puede", [False, None])
def test_f046_r17_sin_permiso_mes_cerrado_aviso_sin_reabrir(puede):
    """D5 (a): el aviso «Periodo cerrado: solo lectura.» sigue; el botón
    «Reabrir», que vive dentro, no."""
    assert _visibles(_cabecera("CERRADO", puede)) == {
        "#btn-cerrar": False, "#btn-reabrir": False,
        "#aviso-cerrado": True}


# ================================== R18 ================================= #
def test_f046_r18_con_permiso_mes_abierto_cerrar_periodo():
    """«Reabrir» no lleva `oculto`, pero vive dentro del aviso, que sí: no
    se ve, como hoy."""
    assert _visibles(_cabecera("ABIERTO", True)) == {
        "#btn-cerrar": True, "#btn-reabrir": True, "#aviso-cerrado": False}


def test_f046_r18_con_permiso_mes_cerrado_reabrir():
    assert _visibles(_cabecera("CERRADO", True)) == {
        "#btn-cerrar": False, "#btn-reabrir": True, "#aviso-cerrado": True}


# ============================ R17: lo que trae la api ===================== #
#: Las funciones que `aplicarCuadrante` llama, como dobles.
DOBLES_APLICAR = r"""
var selector = { cache: new Map() };
var llamadas = [];
function reiniciarPropuestas() {}
function marcarPropuestas() {}
function construirCatalogoObras() {}
function renderCabecera() { llamadas.push(state.puedeCerrarPeriodo); }
function renderTabla() {}
"""


def _cuadrante(**extra) -> dict:
    """Un cuadrante como lo serializa `CuadranteOut` (todas las claves)."""
    datos = {"periodo": {"anio": 2026, "mes": 11, "estado": "ABIERTO"},
             "empresa": 1, "obras": [], "trabajadores": [],
             "resumen": {"total": 0, "ok": 0, "falta": 0, "exceso": 0,
                         "sin_carga": 0},
             "propuestas_en_curso": False, "puede_cerrar_periodo": False}
    datos.update(extra)
    return datos


@pytest.mark.parametrize(("datos", "puede"), [
    (_cuadrante(puede_cerrar_periodo=True), True),
    (_cuadrante(puede_cerrar_periodo=False), False),
    (_cuadrante(puede_cerrar_periodo=None), False),
    # api de antes de F-046 (despliegue a medias): sin la clave, sin botones.
    ({k: v for k, v in _cuadrante().items()
      if k != "puede_cerrar_periodo"}, False),
    # Solo `true` vale: nada que «parezca» verdadero.
    (_cuadrante(puede_cerrar_periodo="true"), False),
    (_cuadrante(puede_cerrar_periodo=1), False),
])
def test_f046_r17_aplicar_cuadrante_solo_true_da_permiso(datos, puede):
    """Y lo deja puesto ANTES de pintar la cabecera."""
    resultado = _node("\n".join([
        DOBLES_APLICAR, _funcion("aplicarCuadrante"),
        "var state = { puedeCerrarPeriodo: 'sin tocar' };",
        f"aplicarCuadrante({json.dumps(datos)});",
        ("process.stdout.write(JSON.stringify("
         "{ puede: state.puedeCerrarPeriodo, llamadas }));")]))
    assert resultado == {"puede": puede, "llamadas": [puede]}


def test_f046_r17_al_arrancar_sin_permiso():
    """`state.puedeCerrarPeriodo` nace en `false`: antes del primer
    cuadrante no se ofrece ningún botón."""
    m = re.search(r"^const state = \{(.*?)^\};", JS, re.DOTALL | re.MULTILINE)
    assert m, "no existe `const state` en app.js"
    assert re.search(r"^\s*puedeCerrarPeriodo: false,", m.group(1),
                     re.MULTILINE)


# ================================== R19 ================================= #
MENSAJE_403 = ("Cerrar y reabrir el periodo está reservado a los usuarios "
               "autorizados; «otra.cuenta@ejemplo» no lo está.")


@pytest.mark.parametrize("accion", ["cerrar", "reabrir"])
def test_f046_r19_el_403_sale_en_el_aviso_de_error_sin_recargar(accion):
    """Con el `api` real y un `fetch` que responde lo que manda la api
    (403, `{"error": ...}`): un toast de error con su mensaje y ningún
    `cargarPeriodo`."""
    resultado = _node("\n".join([
        _funcion("api"), _funcion("cambiarEstadoPeriodo"),
        "var state = { anio: 2026, mes: 11 };",
        "var avisos = [], recargas = [], pedidas = [];",
        "function conEmpresa(r) { return r; }",
        "function toast(m, error) { avisos.push([m, !!error]); }",
        "async function cargarPeriodo(a, m) { recargas.push([a, m]); }",
        "var fetch = async (url, op) => { pedidas.push([url, op.method]);",
        "  return { ok: false, status: 403, json: async () => (",
        f"    {{ error: {json.dumps(MENSAJE_403, ensure_ascii=False)} }}) }}; }};",
        f"cambiarEstadoPeriodo({json.dumps(accion)}).then(() =>",
        "  process.stdout.write(JSON.stringify({ avisos, recargas, pedidas })));"]))
    assert resultado == {
        "avisos": [[MENSAJE_403, True]], "recargas": [],
        "pedidas": [[f"/api/v1/periodos/2026/11/{accion}", "POST"]]}


def test_f046_r19_app_js_no_guarda_ninguna_lista_de_usuarios():
    """El front no decide: ni la variable, ni cuentas, ni otra lectura del
    permiso que la de `aplicarCuadrante`."""
    assert "USUARIOS_CIERRE_PERIODO" not in JS
    assert not re.search(r"[\w.-]+@[\w-]+\.[\w.]+", JS)
    assert JS.count("puede_cerrar_periodo") == 1
    assert "datos.puede_cerrar_periodo === true" in _funcion(
        "aplicarCuadrante")


# ================================== R20 ================================= #
@pytest.mark.parametrize("periodo", ["ABIERTO", "CERRADO"])
def test_f046_r20_el_resto_de_la_cabecera_igual_con_y_sin_permiso(periodo):
    """Copiar mes, sincronizar, completar, el chip de estado y las fichas:
    la misma foto con y sin permiso; solo cambian los dos botones."""
    con = _cabecera(periodo, True)
    sin = _cabecera(periodo, False)
    for foto in (con, sin):
        foto.pop("#btn-cerrar", None)
        foto.pop("#btn-reabrir", None)
    assert con == sin
    abierto = periodo == "ABIERTO"
    for s in ("#btn-copiar-mes", "#btn-sync", "#btn-completar"):
        assert con[s]["disabled"] is (not abierto), s


def test_f046_r20_registrar_y_exportar_no_dependen_del_permiso():
    """`#btn-registro` y `#btn-export` no los toca la cabecera, y nada de
    `app.js` fuera de `renderCabecera` mira el permiso."""
    cabecera = _funcion("renderCabecera")
    assert "#btn-registro" not in cabecera and "#btn-export" not in cabecera
    usos = {n for n in re.findall(r"^(?:async )?function (\w+)\(", JS,
                                  re.MULTILINE)
            if "puedeCerrarPeriodo" in (_funcion(n) or "")}
    assert usos == {"renderCabecera", "aplicarCuadrante"}
