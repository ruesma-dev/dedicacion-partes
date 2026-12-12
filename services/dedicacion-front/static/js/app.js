// static/js/app.js
// Dedicación por obra · Ruesma — interfaz de captura rápida.
// Tabla estándar Ruesma (como el front de partes): cabecera burdeos con
// orden por click, fila de filtros por columna, y columnas que se pueden
// mover (arrastrar cabecera) y redimensionar (arrastrar su borde), con
// persistencia en localStorage.

"use strict";

const MESES = [
  "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
  "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
];

// ------------------------------------------------------------ columnas
const COLUMNAS = {
  nombre: {
    titulo: "Trabajador",
    ancho: 280,
    ordenable: true,
    placeholder: "Filtrar trabajador…",
  },
  categoria: {
    titulo: "Categoría",
    ancho: 210,
    ordenable: true,
    placeholder: "Filtrar categoría…",
  },
  asignaciones: {
    titulo: "Asignaciones",
    ancho: 560,
    ordenable: false,
    placeholder: "Filtrar obra…",
  },
  // F-044 (R6): «Persona» en la fila de la línea y el tipo y código de
  // cada vinculado en su subfila.
  tipo: {
    titulo: "Tipo recurso",
    ancho: 170,
    ordenable: false,
    placeholder: "Filtrar tipo…",
  },
  // F-050 (R23): la partida de cada línea, a la derecha de su obra.
  partida: {
    titulo: "Partida",
    ancho: 320,
    ordenable: false,
    placeholder: "Filtrar partida…",
  },
  // F-069 (R13): el comentario del titular en la fila de la línea y el del
  // vinculado en su subfila. Lo pinta tal cual llega de la API.
  comentario: {
    titulo: "Comentario",
    ancho: 240,
    ordenable: false,
    placeholder: "Filtrar comentario…",
  },
  total: {
    titulo: "Total",
    ancho: 190,
    ordenable: true,
    num: true,
    placeholder: "ok / falta / sobra…",
  },
};
const ORDEN_COLUMNAS_DEFECTO = ["nombre", "categoria", "asignaciones", "tipo", "partida", "comentario", "total"];
// F-050 (R22): columnas con una celda por línea (subfila); las demás son
// del trabajador y ocupan todas sus subfilas (`rowSpan`). F-044 (R6): y por
// subfila de vinculado.
const COLUMNAS_POR_LINEA = ["asignaciones", "tipo", "partida", "comentario"];
const CLAVE_TABLA = "dedicacion:tabla:v1";
// F-050 (M2, punto 1): hasta dónde encoge cada columna para que la tabla
// quepa en la ventana (Total no encoge: su contenido no se parte). Por debajo
// de esto, scroll horizontal. Las preferencias del usuario no se tocan.
const MINIMO_COLUMNA = { nombre: 160, categoria: 100, asignaciones: 150, tipo: 110, partida: 150, comentario: 120, total: 190 };

const state = {
  anio: 0,
  mes: 0,
  periodoEstado: "ABIERTO",
  trabajadores: [],
  obras: [],
  catalogoObras: [],
  resumen: null,
  filtroTexto: "",
  filtroEstado: null,          // OK | FALTA | EXCESO | SIN_CARGA | null
  // F-063: el tipo de incidencia de la ficha activa, {codigo, letra, nombre}
  // (la letra y el nombre pintan su ficha aunque el mes se quede sin él), o null.
  filtroIncidencia: null,
  filtrosCol: {},              // clave de columna -> texto
  soloPendientes: false,
  orden: { campo: "pendientes", dir: 1 },
  columnas: ORDEN_COLUMNAS_DEFECTO.slice(),
  anchos: {},
  // F-067: la casilla «Recursos vinculados»: con `false`, el cuadrante no
  // pinta las subfilas de vinculado ni los filtros de columna las miran. Solo
  // pantalla (el modal de registro las enseña siempre). Se guarda con las
  // preferencias de la tabla.
  verVinculados: true,
  seleccionIde: null,          // cursor: la fila de las teclas (↑ ↓ Enter R F7 F8)
  // Selección múltiple (F-029): `ide` marcados con Ctrl/Shift+clic,
  // independiente de los filtros. Solo la escriben `marcarSeleccion` y
  // `fijarSeleccion`.
  seleccion: new Set(),
  ancla: null,                 // fila desde la que Shift+clic hace el rango
  editandoIde: null,
  // Bloque bajo el ratón (T15e): su trabajador y sus `<tr>` sombreadas.
  ratonIde: null,
  resaltadas: [],
  edicion: [],
  // F-030: las incidencias del editor, aparte de `edicion` (así ni
  // `totalEdicion` ni `restanteSin` las ven: no cuentan en el 100 %, R22).
  incidenciasEdicion: [],
  // F-030 (R15): lo último guardado de cada lista, en JSON (cargarEdicion).
  lineasGuardadas: "[]",
  incidenciasGuardadas: "[]",
  // F-030 (R6): el catálogo del desplegable, `GET /incidencias`, una vez.
  tiposIncidencia: [],
  timerGuardado: null,
  guardadoPendiente: false,
  empresa: null,               // empresa elegida en el selector (F-024)
  empresas: [],                // [{empresa, nombre, de_baja}] que sirve la API
  // F-055 (R30, R36): la API calcula propuestas de partida del mes en
  // segundo plano. Este `bool` solo gobierna la consulta de 5 s; qué línea
  // dice «buscando partida…» lo marca la API en cada una (F-057).
  propuestasEnCurso: false,
  // F-046 (R17): si la api deja a este usuario cerrar y reabrir el periodo
  // (lo dice cada cuadrante, F-046 R16). Sin cuadrante, no.
  puedeCerrarPeriodo: false,
};

// F-055 (R36): la consulta de `GET …/propuestas` mientras hay propuestas en
// curso: UN solo temporizador vivo; `generacion` cambia con cada cuadrante
// (mes, empresa o recarga) y deja sin efecto la consulta que ya iba.
const INTERVALO_PROPUESTAS = 5000;
const propuestas = { timer: null, generacion: 0 };

// Selector de partida (F-050): respuestas de `GET …/partidas` por trabajador,
// obra y modo (se vacía al cargar el cuadrante y su clave tras cada PUT),
// cómo cerrar el panel abierto y su clave (cargando o ya lleno).
const selector = { cache: new Map(), cerrar: null, abierto: null };

// ---------------------------------------------------------------- utilidades
const $ = (sel) => document.querySelector(sel);

function normalizar(texto) {
  return (texto || "")
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "");
}

// Etiqueta de una obra tal como la pinta la app: «Postv-» delante si es de
// postventa; el código, tal cual, en otro caso (F-041, R1).
function etiquetaObra(cod, esPostventa) {
  return (esPostventa ? "Postv-" : "") + cod;
}

// Texto visible: etiqueta y descripción, lo que enseñan el chip, su `title` y
// el autocompletado. De aquí salen todos los casados de obra (F-041, R2).
function textoObra(cod, descripcion, esPostventa) {
  return etiquetaObra(cod, esPostventa) + " " + (descripcion || "");
}

// ¿La línea del cuadrante casa con el filtro? `q` llega ya normalizado
// (F-041, R4). F-021 la reutilizará para saber qué chip casa.
function lineaCasa(l, q) {
  return normalizar(textoObra(l.cod, l.descripcion, l.es_postventa)).includes(q);
}

// Texto de una partida elegida (F-050, R24): «código · descripción», o
// «partida N» si no trae ninguno de los dos; sin elegida, vacío. `p` lleva
// `partida_ide`, `partida_cod` y `partida_res` (una línea del cuadrante).
function textoPartida(p) {
  if (!p || p.partida_ide == null) return "";
  return [p.partida_cod, p.partida_res].filter(Boolean).join(" · ") ||
    `partida ${p.partida_ide}`;
}

// Partidas del catálogo que casan con el texto (TODAS sus palabras, en
// código y descripción, sin mayúsculas ni tildes) y con el mayor del botón
// (`null` = Todas). El mayor lo manda el transfer; aquí no se clasifica nada.
function filtrarPartidas(partidas, texto, mayor) {
  const palabras = normalizar(texto).split(/\s+/).filter(Boolean);
  return (partidas || []).filter((p) => {
    if (mayor && p.mayor !== mayor) return false;
    const pajar = normalizar(`${p.cod || ""} ${p.res || ""}`);
    return palabras.every((w) => pajar.includes(w));
  });
}

// Lista del selector: las filtradas, en el orden de la API, con la
// propuesta PRIMERA si pasa los filtros y sin repetirla (R26).
// `resp` = {partidas, propuesta}.
function listaSelector(resp, texto, mayor) {
  const lista = filtrarPartidas(resp.partidas, texto, mayor);
  const prop = resp.propuesta;
  const primera = prop ? lista.find((p) => p.ide === prop.paride) : undefined;
  return (primera ? [primera] : [])
    .concat(lista.filter((p) => p !== primera))
    .map((p) => ({ ...p, propuesta: p === primera }));
}

// Celda Partida de una línea o subfila que no es fija (F-050 R24, F-055
// R27, F-057; F-074 R17-R19), lo primero que aplique: la elegida; la
// propuesta (la guardada o, en postventa, la de su obra) en cursiva con su
// método; «buscando partida…» (en la cola); «no encuentra partida» como
// aviso, sin cursiva y con el motivo del transfer en el título (D1); «sin
// calcular» (periodo ABIERTO); «—». Nunca «automática». Pinta lo que manda
// la API: solo mira `periodoEstado` para separar «sin calcular» de «—».
// El filtro «Partida» y el buscador libre casan con su texto visible
// (`textoCeldaPartida` de `trabajadoresVisibles`, en el mismo orden).
function htmlPartida(l) {
  if (l.partida_ide != null) {
    return `<span class="partida-elegida">${escapeHtml(textoPartida(l))}</span>`;
  }
  if (l.propuesta_cod) {
    const metodo = rotuloOrigen(l.propuesta_metodo);
    const texto = [l.propuesta_cod, l.propuesta_res].filter(Boolean).join(" · ");
    return `<em class="partida-propuesta" title="Propuesta: ${escapeHtml(metodo)}">` +
      `${escapeHtml(texto)}<span class="partida-metodo"> · ${escapeHtml(metodo)}` +
      "</span></em>";
  }
  if (l.propuesta_pendiente) {
    return '<span class="partida-auto buscando">buscando partida…</span>';
  }
  if (l.propuesta_no_encontrada) {
    const motivo = l.propuesta_motivo || "La regla no encuentra partida";
    return `<span class="partida-sin" title="${escapeHtml(motivo)}">` +
      "no encuentra partida</span>";
  }
  return state.periodoEstado === "ABIERTO"
    ? '<span class="partida-auto">sin calcular</span>'
    : '<span class="partida-auto">—</span>';
}

// De dónde sale una partida (`partida_metodo` y `partida_origen` del
// transfer, R6): solo lo rotula.
function rotuloOrigen(metodo, origen) {
  const textos = {
    parte_anterior: "parte anterior",
    ultimo_parte: "último parte",
    auto_nombre: "casada por nombre",
    auto_categoria: "casada por categoría",
    postventa: "obra de postventa",
    var: "partida fija",
    manual: "elegida",
    // F-044 (R9): las de una subfila de vinculado.
    ci_tipo: "CI del tipo",
    titular: "la del trabajador",
    // F-068 (R20): la del capítulo CI.4 cuando el nombre empata.
    capitulo_ci4: "capítulo CI.4 en empate",
    // F-053 (R14): la de delegación de la obra, para un delegado.
    delegacion: "partida de delegación",
    // F-084 (R18): la de un viaje vinculado.
    viaje: "regla de viajes",
  };
  if (!metodo) return "";
  const texto = textos[metodo] || metodo;
  return origen ? `${texto}: ${origen}` : texto;
}

function fmtPct(valor) {
  const n = Math.round(valor * 100) / 100;
  const texto = Number.isInteger(n) ? String(n) : n.toFixed(2).replace(/0+$/, "");
  return texto.replace(".", ",") + "%";
}

function escapeHtml(texto) {
  const div = document.createElement("div");
  div.textContent = texto == null ? "" : String(texto);
  return div.innerHTML;
}

// `fijo` (hotfix 2026-11-11): el aviso no se va solo; quien lo pide lo
// quita con el `remove()` de la caja que se devuelve.
function toast(mensaje, esError = false, fijo = false) {
  const caja = document.createElement("div");
  caja.className = "toast" + (esError ? " error" : "");
  caja.textContent = mensaje;
  $("#toasts").appendChild(caja);
  if (!fijo) setTimeout(() => caja.remove(), esError ? 6000 : 3500);
  return caja;
}

// Añade la empresa elegida a una ruta de la API (F-024, R5). El front no
// decide nada con ella: solo la pasa; filtrar es cosa de la API.
function conEmpresa(ruta) {
  if (state.empresa === null) return ruta;
  const sep = ruta.includes("?") ? "&" : "?";
  return `${ruta}${sep}empresa=${encodeURIComponent(state.empresa)}`;
}

// El `Error` que lanza lleva `status`: el código HTTP, o 0 si el `fetch`
// rechaza (fallo de red: la respuesta no llegó). Hotfix 2026-11-11: es lo
// que deja a `registroEjecutar` distinguir un corte del proxy de un error.
async function api(ruta, opciones = {}) {
  const destino = ruta.startsWith("/periodos/") ? conEmpresa(ruta) : ruta;
  let respuesta;
  try {
    respuesta = await fetch("/api/v1" + destino, {
      headers: { "Content-Type": "application/json" },
      ...opciones,
    });
  } catch (e) {
    const error = new Error(e.message);
    error.status = 0;
    throw error;
  }
  let cuerpo = null;
  try { cuerpo = await respuesta.json(); } catch (e) { cuerpo = null; }
  if (!respuesta.ok) {
    const mensaje = (cuerpo && cuerpo.error) || `Error HTTP ${respuesta.status}`;
    // F-054: el código, para quien distinga el motivo (`traerDeSigrid`).
    const error = new Error(mensaje);
    error.status = respuesta.status;
    throw error;
  }
  return cuerpo;
}

function cargarPrefsTabla() {
  try {
    const datos = JSON.parse(localStorage.getItem(CLAVE_TABLA) || "{}");
    if (Array.isArray(datos.orden)) {
      const validas = datos.orden.filter((c) => COLUMNAS[c]);
      ORDEN_COLUMNAS_DEFECTO.forEach((c) => {
        if (validas.includes(c)) return;
        // F-050 (R23): la columna Partida entra justo a la derecha de la de
        // obras en unas preferencias guardadas sin ella. F-044 (R6): Tipo
        // recurso, también a la derecha de la de obras, y Partida tras ella.
        // F-069 (R13): Comentario, a la derecha de Partida.
        const tras = c === "tipo" ? validas.indexOf("asignaciones")
          : c === "partida"
            ? (validas.includes("tipo") ? validas.indexOf("tipo")
              : validas.indexOf("asignaciones"))
            : c === "comentario" ? validas.indexOf("partida")
              : -1;
        if (tras >= 0) validas.splice(tras + 1, 0, c);
        else validas.push(c);
      });
      state.columnas = validas;
    }
    if (datos.anchos && typeof datos.anchos === "object") {
      state.anchos = datos.anchos;
    }
    // F-067: solo `false` la desmarca; unas preferencias guardadas antes de
    // la casilla (sin la clave) la dejan marcada.
    state.verVinculados = datos.verVinculados !== false;
  } catch (e) { /* sin persistencia */ }
}

function guardarPrefsTabla() {
  try {
    localStorage.setItem(
      CLAVE_TABLA,
      JSON.stringify({ orden: state.columnas, anchos: state.anchos,
        verVinculados: state.verVinculados })
    );
  } catch (e) { /* sin persistencia */ }
}

// ---------------------------------------------------------------- arranque
async function init() {
  const hoy = new Date();
  state.anio = hoy.getFullYear();
  state.mes = hoy.getMonth() + 1;
  cargarPrefsTabla();
  renderCabeceraTabla();
  enlazarEventos();
  await cargarEmpresas();
  await cargarTiposIncidencia();
  await cargarPeriodo(state.anio, state.mes);
}

// Catálogo de incidencias del desplegable de la celda del % (F-030, R6): lo
// sirve la API, sincronizado de Sigrid. Si falla, se avisa y se queda el que
// hubiera: la celda sigue valiendo para el % (R1).
async function cargarTiposIncidencia() {
  try {
    const datos = await api("/incidencias");
    state.tiposIncidencia = datos.incidencias;
  } catch (err) {
    toast("No se pudo cargar el catálogo de incidencias: " + err.message, true);
  }
}

// Lista de empresas del selector (F-024, R3 y R4). La de la URL si la API
// la ofrece; si no, la por defecto que dice la API.
async function cargarEmpresas() {
  try {
    const datos = await api("/empresas");
    state.empresas = datos.empresas;
    const pedida = parseInt(
      new URLSearchParams(window.location.search).get("empresa"), 10);
    const ofrecida = state.empresas.some((e) => e.empresa === pedida);
    state.empresa = ofrecida ? pedida : datos.por_defecto;
    pintarSelectorEmpresa();
  } catch (err) {
    toast(err.message, true);
  }
}

function pintarSelectorEmpresa() {
  const sel = $("#selector-empresa");
  sel.innerHTML = "";
  state.empresas.forEach((e) => {
    const opcion = document.createElement("option");
    opcion.value = String(e.empresa);
    // «de baja» lo decide la API (F-032): aquí solo se marca, nunca se oculta.
    opcion.textContent = e.de_baja ? `${e.nombre} (de baja)` : e.nombre;
    sel.appendChild(opcion);
  });
  sel.value = String(state.empresa);
}

// Cambio de empresa: queda en la URL (D2) y se recarga el periodo en curso.
async function cambiarEmpresa(valor) {
  state.empresa = parseInt(valor, 10);
  const url = new URL(window.location.href);
  url.searchParams.set("empresa", String(state.empresa));
  history.replaceState(null, "", url);
  state.seleccionIde = null;
  fijarSeleccion([]);
  await cargarPeriodo(state.anio, state.mes);
}

async function cargarPeriodo(anio, mes) {
  try {
    await api("/periodos", {
      method: "POST",
      body: JSON.stringify({ anio, mes }),
    });
    const datos = await api(`/periodos/${anio}/${mes}/cuadrante`);
    state.anio = anio;
    state.mes = mes;
    aplicarCuadrante(datos);
  } catch (err) {
    toast(err.message, true);
  }
}

function aplicarCuadrante(datos) {
  selector.cache.clear();          // F-050: otro mes, empresa o recarga
  state.periodoEstado = datos.periodo.estado;
  // F-046 (R17): solo un `true` de la api da permiso; `false`, `null` o la
  // clave ausente (una api de antes) dejan los dos botones ocultos.
  state.puedeCerrarPeriodo = datos.puede_cerrar_periodo === true;
  state.trabajadores = datos.trabajadores;
  state.obras = datos.obras;
  state.resumen = datos.resumen;
  state.editandoIde = null;
  state.edicion = [];
  // F-055 (R36): otro mes, empresa o recarga: la consulta de antes se corta
  // y empieza otra si este cuadrante trae propuestas en curso.
  reiniciarPropuestas();
  marcarPropuestas(datos.propuestas_en_curso);
  construirCatalogoObras();
  renderCabecera();
  renderTabla();
}

// ---------------------------------------------------------------- propuestas
// F-055 (R36): copia las propuestas guardadas de `GET …/propuestas` a las
// líneas que siguen sin elegida. Solo datos: el repintado va aparte.
// F-044 (R9): y las de las subfilas de vinculado (`subfilas`), igual.
function aplicarPropuestas(lineas, subfilas = []) {
  lineas.forEach((p) => {
    const t = state.trabajadores.find((x) => x.ide === p.trabajador_ide);
    const l = t && t.lineas.find((x) => x.obra_ide === p.obra_ide &&
      x.es_postventa === p.es_postventa && x.partida_ide == null);
    if (!l) return;
    l.propuesta_cod = p.propuesta_cod;
    l.propuesta_res = p.propuesta_res;
    l.propuesta_metodo = p.propuesta_metodo;
  });
  subfilas.forEach((p) => {
    const t = state.trabajadores.find((x) => x.ide === p.trabajador_ide);
    const l = t && t.lineas.find((x) => x.obra_ide === p.obra_ide &&
      x.es_postventa === p.es_postventa);
    const v = l && (l.vinculados || []).find((x) =>
      x.vinculado_ide === p.vinculado_ide && x.partida_ide == null);
    if (!v) return;
    v.propuesta_cod = p.propuesta_cod;
    v.propuesta_res = p.propuesta_res;
    v.propuesta_metodo = p.propuesta_metodo;
  });
}

// F-057: copia la lista `pendientes` de `GET …/propuestas` (las líneas que
// la API tiene en su cola) a la marca `propuesta_pendiente` de cada línea,
// casándolas por trabajador, obra y modo. Solo datos: no decide qué está
// pendiente, y lo que no viene en la lista deja de estarlo.
function aplicarPendientes(pendientes) {
  state.trabajadores.forEach((t) => {
    t.lineas.forEach((l) => {
      l.propuesta_pendiente = pendientes.some((p) =>
        p.trabajador_ide === t.ide && p.obra_ide === l.obra_ide &&
        p.es_postventa === l.es_postventa);
    });
  });
}

// F-074 (R13): copia la lista `no_encontradas` de `GET …/propuestas` (las
// líneas en la memoria de «sin propuesta» de la API, con su motivo) a
// `propuesta_no_encontrada` y `propuesta_motivo` de cada línea de obra
// normal, como `aplicarPendientes`. La de postventa no se toca: su marca
// viene del cuadrante (su obra no casa).
function aplicarNoEncontradas(noEncontradas) {
  state.trabajadores.forEach((t) => {
    t.lineas.forEach((l) => {
      if (l.es_postventa) return;
      const p = noEncontradas.find((x) => x.trabajador_ide === t.ide &&
        x.obra_ide === l.obra_ide && x.es_postventa === l.es_postventa);
      if (p) {
        l.propuesta_no_encontrada = true;
        l.propuesta_motivo = p.motivo || undefined;
      } else {
        delete l.propuesta_no_encontrada;
        delete l.propuesta_motivo;
      }
    });
  });
}

// F-074 (R14): lo mismo en las subfilas de vinculado: `subfilas_pendientes`
// marca «buscando partida…» y `subfilas_no_encontradas`, «no encuentra
// partida» con su motivo. Lo que no viene deja de estarlo.
function aplicarMarcasSubfilas(pendientes, noEncontradas) {
  const de = (lista, t, l, v) => lista.find((x) => x.trabajador_ide === t.ide &&
    x.obra_ide === l.obra_ide && x.es_postventa === l.es_postventa &&
    x.vinculado_ide === v.vinculado_ide);
  state.trabajadores.forEach((t) => {
    t.lineas.forEach((l) => {
      (l.vinculados || []).forEach((v) => {
        if (de(pendientes, t, l, v)) v.propuesta_pendiente = true;
        else delete v.propuesta_pendiente;
        const n = de(noEncontradas, t, l, v);
        if (n) {
          v.propuesta_no_encontrada = true;
          v.propuesta_motivo = n.motivo || undefined;
        } else {
          delete v.propuesta_no_encontrada;
          delete v.propuesta_motivo;
        }
      });
    });
  });
}

// Marca si hay propuestas en curso (lo dice la API en el cuadrante y en cada
// escritura) y, si las hay, arranca la consulta (D9: también tras escribir).
function marcarPropuestas(enCurso) {
  state.propuestasEnCurso = !!enCurso;
  if (state.propuestasEnCurso) seguirPropuestas();
}

// Corta la consulta en marcha (otro mes, empresa o recarga).
function reiniciarPropuestas() {
  propuestas.generacion += 1;
  if (propuestas.timer !== null) clearTimeout(propuestas.timer);
  propuestas.timer = null;
}

// Programa la siguiente consulta, salvo que ya haya un temporizador vivo.
function seguirPropuestas() {
  if (propuestas.timer !== null) return;
  const generacion = propuestas.generacion;
  const ruta = `/periodos/${state.anio}/${state.mes}/propuestas`;
  propuestas.timer = setTimeout(() => {
    propuestas.timer = null;
    consultarPropuestas(generacion, ruta);
  }, INTERVALO_PROPUESTAS);
}

// Una consulta: copia lo nuevo y las marcas de pendiente (F-057), repinta
// las celdas Partida y sigue mientras la API diga `en_curso`. Si la API
// falla, para y nada queda «buscando partida…» (el próximo cuadrante o
// escritura la vuelve a arrancar).
async function consultarPropuestas(generacion, ruta) {
  let datos = null;
  try {
    datos = await api(ruta);
  } catch (err) {
    datos = null;
  }
  if (generacion !== propuestas.generacion) return;
  if (datos) aplicarPropuestas(datos.lineas || [], datos.subfilas || []);
  aplicarPendientes((datos && datos.pendientes) || []);
  // F-074 (R13, R14): las no encontradas y las marcas de las subfilas. Si la
  // API falla, se quedan como estaban (no se inventa «sin calcular»).
  if (datos) {
    aplicarNoEncontradas(datos.no_encontradas || []);
    aplicarMarcasSubfilas(datos.subfilas_pendientes || [],
      datos.subfilas_no_encontradas || []);
  }
  state.propuestasEnCurso = !!(datos && datos.en_curso);
  repintarCeldasPartida();
  if (state.propuestasEnCurso) seguirPropuestas();
}

// Repinta SOLO las celdas Partida de la tabla (no la fila en edición ni las
// partidas fijas): lo que cambia al llegar propuestas o al acabar la cola.
function repintarCeldasPartida() {
  document.querySelectorAll("#cuerpo td.celda-partida").forEach((td) => {
    const ide = Number(td.dataset.ide);
    if (ide === state.editandoIde) return;
    const t = state.trabajadores.find((x) => x.ide === ide);
    const l = t && t.lineas[Number(td.dataset.linea)];
    if (!l || l.partida_fija) return;
    // F-044 (R9): la celda de una subfila, con lo de su vinculado.
    if (td.dataset.vinculado) {
      const v = (l.vinculados || []).find(
        (x) => String(x.vinculado_ide) === String(td.dataset.vinculado));
      if (v) td.innerHTML = htmlPartida(v);
      return;
    }
    td.innerHTML = htmlPartida(l);
  });
}

function construirCatalogoObras() {
  // F-025: la API decide qué se ofrece. La entrada normal, si la obra está
  // `activa`; la `Postv-`, si `admite_postventa` (una obra cerrada puede
  // ofrecerse solo como `Postv-`). F-041: la clave es el texto visible de la
  // entrada, sin alias (D1): casa lo mismo que su chip en la columna (R11).
  state.catalogoObras = [];
  state.obras.forEach((o) => {
    if (o.activa) {
      state.catalogoObras.push({
        obra: o, pv: false, cod: etiquetaObra(o.cod, false),
        clave: normalizar(textoObra(o.cod, o.descripcion, false)),
      });
    }
    if (o.admite_postventa) {
      state.catalogoObras.push({
        obra: o, pv: true, cod: etiquetaObra(o.cod, true),
        clave: normalizar(textoObra(o.cod, o.descripcion, true)),
      });
    }
  });
}

// ---------------------------------------------------------------- cabecera
function renderCabecera() {
  $("#periodo-etiqueta").textContent = `${MESES[state.mes - 1]} ${state.anio}`;
  const abierto = state.periodoEstado === "ABIERTO";
  const chipEstado = $("#periodo-estado");
  chipEstado.textContent = abierto ? "ABIERTO" : "CERRADO";
  chipEstado.className = "badge " + (abierto ? "ok" : "danger");
  $("#aviso-cerrado").classList.toggle("oculto", abierto);
  // F-046 (R17, R18): «Cerrar periodo» y «Reabrir», solo si la api lo dice.
  const puede = state.puedeCerrarPeriodo;
  $("#btn-cerrar").classList.toggle("oculto", !abierto || !puede);
  $("#btn-reabrir").classList.toggle("oculto", !puede);
  ["#btn-copiar-mes", "#btn-sync"].forEach((s) => { $(s).disabled = !abierto; });
  $("#btn-completar").disabled = !abierto;

  const r = state.resumen || { total: 0, ok: 0, falta: 0, exceso: 0, sin_carga: 0 };
  const chips = [
    { clave: null, clase: "normal", texto: `${r.total} trabajadores` },
    { clave: "OK", clase: "ok", texto: `${r.ok} OK` },
    { clave: "SIN_CARGA", clase: "info", texto: `${r.sin_carga} sin carga` },
    { clave: "FALTA", clase: "warn", texto: `${r.falta} falta` },
    { clave: "EXCESO", clase: "danger", texto: `${r.exceso} exceso` },
  ];
  const cont = $("#resumen");
  cont.innerHTML = "";
  chips.forEach((c) => {
    const el = document.createElement("span");
    el.className = `badge ${c.clase}` +
      (state.filtroEstado === c.clave && c.clave ? " filtro-activo" : "");
    el.textContent = c.texto;
    el.title = c.clave ? "Filtrar por estado" : "Quitar filtro";
    el.addEventListener("click", () => {
      state.filtroEstado = state.filtroEstado === c.clave ? null : c.clave;
      // F-063: «N trabajadores» quita también el filtro de incidencia.
      if (!c.clave) state.filtroIncidencia = null;
      renderCabecera();
      renderTabla();
    });
    cont.appendChild(el);
  });

  // F-063: una ficha por tipo de incidencia del mes («V Vacaciones 3»); una
  // sola activa, y se combina con la de estado. La activa sigue aunque el mes
  // se quede sin ese tipo (con 0), para poder quitarla, y en su sitio (F-065).
  const activa = state.filtroIncidencia;
  tiposIncidenciaDelMes(state.trabajadores, activa).forEach((x) => {
    const el = document.createElement("span");
    el.className = "badge chip-inc" +
      (activa && activa.codigo === x.codigo ? " filtro-activo" : "");
    el.textContent = `${x.letra} ${x.nombre} ${x.n}`;
    el.title = "Filtrar por incidencia";
    el.addEventListener("click", () => {
      state.filtroIncidencia = activa && activa.codigo === x.codigo ? null
        : { codigo: x.codigo, letra: x.letra, nombre: x.nombre };
      renderCabecera();
      renderTabla();
    });
    cont.appendChild(el);
  });

  // F-067: la casilla «Recursos vinculados», detrás de las fichas y solo si
  // el mes tiene alguno (la api solo manda la clave `vinculados` si hay
  // alguno, F-044 R6). Enseña u oculta sus subfilas en el cuadrante. En
  // línea, no en una función aparte: el arnés node de F-063 carga
  // `renderCabecera` con una lista cerrada de funciones.
  const hayVinculados = state.trabajadores.some((t) =>
    t.lineas.some((l) => (l.vinculados || []).length > 0));
  if (hayVinculados) {
    const casilla = document.createElement("label");
    casilla.className = "check chk-vinculados";
    casilla.title = "Ver u ocultar en el cuadrante las subfilas de los " +
      "recursos vinculados (teléfono, caja de obra, gasoil, vehículo…). " +
      "El registro en Sigrid no cambia.";
    const input = document.createElement("input");
    input.type = "checkbox";
    input.checked = state.verVinculados;
    input.addEventListener("change", () => {
      state.verVinculados = input.checked;
      guardarPrefsTabla();
      renderTabla();
    });
    const texto = document.createElement("span");
    texto.textContent = "Recursos vinculados";
    casilla.appendChild(input);
    casilla.appendChild(texto);
    cont.appendChild(casilla);
  }
}

// F-063: los tipos de incidencia del cuadrante del mes, para sus fichas: uno
// por `codigo`, ordenados por letra, con cuántos trabajadores (no cuántas
// incidencias) tienen alguna no quitada. Las bajas sin carga no cuentan: la
// tabla no las enseña (`trabajadoresVisibles`). F-065: el tipo `activo` (el de
// la ficha activa, opcional) entra con 0 si el mes ya no lo tiene, ANTES de
// ordenar, para que salga en su sitio y no al final.
function tiposIncidenciaDelMes(trabajadores, activo) {
  const tipos = new Map();
  trabajadores.forEach((t) => {
    if (!t.activo && !t.lineas.length) return;
    const contados = new Set();
    (t.incidencias || []).forEach((i) => {
      if (contados.has(i.codigo) || !tieneIncidencia(t, i.codigo)) return;
      contados.add(i.codigo);
      const tipo = tipos.get(i.codigo) ||
        { codigo: i.codigo, letra: i.letra, nombre: i.nombre, n: 0 };
      tipo.n += 1;
      tipos.set(i.codigo, tipo);
    });
  });
  if (activo && !tipos.has(activo.codigo)) {
    tipos.set(activo.codigo, { ...activo, n: 0 });
  }
  return [...tipos.values()].sort((a, b) =>
    a.letra.localeCompare(b.letra, "es") || a.nombre.localeCompare(b.nombre, "es"));
}

// F-063: ¿el trabajador tiene en el mes alguna incidencia de ese tipo? Las
// quitadas («quitada · sigue en Sigrid») no cuentan.
function tieneIncidencia(t, codigo) {
  return (t.incidencias || []).some((i) => !i.quitada && i.codigo === codigo);
}

// ------------------------------------------------- cabecera de la tabla
function renderCabeceraTabla() {
  const thead = $("#cabecera-tabla");
  thead.innerHTML = "";

  // Fila 1: títulos (burdeos) con orden por click, drag para mover y
  // manija de redimensionado en el borde derecho.
  const filaTitulos = document.createElement("tr");
  state.columnas.forEach((clave) => {
    const col = COLUMNAS[clave];
    const th = document.createElement("th");
    th.dataset.colKey = clave;
    th.className = "ct-th" + (col.num ? " num" : "");
    if (col.ordenable) th.classList.add("th-sort");
    th.appendChild(document.createTextNode(col.titulo));
    const flecha = document.createElement("span");
    flecha.className = "sort-arrow";
    th.appendChild(flecha);
    th.style.width = (state.anchos[clave] || col.ancho) + "px";

    if (col.ordenable) {
      th.addEventListener("click", () => {
        if (state.orden.campo === clave) {
          state.orden.dir = -state.orden.dir;
        } else {
          state.orden = { campo: clave, dir: 1 };
        }
        pintarIndicadoresOrden();
        renderTabla();
      });
    }
    montarManijaAncho(th, clave);
    montarArrastreColumna(th, clave);
    filaTitulos.appendChild(th);
  });
  thead.appendChild(filaTitulos);

  // Fila 2: filtros por columna + Limpiar (estándar Ruesma).
  const filaFiltros = document.createElement("tr");
  filaFiltros.className = "filter-row";
  state.columnas.forEach((clave, idx) => {
    const th = document.createElement("th");
    th.dataset.colKey = clave;
    const caja = document.createElement("div");
    caja.className = "filtro-celda";
    const input = document.createElement("input");
    input.className = "col-filter";
    input.type = "text";
    input.placeholder = COLUMNAS[clave].placeholder || "…";
    input.value = state.filtrosCol[clave] || "";
    input.addEventListener("input", () => {
      state.filtrosCol[clave] = input.value;
      renderTabla();
    });
    input.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape") { input.value = ""; input.dispatchEvent(new Event("input")); }
    });
    caja.appendChild(input);
    if (idx === state.columnas.length - 1) {
      const limpiar = document.createElement("button");
      limpiar.type = "button";
      limpiar.className = "filter-clear";
      limpiar.textContent = "Limpiar";
      limpiar.addEventListener("click", () => {
        state.filtrosCol = {};
        state.filtroTexto = "";
        $("#buscador").value = "";
        renderCabeceraTabla();
        renderTabla();
      });
      caja.appendChild(limpiar);
    }
    th.appendChild(caja);
    filaFiltros.appendChild(th);
  });
  thead.appendChild(filaFiltros);

  sincronizarAnchoTabla();
  pintarIndicadoresOrden();
}

function pintarIndicadoresOrden() {
  document.querySelectorAll("#cabecera-tabla tr:first-child th").forEach((th) => {
    const flecha = th.querySelector(".sort-arrow");
    if (!flecha) return;
    if (th.dataset.colKey === state.orden.campo) {
      flecha.textContent = state.orden.dir === 1 ? " ▲" : " ▼";
    } else {
      flecha.textContent = "";
    }
  });
}

// F-050 (M2, punto 1): los anchos que caben en `disponible`. Si los
// preferidos caben, ellos; si no, cada columna cede en proporción lo que
// tiene por encima de su mínimo (una preferencia más estrecha que el mínimo
// se queda como está). Si ni con los mínimos cabe, esos: scroll horizontal.
function anchosAjustados(preferidos, minimos, disponible) {
  const total = preferidos.reduce((s, w) => s + w, 0);
  if (total <= disponible) return preferidos;
  const suelos = preferidos.map((w, i) => Math.min(w, minimos[i]));
  const suelo = suelos.reduce((s, w) => s + w, 0);
  const f = Math.max(0, (disponible - suelo) / (total - suelo));
  return preferidos.map((w, i) => Math.floor(suelos[i] + (w - suelos[i]) * f));
}

// La tabla cabe en su panel (M2, punto 1): se pinta con los anchos
// ajustados; `state.anchos` (lo guardado) no cambia, así que con más sitio
// vuelven los del usuario.
// T15f, punto 2: Total nunca baja de lo que mide su contenido más ancho
// (badge, «falta/sobra X %», «⇪ Sigrid», «↩»; un `Range` mide el contenido,
// no la celda, y se le suma el relleno). Al estrechar encogen primero
// Asignaciones y Partida; Trabajador y Categoría, solo cuando ellas llegan a
// su mínimo. Si ni así cabe, scroll horizontal del panel.
function sincronizarAnchoTabla() {
  const tabla = $("#tabla");
  tabla.style.tableLayout = "fixed";
  const celdas = document.querySelectorAll("#cuerpo td.celda-total");
  let contenido = 0;
  if (celdas.length) {
    const estilo = getComputedStyle(celdas[0]);
    const rango = document.createRange();
    celdas.forEach((td) => {
      rango.selectNodeContents(td);
      contenido = Math.max(contenido, rango.getBoundingClientRect().width);
    });
    // +2: los bordes de la celda y el redondeo de los píxeles.
    contenido = Math.ceil(contenido + parseFloat(estilo.paddingLeft) +
      parseFloat(estilo.paddingRight)) + 2;
  }
  const suelo = (c) => (c === "total" ? contenido : 0);
  const preferidos = state.columnas.map(
    (c) => Math.max(state.anchos[c] || COLUMNAS[c].ancho, suelo(c)));
  const minimos = state.columnas.map((c) => Math.max(MINIMO_COLUMNA[c], suelo(c)));
  const disponible = tabla.parentElement.clientWidth;
  const primero = state.columnas.map((c) => c === "asignaciones" || c === "partida");
  const fijas = preferidos.reduce((s, w, i) => s + (primero[i] ? 0 : w), 0);
  const encogidas = anchosAjustados(
    preferidos.filter((w, i) => primero[i]),
    minimos.filter((w, i) => primero[i]),
    disponible - fijas);
  const anchos = anchosAjustados(
    preferidos.map((w, i) => (primero[i] ? encogidas.shift() : w)),
    minimos, disponible);
  document
    .querySelectorAll("#cabecera-tabla tr:first-child th")
    .forEach((th, i) => { th.style.width = anchos[i] + "px"; });
  tabla.style.minWidth = "100%";
  tabla.style.width = anchos.reduce((s, w) => s + w, 0) + "px";
}

// F-070 (R7, R8): el alto de la cabecera de la tabla, en la variable
// `--alto-cabecera-tabla` (la usa el `scroll-padding-top` de la zona, para
// que la fila del cursor o del editor quede bajo la cabecera fija). Sin nodo,
// nada: la regla vale 0px.
function medirCabeceraTabla() {
  const cab = $("#cabecera-tabla");
  if (!cab) return;
  document.documentElement.style.setProperty(
    "--alto-cabecera-tabla", `${cab.offsetHeight}px`);
}

function montarManijaAncho(th, clave) {
  const manija = document.createElement("span");
  manija.className = "col-resize";
  manija.setAttribute("draggable", "false");
  th.appendChild(manija);
  manija.addEventListener("click", (ev) => ev.stopPropagation());
  manija.addEventListener("mousedown", (ev) => {
    ev.preventDefault();
    ev.stopPropagation();
    const inicioX = ev.pageX;
    const inicioW = th.offsetWidth;
    document.body.classList.add("col-resizing");
    const mover = (e) => {
      const w = Math.max(70, inicioW + (e.pageX - inicioX));
      th.style.width = w + "px";
      state.anchos[clave] = w;
      sincronizarAnchoTabla();
    };
    const soltar = () => {
      document.removeEventListener("mousemove", mover);
      document.removeEventListener("mouseup", soltar);
      document.body.classList.remove("col-resizing");
      guardarPrefsTabla();
    };
    document.addEventListener("mousemove", mover);
    document.addEventListener("mouseup", soltar);
  });
  manija.addEventListener("dblclick", (ev) => {
    ev.stopPropagation();
    delete state.anchos[clave];
    th.style.width = COLUMNAS[clave].ancho + "px";
    sincronizarAnchoTabla();
    guardarPrefsTabla();
  });
}

function montarArrastreColumna(th, clave) {
  th.setAttribute("draggable", "true");
  th.addEventListener("dragstart", (ev) => {
    th.classList.add("col-dragging");
    if (ev.dataTransfer) {
      ev.dataTransfer.effectAllowed = "move";
      try { ev.dataTransfer.setData("text/plain", clave); } catch (e) { /* IE */ }
    }
  });
  th.addEventListener("dragend", () => {
    th.classList.remove("col-dragging");
    document.querySelectorAll("#cabecera-tabla th").forEach((t) => {
      t.classList.remove("col-drop-target");
    });
  });
  th.addEventListener("dragover", (ev) => {
    ev.preventDefault();
    if (ev.dataTransfer) ev.dataTransfer.dropEffect = "move";
    th.classList.add("col-drop-target");
  });
  th.addEventListener("dragleave", () => th.classList.remove("col-drop-target"));
  th.addEventListener("drop", (ev) => {
    ev.preventDefault();
    th.classList.remove("col-drop-target");
    let origen = "";
    try { origen = ev.dataTransfer.getData("text/plain"); } catch (e) { /* IE */ }
    if (!origen || origen === clave) return;
    const desde = state.columnas.indexOf(origen);
    const hasta = state.columnas.indexOf(clave);
    if (desde < 0 || hasta < 0) return;
    state.columnas.splice(desde, 1);
    state.columnas.splice(hasta, 0, origen);
    guardarPrefsTabla();
    renderCabeceraTabla();
    renderTabla();
  });
}

// ---------------------------------------------------------------- filtrado
const ORDEN_ESTADO = { SIN_CARGA: 0, FALTA: 1, EXCESO: 2, OK: 3 };

function textoColumna(t, clave, conVinculados = true) {
  if (clave === "nombre") return t.nombre;
  if (clave === "categoria") return t.categoria || "";
  // La columna de obras no pasa por aquí: casa línea a línea (F-041, R4).
  // F-044 (R6): «Persona» y el tipo y código de cada vinculado; F-067: con
  // la casilla desmarcada, solo «Persona» (lo que se ve).
  if (clave === "tipo") {
    return ["Persona"].concat(conVinculados ? t.lineas.flatMap((l) =>
      (l.vinculados || []).map((v) =>
        `${v.tipo_res || v.tipo || ""} ${v.cod || ""}`)) : []).join(" ");
  }
  // F-069 (R13): los comentarios de sus líneas y de sus vinculados.
  if (clave === "comentario") {
    return t.lineas.map((l) => l.comentario || "").concat(conVinculados
      ? t.lineas.flatMap((l) => (l.vinculados || []).map((v) =>
        comentarioVinculado(t, v) || ""))
      : []).join(" ");
  }
  if (clave === "total") {
    const partes = [fmtPct(t.total), String(Math.round(t.total))];
    if (t.estado === "OK") partes.push("ok 100");
    if (t.estado === "FALTA") partes.push("falta x");
    if (t.estado === "EXCESO") partes.push("sobra exceso x");
    if (t.estado === "SIN_CARGA") partes.push("sin carga");
    return partes.join(" ");
  }
  return "";
}

function trabajadoresVisibles() {
  const q = normalizar(state.filtroTexto);
  // F-067: con la casilla desmarcada, «Tipo recurso» y «Partida» no miran
  // los vinculados (no sale un trabajador por algo que no se ve).
  const conVinculados = state.verVinculados !== false;
  // F-074 (R20): el texto visible de la celda Partida de `x` (una línea o
  // una subfila de la línea `l`): el de la fija o el de `htmlPartida`, en su
  // mismo orden. Va en línea, como el de F-050 R28, porque los arneses node
  // que cargan esta función (F-030, F-041, F-063) no cargan `htmlPartida`;
  // un test de F-074 compara los dos textos estado a estado.
  const textoCeldaPartida = (x, l) => {
    if (l.partida_fija) return l.descripcion || "";
    if (x.partida_ide != null) {
      return [x.partida_cod, x.partida_res].filter(Boolean).join(" · ") ||
        `partida ${x.partida_ide}`;
    }
    if (x.propuesta_cod) {
      const texto = [x.propuesta_cod, x.propuesta_res].filter(Boolean).join(" · ");
      return `${texto} · ${rotuloOrigen(x.propuesta_metodo)}`;
    }
    if (x.propuesta_pendiente) return "buscando partida…";
    if (x.propuesta_no_encontrada) return "no encuentra partida";
    return state.periodoEstado === "ABIERTO" ? "sin calcular" : "—";
  };
  // El «·» que separa código, descripción y método en la celda no cuenta,
  // ni en la celda ni en lo tecleado: «ci.1.9 admin» sigue casando con
  // «CI.1.9 · ADMINISTRATIVO» (F-050, R28).
  const sinPunto = (s) => normalizar(s).replace(/\s*·\s*/g, " ");
  let filas = state.trabajadores.filter((t) => {
    // Las bajas solo aparecen si tienen carga en el periodo.
    if (!t.activo && !t.lineas.length) return false;
    if (state.filtroEstado && t.estado !== state.filtroEstado) return false;
    // F-063: la ficha de incidencia, a la vez que todo lo demás.
    if (state.filtroIncidencia &&
        !tieneIncidencia(t, state.filtroIncidencia.codigo)) return false;
    if (state.soloPendientes && t.estado === "OK") return false;
    for (const clave of state.columnas) {
      const filtro = normalizar(state.filtrosCol[clave] || "");
      if (!filtro) continue;
      // Partida (F-050, R28; F-074, R20): alguna línea, o alguna de sus
      // subfilas (F-044 R6; F-067: si se ven), cuyo texto de celda case.
      if (clave === "partida") {
        const f = sinPunto(filtro);
        const casaPartida = t.lineas.some((l) =>
          sinPunto(textoCeldaPartida(l, l)).includes(f) ||
          (conVinculados && (l.vinculados || []).some((v) =>
            sinPunto(textoCeldaPartida(v, l)).includes(f))));
        if (!casaPartida) return false;
        continue;
      }
      // F-067: Tipo recurso con la casilla desmarcada, solo lo del trabajador.
      if (clave === "tipo" && !conVinculados) {
        if (!normalizar(textoColumna(t, clave, false)).includes(filtro)) return false;
        continue;
      }
      // Obras: alguna línea cuyo texto visible case, no todas juntas (D2).
      const casa = clave === "asignaciones"
        ? t.lineas.some((l) => lineaCasa(l, filtro))
        : normalizar(textoColumna(t, clave)).includes(filtro);
      // F-030 (R16): o alguna de sus incidencias, por su obra y su texto.
      const casaIncidencia = clave === "asignaciones" &&
        (t.incidencias || []).some((i) => incidenciaCasa(i, filtro));
      if (casaIncidencia) continue;
      if (!casa) return false;
    }
    if (!q) return true;
    // Buscador libre de la fila: todos los campos juntos, y de cada línea su
    // texto visible, con su `Postv-` (F-041, R9). F-074 (R20): y el texto de
    // la celda Partida de cada línea y (si se ven) de cada subfila.
    const pajar = normalizar(
      t.nombre + " " + (t.categoria || "") + " " +
      t.lineas.map((l) => textoObra(l.cod, l.descripcion, l.es_postventa)).join(" ") +
      " " + t.lineas.map((l) => [textoCeldaPartida(l, l), ...(conVinculados
        ? (l.vinculados || []).map((v) => textoCeldaPartida(v, l)) : [])]
        .map(sinPunto).join(" ")).join(" ")
    );
    return pajar.includes(q) || pajar.includes(sinPunto(q));
  });

  const { campo, dir } = state.orden;
  filas = filas.slice().sort((a, b) => {
    let d = 0;
    if (campo === "pendientes") {
      d = ORDEN_ESTADO[a.estado] - ORDEN_ESTADO[b.estado];
    } else if (campo === "nombre") {
      d = a.nombre.localeCompare(b.nombre, "es");
    } else if (campo === "categoria") {
      d = (a.categoria || "").localeCompare(b.categoria || "", "es");
    } else if (campo === "total") {
      d = a.total - b.total;
    }
    if (d === 0) d = a.nombre.localeCompare(b.nombre, "es");
    return d * dir;
  });
  return filas;
}

// ---------------------------------------------------------------- tabla
function renderTabla() {
  retirarSugerencias();             // F-042: el campo de obra se va a rehacer
  const cuerpo = $("#cuerpo");
  cuerpo.innerHTML = "";
  const visibles = trabajadoresVisibles();
  const totalBase = state.trabajadores.filter(
    (t) => t.activo || t.lineas.length
  ).length;
  const contador = $("#contador");
  if (contador) {
    contador.textContent = totalBase
      ? `Mostrando ${visibles.length} de ${totalBase}` +
        (state.seleccion.size ? ` · ${state.seleccion.size} seleccionados` : "")
      : "";
  }
  const vacio = $("#vacio");
  vacio.classList.toggle("oculto", state.trabajadores.length > 0 && visibles.length > 0);
  vacio.textContent = state.trabajadores.length === 0
    ? "No hay trabajadores. Pulsa «Sincronizar Sigrid» para cargar los maestros."
    : "Ningún trabajador cumple los filtros activos (buscador, columnas, chips o «Solo pendientes»).";
  $("#tabla").classList.toggle("oculto", state.trabajadores.length === 0);

  if (state.seleccionIde === null && visibles.length) {
    state.seleccionIde = visibles[0].ide;
  }
  // F-078 (R12): el botón general, con el alcance de esta tabla.
  pintarBotonRegistro(visibles);
  visibles.forEach((t) => {
    cuerpo.appendChild(construirFila(t));
    if (t.ide === state.editandoIde) cuerpo.appendChild(construirFilaEditor());
  });
  // T15f, punto 2: Total se mide con las filas ya pintadas (la del cursor).
  sincronizarAnchoTabla();
}

// Las filas de un trabajador (F-050, R22): una subfila por línea (al menos
// una, la de «sin carga»), todas con su `data-ide` y su `data-linea`. Las
// columnas del trabajador van en la primera y ocupan todas (`rowSpan`); obra
// y partida, una celda por subfila. Cursor, selección y clic, por trabajador.
function construirFila(t) {
  const frag = document.createDocumentFragment();
  const n = Math.max(1, t.lineas.length);
  // F-030 (R16): detrás de las líneas, una subfila por incidencia.
  const filas = n + (t.incidencias || []).length;
  const trs = [];
  for (let idx = 0; idx < filas; idx++) {
    const tr = document.createElement("tr");
    tr.className = idx ? "fila subfila" : "fila";
    if (idx >= n) tr.classList.add("fila-inc");
    tr.dataset.ide = t.ide;
    tr.dataset.linea = idx;
    if (!t.activo) tr.classList.add("inactivo");
    if (t.ide === state.seleccionIde) tr.classList.add("seleccionada");
    if (state.seleccion.has(t.ide)) tr.classList.add("multi");
    if (t.ide === state.editandoIde) tr.classList.add("editando");

    state.columnas.forEach((clave, c) => {
      let td = null;
      if (COLUMNAS_POR_LINEA.includes(clave)) {
        td = construirCelda(t, clave, idx);
        tr.appendChild(td);
      } else if (!idx) {
        td = construirCelda(t, clave, idx);
        td.rowSpan = n;
        tr.appendChild(td);
      }
      // M2, punto 2: las celdas de los bordes de la tabla llevan la barra
      // del cursor; así el bloque se marca igual en todas sus subfilas.
      if (td && c === 0) td.classList.add("col-primera");
      if (td && c === state.columnas.length - 1) td.classList.add("col-ultima");
    });

    // T15d, punto 1: con el ratón encima de cualquier subfila se sombrea
    // el bloque entero (con `:hover`, solo la `<tr>` bajo el ratón).
    // T15e: se apunta en `state`; al entrar se apaga el que hubiera (un
    // bloque repintado bajo el ratón puede no recibir nunca su `mouseleave`).
    tr.addEventListener("mouseenter", () => {
      (state.resaltadas || []).forEach((x) => x.classList.remove("resaltada"));
      state.ratonIde = t.ide;
      state.resaltadas = trs;
      trs.forEach((x) => x.classList.add("resaltada"));
    });
    tr.addEventListener("mouseleave", () => {
      (state.resaltadas || []).forEach((x) => x.classList.remove("resaltada"));
      state.ratonIde = null;
      state.resaltadas = [];
    });
    trs.push(tr);

    // Shift+clic no debe seleccionar el texto de la tabla (F-029, R2).
    tr.addEventListener("mousedown", (ev) => {
      if (ev.shiftKey) ev.preventDefault();
    });
    // Ctrl/Cmd+clic alterna, Shift+clic hace un rango: sin editor (F-029).
    tr.addEventListener("click", (ev) => {
      if (ev.ctrlKey || ev.metaKey || ev.shiftKey) {
        marcarSeleccion(t.ide, ev.shiftKey);
        return;
      }
      state.seleccionIde = t.ide;
      state.ancla = t.ide;
      fijarSeleccion([]);
      if (state.periodoEstado === "ABIERTO") abrirEditor(t.ide);
      else renderTabla();
    });
    frag.appendChild(tr);
    // F-044 (R6): bajo la línea, una subfila por vinculado; F-067: ninguna
    // con la casilla desmarcada (el `rowSpan` de abajo cuenta las que hay).
    const vinculados = (state.verVinculados !== false && idx < n &&
      t.lineas[idx] && t.lineas[idx].vinculados) || [];
    vinculados.forEach((v) => frag.appendChild(construirFilaVinculado(t, idx, v, trs)));
  }
  // F-030 (R16): las columnas del trabajador abarcan también sus incidencias.
  if (filas > n) {
    trs[0].querySelectorAll("td[rowspan]").forEach((td) => { td.rowSpan = filas; });
  }
  // F-044 (R6): y las subfilas de sus vinculados.
  if (trs.length > filas) {
    trs[0].querySelectorAll("td[rowspan]").forEach((td) => { td.rowSpan = trs.length; });
  }
  // T15e (obs. 1 de la review 5): repintado con el ratón quieto encima, sale
  // ya sombreado (el navegador no le manda `mouseenter` hasta que se mueve).
  if (t.ide === state.ratonIde) {
    trs.forEach((x) => x.classList.add("resaltada"));
    state.resaltadas = trs;
  }
  return frag;
}

// La subfila de un vinculado bajo la línea `idx` (F-044, R6): solo las
// columnas por línea (obra con el % de la línea, tipo y partida); las del
// trabajador ya la abarcan. Cursor, sombreado y clic, los de su bloque
// (`trs`), como las demás subfilas de `construirFila`.
function construirFilaVinculado(t, idx, v, trs) {
  const tr = document.createElement("tr");
  tr.className = "fila subfila fila-vin";
  tr.dataset.ide = t.ide;
  tr.dataset.linea = idx;
  tr.dataset.vinculado = v.vinculado_ide;
  if (!t.activo) tr.classList.add("inactivo");
  if (t.ide === state.seleccionIde) tr.classList.add("seleccionada");
  if (state.seleccion.has(t.ide)) tr.classList.add("multi");
  if (t.ide === state.editandoIde) tr.classList.add("editando");
  state.columnas.forEach((clave, c) => {
    if (!COLUMNAS_POR_LINEA.includes(clave)) return;
    const td = construirCeldaVinculado(t, idx, v, clave);
    if (c === 0) td.classList.add("col-primera");
    if (c === state.columnas.length - 1) td.classList.add("col-ultima");
    tr.appendChild(td);
  });
  tr.addEventListener("mouseenter", () => {
    (state.resaltadas || []).forEach((x) => x.classList.remove("resaltada"));
    state.ratonIde = t.ide;
    state.resaltadas = trs;
    trs.forEach((x) => x.classList.add("resaltada"));
  });
  tr.addEventListener("mouseleave", () => {
    (state.resaltadas || []).forEach((x) => x.classList.remove("resaltada"));
    state.ratonIde = null;
    state.resaltadas = [];
  });
  tr.addEventListener("mousedown", (ev) => {
    if (ev.shiftKey) ev.preventDefault();
  });
  tr.addEventListener("click", (ev) => {
    if (ev.ctrlKey || ev.metaKey || ev.shiftKey) {
      marcarSeleccion(t.ide, ev.shiftKey);
      return;
    }
    state.seleccionIde = t.ide;
    state.ancla = t.ide;
    fijarSeleccion([]);
    if (state.periodoEstado === "ABIERTO") abrirEditor(t.ide);
    else renderTabla();
  });
  trs.push(tr);
  return tr;
}

// F-069 (R10, R14): la cantidad del mes de un vinculado por % (la de
// `t.importes`) o la de esa línea en uno por obra (la de la subfila).
function cantidadVinculado(t, v) {
  if (v.reparto === "pct") {
    return (t.importes || []).find((i) => i.vinculado_ide === v.vinculado_ide) || {};
  }
  return v;
}

function comentarioVinculado(t, v) {
  return v.reparto ? cantidadVinculado(t, v).comentario : v.comentario;
}

// F-069 (R14): «100 km», «80,00 €».
function fmtCantidad(cantidad, unidad) {
  if (cantidad == null) return "";
  if (unidad === "km") {
    return `${cantidad.toLocaleString("es-ES", { maximumFractionDigits: 2 })} km`;
  }
  return `${cantidad.toLocaleString("es-ES", { minimumFractionDigits: 2, maximumFractionDigits: 2 })} €`;
}

// F-069 (R14): lo que la subfila de un vinculado de cantidad enseña tras
// su tipo: su cantidad con unidad, «falta importe» o la marca de copiado.
// No reparte ni multiplica: pinta lo que llega. Sin `reparto`, nada.
function htmlCantidadVinculado(t, v) {
  if (!v.reparto) return "";
  const c = cantidadVinculado(t, v);
  if (c.cantidad == null) {
    return '<span class="cantidad-vin falta">falta importe</span>';
  }
  return `<span class="cantidad-vin">${escapeHtml(fmtCantidad(c.cantidad, v.unidad))}</span>` +
    (c.copiado ? '<span class="marca-copiado">copiado</span>' : "");
}

// F-069 (R29): el importe de un vinculado de cantidad en el modal, tal
// como lo manda el transfer: «27,36 € de 45,60 €», en km «724,5 km × 0,20
// €/km» y en caja «caja de esta obra». No calcula nada.
function textoImporteVinculado(v) {
  const eur = (x) => fmtCantidad(x, "eur");
  if (v.reparto === "obra") return `${eur(v.tot)} · caja de esta obra`;
  const base = `${eur(v.tot)} de ${eur(v.pre)}`;
  if (v.km == null) return base;
  const precio = (v.precio_km || 0).toLocaleString("es-ES",
    { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  return `${fmtCantidad(v.km, "km")} × ${precio} €/km · ${base}`;
}

// F-069 (R29, D20): en una ya registrada cuyo comentario cambia, el `tex`
// que el transfer le pondrá (su motivo ya dice «se actualiza el comentario»
// o por qué no). Sin `tex_nuevo` (transfer viejo o nada que cambiar), nada.
function htmlTexNuevo(x) {
  if (!x.tex_nuevo) return "";
  return `<div class="tex-nuevo">comentario nuevo: «${escapeHtml(x.tex_nuevo)}»</div>`;
}

// Las celdas de la subfila del vinculado `v` bajo la línea `idx` (F-044,
// R6-R9). Solo pinta lo que manda la API: el % es el de la línea y no se
// edita (R7); la partida, la elegida o la propuesta guardada en cursiva con
// su método (`htmlPartida`, R9), o la fija de la línea VAR; con el periodo
// abierto, el clic abre el selector de F-050 de ESA subfila (R8).
function construirCeldaVinculado(t, idx, v, clave) {
  const l = t.lineas[idx];
  const td = document.createElement("td");
  if (clave === "asignaciones") {
    td.className = "celda-vin";
    td.innerHTML =
      '<span class="chip-linea chip-vin" title="El % del trabajador en esta obra: ' +
      'se aplica tal cual a sus recursos y no se edita aquí">' +
      `<span class="cod">${escapeHtml(etiquetaObra(l.cod, l.es_postventa))}</span>` +
      `<span class="pct pct-heredado">${fmtPct(l.porcentaje)}</span></span>`;
  } else if (clave === "tipo") {
    td.className = "celda-tipo";
    td.innerHTML =
      `<span class="tipo-vin">${escapeHtml(v.tipo_res || v.tipo || "")}</span>` +
      `<span class="cod-vin">${escapeHtml(v.cod || "")}</span>` +
      (v.reparto ? htmlCantidadVinculado(t, v) : "");
  } else if (clave === "comentario") {
    td.className = "celda-comentario";
    td.textContent = comentarioVinculado(t, v) || "";
  } else if (clave === "partida") {
    td.className = "celda-partida celda-partida-vin";
    td.dataset.ide = t.ide;
    td.dataset.linea = idx;
    td.dataset.vinculado = v.vinculado_ide;
    if (l.partida_fija) {
      td.classList.add("fija");
      td.innerHTML = `<span class="partida-fija" title="Partida fija de la entrada">${escapeHtml(l.descripcion)}</span>`;
      return td;
    }
    td.innerHTML = htmlPartida(v);
    if (state.periodoEstado === "ABIERTO") {
      td.classList.add("editable");
      td.addEventListener("click", (ev) => {
        ev.stopPropagation();
        abrirSelectorPartida(t.ide, l.obra_ide, l.es_postventa, td);
      });
    }
  }
  return td;
}

// ------------------------------------------- selección múltiple (F-029)
// Ctrl/Cmd+clic (`rango` falso): alterna la fila; si la selección estaba
// vacía, el cursor entra antes en ella. Shift+clic (`rango`): la selección
// pasa a ser el rango de filas VISIBLES, en su orden, entre el ancla (o el
// cursor, si no hay ancla visible) y la fila. Con `fijarSeleccion`, la única
// que escribe en `state.seleccion` (R7).
function marcarSeleccion(ide, rango) {
  if (rango) {
    const visibles = trabajadoresVisibles().map((t) => t.ide);
    const a = visibles.indexOf(
      visibles.includes(state.ancla) ? state.ancla : state.seleccionIde);
    const b = visibles.indexOf(ide);
    if (a >= 0 && b >= 0) {
      const [desde, hasta] = a <= b ? [a, b] : [b, a];
      state.seleccion = new Set(visibles.slice(desde, hasta + 1));
      state.seleccionIde = ide;
      renderTabla();
      return;
    }
  }
  const estaba = state.seleccion.has(ide);
  if (state.seleccion.size === 0 && state.seleccionIde !== null)
    state.seleccion.add(state.seleccionIde);
  if (estaba) state.seleccion.delete(ide);
  else state.seleccion.add(ide);
  state.seleccionIde = ide;
  state.ancla = ide;
  renderTabla();
}

// Fija la selección múltiple tal cual (vacía con `[]`). Es la puerta por la
// que F-021 la llenará desde Sesame; no mira los filtros (R7).
function fijarSeleccion(ides) {
  const habia = state.seleccion.size > 0;
  state.seleccion = new Set(ides);
  if (habia || state.seleccion.size > 0) renderTabla();
}

// ------------------------------------------- completar al 100 % (F-029)
// Lo que falta hasta el 100 % lo calcula la API (R12): aquí solo se elige a
// quién y en qué obra, se pregunta y se pinta lo que responde.

// Selección efectiva (D6): la múltiple ∩ visibles; sin múltiple, el cursor.
function seleccionEfectiva() {
  const visibles = trabajadoresVisibles();
  if (state.seleccion.size) {
    return visibles.filter((t) => state.seleccion.has(t.ide));
  }
  return visibles.filter((t) => t.ide === state.seleccionIde);
}

// Entradas del catálogo del cuadrante (normal y `Postv-` por separado, D2)
// que casan con el texto, con la misma comparación que el autocompletado
// del editor (D1); las de código exacto, primero. Sin texto, ninguna.
function candidatasDestino(texto) {
  const q = normalizar(texto);
  if (!q) return [];
  const casan = state.catalogoObras.filter((e) => e.clave.includes(q));
  const exactas = casan.filter((e) => normalizar(e.cod) === q);
  return exactas.concat(casan.filter((e) => !exactas.includes(e)));
}

// Botón «Completar al 100 %» y tecla C (D4): abre el diálogo (R8-R11).
function abrirCompletar() {
  if (state.periodoEstado !== "ABIERTO") return;
  if (state.editandoIde !== null) {
    toast("Cierra el editor (Esc) antes de completar al 100 %", true);
    return;
  }
  if (!$("#modal-registro").classList.contains("oculto")) return;
  const filas = seleccionEfectiva();
  if (!filas.length) {
    toast("No hay trabajadores seleccionados a la vista", true);
    return;
  }
  const ocultos = state.seleccion.size ? state.seleccion.size - filas.length : 0;
  const nombres = filas.map((t) => `<li>${escapeHtml(t.nombre)}</li>`).join("");
  abrirModal(
    `<h2>Completar al 100 % · ${MESES[state.mes - 1]} ${state.anio}</h2>` +
    '<div class="motivo">A cada uno se le pone en la obra elegida lo que le ' +
    "falta hasta el 100 %. Quien ya está al 100 % o por encima no se toca. " +
    "No se registra nada en Sigrid.</div>" +
    '<h3>Obra destino</h3><input id="completar-obra" class="input" ' +
    'autocomplete="off" placeholder="Obra o Postv- (código o nombre)…">' +
    '<div id="completar-candidatas" class="completar-candidatas"></div>' +
    '<div id="completar-elegida" class="completar-elegida"></div>' +
    `<h3>Trabajadores (${filas.length})</h3>` +
    `<ul class="completar-nombres">${nombres}</ul>` +
    (ocultos
      ? `<div class="aviso">${ocultos} seleccionado(s) quedan fuera por ` +
        "estar ocultos por los filtros.</div>"
      : "") +
    '<div class="pie-modal"><button class="btn secondary" ' +
    'id="btn-completar-cancelar">Cancelar (Esc)</button>' +
    '<button class="btn primary" id="btn-completar-confirmar">' +
    "Completar (Enter)</button></div>"
  );
  montarDialogoCompletar(filas);
}

// Destino: el campo se precarga con «Filtrar obra…»; una candidata queda
// elegida, varias se eligen con ↑ ↓ (o clic), ninguna: se escribe (R10).
// Ninguna tecla del diálogo llega a `teclas` (R11).
function montarDialogoCompletar(filas) {
  const modal = $("#modal-registro .modal");
  const input = $("#completar-obra");
  const lista = $("#completar-candidatas");
  let candidatas = [];
  let activa = -1;
  let enviando = false;

  // F-050, T15f: sin tope, la lista (dentro del modal) se desplaza; al
  // repintar conserva su desplazamiento (vaciarla lo pone a 0) y la activa
  // queda a la vista.
  const pintar = () => {
    const desplazada = lista.scrollTop;
    let viva = null;
    lista.innerHTML = "";
    candidatas.forEach((e, i) => {
      const fila = document.createElement("div");
      fila.className = "sugerencia" + (i === activa ? " activa" : "") +
        (e.pv ? " es-pv" : "");
      fila.innerHTML =
        `<span class="cod">${escapeHtml(e.cod)}</span>` +
        `<span class="desc">${escapeHtml(e.obra.descripcion)}</span>`;
      fila.addEventListener("mousedown", (ev) => {
        ev.preventDefault();
        activa = i;
        pintar();
      });
      lista.appendChild(fila);
      if (i === activa) viva = fila;
    });
    lista.scrollTop = desplazada;
    if (viva) viva.scrollIntoView({ block: "nearest" });
    const elegida = candidatas[activa];
    $("#completar-elegida").innerHTML = elegida
      ? `Destino: <strong>${escapeHtml(elegida.cod)}</strong> · ` +
        `${escapeHtml(elegida.obra.descripcion)}`
      : (input.value
        ? "Ninguna obra del cuadrante casa con ese texto."
        : "Escribe el código o el nombre de la obra.");
    const boton = $("#btn-completar-confirmar");
    if (boton) boton.disabled = !elegida || enviando;
  };
  const refrescar = () => {
    candidatas = candidatasDestino(input.value);
    activa = candidatas.length ? 0 : -1;
    pintar();
  };
  const confirmar = () => {
    const elegida = candidatas[activa];
    if (!elegida || enviando) return;
    enviando = true;
    pintar();
    lanzarCompletar(elegida, filas).finally(() => {
      enviando = false;
      if ($("#completar-obra") === input) pintar();
    });
  };

  input.addEventListener("keydown", (ev) => {
    ev.stopPropagation();
    if (ev.key === "ArrowDown" && candidatas.length) {
      ev.preventDefault();
      activa = Math.min(activa + 1, candidatas.length - 1);
      pintar();
    } else if (ev.key === "ArrowUp" && candidatas.length) {
      ev.preventDefault();
      activa = Math.max(activa - 1, 0);
      pintar();
    } else if (ev.key === "Enter") { ev.preventDefault(); confirmar(); }
    else if (ev.key === "Escape") { ev.preventDefault(); cerrarModal(); }
  });
  input.addEventListener("input", refrescar);
  // Fuera del campo (los botones), tampoco llega nada a `teclas`.
  modal.addEventListener("keydown", (ev) => {
    ev.stopPropagation();
    if (ev.key === "Escape") cerrarModal();
  });
  $("#btn-completar-cancelar").addEventListener("click", cerrarModal);
  $("#btn-completar-confirmar").addEventListener("click", confirmar);

  input.value = state.filtrosCol.asignaciones || "";
  refrescar();
  input.focus();
}

// Manda el lote: solo quiénes y el destino, ninguna cifra (R12). Si va
// bien, pinta el resultado, vacía la selección (R6) y recarga el cuadrante;
// si no, enseña el motivo y conserva la selección (R13).
async function lanzarCompletar(entrada, filas) {
  try {
    const datos = await api(
      `/periodos/${state.anio}/${state.mes}/completar`,
      { method: "POST", body: JSON.stringify({
          trabajadores: filas.map((t) => t.ide),
          obra_ide: entrada.obra.ide,
          es_postventa: entrada.pv,
        }) });
    pintarResultadoCompletar(entrada, datos.resultados);
    fijarSeleccion([]);
    marcarPropuestas(datos.propuestas_en_curso);    // F-055 (R36, D9)
    await cargarPeriodo(state.anio, state.mes);
  } catch (err) {
    toast(err.message, true);
  }
}

// Resultado por trabajador, con su nombre, tal y como lo da la API (R13).
function pintarResultadoCompletar(entrada, resultados) {
  const TEXTO_RESULTADO = {
    COMPLETADO: "completado",
    YA_AL_100: "sin cambios: ya estaba al 100 %",
    EXCESO: "sin cambios: está por encima del 100 %",
    NO_VIGENTE: "sin cambios: no vigente en el mes",
    NO_VISIBLE: "sin cambios: no visible con la empresa elegida",
  };
  const filas = resultados.map((r) => {
    const t = trabajadorPorIde(r.trabajador_ide);
    const nombre = t ? t.nombre : `Trabajador ${r.trabajador_ide}`;
    const texto = (TEXTO_RESULTADO[r.resultado] || r.resultado) +
      (r.resultado === "COMPLETADO" ? ` (+${fmtPct(r.anadido)})` : "");
    return `<tr><td>${escapeHtml(nombre)}</td><td>${escapeHtml(texto)}</td></tr>`;
  }).join("");
  abrirModal(
    `<h2>Completar al 100 % en ${escapeHtml(entrada.cod)}</h2>` +
    `<div class="motivo">${escapeHtml(entrada.obra.descripcion)}</div>` +
    '<table class="tabla-reg"><thead><tr><th>Trabajador</th>' +
    `<th>Resultado</th></tr></thead><tbody>${filas}</tbody></table>` +
    '<div class="pie-modal"><button class="btn primary" ' +
    'id="btn-completar-cerrar">Cerrar</button></div>'
  );
  $("#modal-registro .modal").addEventListener("keydown", (ev) => {
    ev.stopPropagation();
    if (ev.key === "Escape" || ev.key === "Enter") {
      ev.preventDefault();
      cerrarModal();
    }
  });
  const cerrar = $("#btn-completar-cerrar");
  cerrar.addEventListener("click", cerrarModal);
  cerrar.focus();
}

function construirCelda(t, clave, idx) {
  const td = document.createElement("td");
  if (clave === "nombre") {
    td.className = "celda-nombre";
    td.innerHTML =
      `<span class="nombre">${escapeHtml(t.nombre)}</span>` +
      (t.activo ? "" : '<span class="tag-baja">BAJA</span>') +
      (t.empresa === null
        ? '<span class="tag-sin-empresa" title="Sin empresa en el maestro">' +
          "sin empresa</span>"
        : "");
  } else if (clave === "categoria") {
    td.className = "celda-categoria";
    td.textContent = t.categoria || "—";
  } else if (clave === "tipo") {
    // F-044 (R6): la fila de la línea es la del trabajador; las de
    // incidencia no llevan tipo.
    td.className = "celda-tipo";
    td.textContent = incidenciaDeSubfila(t, idx) ? "" : "Persona";
  } else if (clave === "asignaciones") {
    // F-050 (R22): solo la línea de esta subfila.
    const chips = document.createElement("div");
    chips.className = "celda-chips";
    const l = t.lineas[idx];
    const inc = incidenciaDeSubfila(t, idx);       // F-030 (R16)
    if (inc) {
      const chip = document.createElement("span");
      // Anexo R30 (R38): la quitada del cuadrante que sigue en Sigrid, tachada.
      chip.className = "chip-linea chip-inc" + (inc.quitada ? " inc-quitada" : "");
      chip.title = `${inc.obra_descripcion} · ${inc.nombre}` + (inc.quitada
        ? " · quitada del cuadrante: sigue en Sigrid hasta retirarla a mano" : "");
      chip.innerHTML =
        `<span class="cod">${escapeHtml(inc.obra_cod)}</span>` +
        `<span class="inc">${escapeHtml(textoIncidencia(inc))}</span>` +
        (inc.quitada ? '<span class="quitada">quitada · sigue en Sigrid</span>' : "");
      chips.appendChild(chip);
    } else if (!l) {
      chips.innerHTML = '<span class="sin-carga-texto">sin carga</span>';
    } else {
      const chip = document.createElement("span");
      chip.className = "chip-linea" + (l.es_postventa ? " pv" : "") +
        (l.ofrecible ? "" : " obra-baja") +
        (l.otra_empresa ? " chip-otra-empresa" : "");
      chip.title = l.descripcion +
        (l.ofrecible ? "" : " (la obra ya no se ofrece en este modo)") +
        (l.otra_empresa
          ? " · la obra no es de la empresa de las obras: no se registrará"
          : "");
      chip.innerHTML =
        `<span class="cod">${escapeHtml(etiquetaObra(l.cod, l.es_postventa))}</span>` +
        `<span class="pct">${fmtPct(l.porcentaje)}</span>`;
      chips.appendChild(chip);
    }
    td.appendChild(chips);
  } else if (clave === "comentario") {
    // F-069 (R13): el comentario del titular de esa línea, tal cual.
    td.className = "celda-comentario";
    const l = t.lineas[idx];
    td.textContent = (l && l.comentario) || "";
  } else if (clave === "partida") {
    // F-050 (R24, R25): la fija de una entrada o, si no, la celda de F-074
    // (R17: elegida, propuesta, buscando, no encuentra, sin calcular o «—»);
    // con el periodo abierto, el clic abre el selector (no el editor).
    td.className = "celda-partida";
    const l = t.lineas[idx];
    if (!l) return td;
    td.dataset.ide = t.ide;         // F-055 (R36): para repintar solo esta
    td.dataset.linea = idx;
    if (l.partida_fija) {
      td.classList.add("fija");
      td.innerHTML = `<span class="partida-fija" title="Partida fija de la entrada">${escapeHtml(l.descripcion)}</span>`;
    } else if (l.partida_ide != null) {
      td.innerHTML = `<span class="partida-elegida">${escapeHtml(textoPartida(l))}</span>`;
    } else {
      td.innerHTML = htmlPartida(l);
    }
    if (state.periodoEstado === "ABIERTO" && !l.partida_fija) {
      td.classList.add("editable");
      td.addEventListener("click", (ev) => {
        ev.stopPropagation();
        abrirSelectorPartida(t.ide, l.obra_ide, l.es_postventa, td);
      });
    }
  } else if (clave === "total") {
    td.className = "celda-total num";
    td.appendChild(badgeTotal(t.total, t.estado));
    if (t.lineas.length && state.periodoEstado === "ABIERTO") {
      const btnS = document.createElement("button");
      btnS.className = "btn-deshacer-fila btn-sigrid-fila";
      btnS.textContent = "⇪ Sigrid";
      btnS.title = "Registrar en Sigrid solo este trabajador";
      btnS.addEventListener("click", (ev) => {
        ev.stopPropagation();
        registroPreflight(t.ide);
      });
      td.appendChild(btnS);
    }
    if (t.puede_deshacer && state.periodoEstado === "ABIERTO") {
      const btn = document.createElement("button");
      btn.className = "btn-deshacer-fila";
      btn.textContent = "↩";
      btn.title = "Deshacer última modificación (Ctrl+Z)";
      btn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        deshacer(t.ide);
      });
      td.appendChild(btn);
    }
  }
  return td;
}

// La incidencia de la subfila `idx` (F-030, R16): las subfilas de
// incidencia van detrás de las de línea (al menos una, la de «sin carga»).
function incidenciaDeSubfila(t, idx) {
  const n = Math.max(1, t.lineas.length);
  return idx >= n ? (t.incidencias || [])[idx - n] || null : null;
}

// «V del 5 al 9»: la incidencia en la tabla (F-030, R16).
function textoIncidencia(i) {
  return `${i.letra} del ${i.dia_desde} al ${i.dia_hasta}`;
}

// ¿La incidencia casa con el filtro de Obra? `q` llega normalizado (R16).
function incidenciaCasa(i, q) {
  return normalizar(`${i.obra_cod} ${i.obra_descripcion} ${textoIncidencia(i)} ` +
    `${i.nombre}`).includes(q);
}

// Total: ✓ OK · ✗ con lo que falta o sobra hasta el 100 %.
function badgeTotal(total, estado) {
  const span = document.createElement("span");
  span.className = "total-badge";
  const diff = Math.round(Math.abs(100 - total) * 100) / 100;
  if (estado === "OK") {
    span.classList.add("t-ok");
    span.innerHTML =
      `<span class="marca-estado">✓</span><span>${fmtPct(total)}</span>`;
  } else if (estado === "FALTA") {
    span.classList.add("t-falta");
    span.innerHTML =
      `<span class="marca-estado">✗</span><span>${fmtPct(total)}</span>` +
      `<span class="detalle">falta ${fmtPct(diff)}</span>`;
  } else if (estado === "EXCESO") {
    span.classList.add("t-sobra");
    span.innerHTML =
      `<span class="marca-estado">✗</span><span>${fmtPct(total)}</span>` +
      `<span class="detalle">sobra ${fmtPct(diff)}</span>`;
  } else {
    span.classList.add("t-sin");
    span.innerHTML = "<span>— sin carga</span>";
  }
  return span;
}

// ---------------------------------------------------------------- editor
function trabajadorPorIde(ide) {
  return state.trabajadores.find((t) => t.ide === ide) || null;
}

async function abrirEditor(ide) {
  if (state.editandoIde === ide) return;
  if (state.editandoIde !== null) await cerrarEditor();
  const t = trabajadorPorIde(ide);
  if (!t) return;
  state.editandoIde = ide;
  cargarEdicion(t);
  renderTabla();
  const editor = $("#cuerpo tr.fila-editor");
  if (editor) {
    const input = editor.querySelector(".obra-input");
    if (input) input.focus();
    editor.scrollIntoView({ block: "nearest" });
  }
}

async function cerrarEditor() {
  if (state.editandoIde === null) return;
  await guardarAhora();
  state.editandoIde = null;
  state.edicion = [];
  state.incidenciasEdicion = [];
  renderTabla();
}

// El editor parte de lo guardado del trabajador `t` (F-030): sus líneas, sus
// incidencias y la foto de las dos que guardarAhora compara para saber qué
// PUT hace falta (R15). Anexo R30: cada incidencia lleva su `id` (R37) y las
// quitadas, que siguen en Sigrid, no entran en el editor (R38).
function cargarEdicion(t) {
  state.edicion = t.lineas.map((l) => ({ ...l }));
  state.incidenciasEdicion = (t.incidencias || []).filter((i) => !i.quitada).map((i) => ({
    id: i.id,
    obra_ide: i.obra_ide,
    cod: i.obra_cod,
    descripcion: i.obra_descripcion,
    codigo: i.codigo,
    letra: i.letra,
    nombre: i.nombre,
    dia_desde: i.dia_desde,
    dia_hasta: i.dia_hasta,
  }));
  state.lineasGuardadas = JSON.stringify(cuerpoLineas(state.edicion));
  state.incidenciasGuardadas = JSON.stringify(cuerpoIncidencias(state.incidenciasEdicion));
  // F-069 (R11): una casilla por vinculado por % y una «Caja · obra» por
  // cada línea con un vinculado por obra, con lo que mande la API.
  // Solo si la fila trae alguno (sin ellos, lo de hoy).
  const conImportes = (t.importes || []).length > 0 || (t.lineas || []).some(
    (l) => (l.vinculados || []).some((v) => v.reparto === "obra"));
  state.importesEdicion = conImportes ? importesDeFila(t) : [];
}

// F-069 (R11): las casillas de cantidad del editor, de lo que trae la fila.
function importesDeFila(t) {
  const casillas = (t.importes || []).map((i) => ({
    vinculado_ide: i.vinculado_ide,
    etiqueta: `${i.tipo || ""} ${i.cod || ""}`.trim(),
    unidad: i.unidad,
    cantidad: i.cantidad == null ? "" : String(i.cantidad).replace(".", ","),
    comentario: i.comentario || "",
    copiado: !!i.copiado,
  }));
  (t.lineas || []).forEach((l) => (l.vinculados || []).forEach((v) => {
    if (v.reparto !== "obra") return;
    casillas.push({
      vinculado_ide: v.vinculado_ide,
      obra_ide: l.obra_ide,
      es_postventa: l.es_postventa,
      etiqueta: `Caja · ${etiquetaObra(l.cod, l.es_postventa)}`,
      unidad: v.unidad || "eur",
      cantidad: v.cantidad == null ? "" : String(v.cantidad).replace(".", ","),
      comentario: v.comentario || "",
      copiado: !!v.copiado,
    });
  }));
  // T23 (review 1, cambio 1): cada casilla recuerda lo que la API tiene de
  // ella (`guardada`) y si estaba copiada: el PUT lleva solo las que cambian.
  casillas.forEach((c) => {
    c.guardada = firmaImporte(c);
    c.copiadoGuardado = c.copiado;
    c.revisado = false;
  });
  return casillas;
}

// F-069 (R12): coma o punto decimal; vacía ⇒ `null`. Lo que no es un número
// va tal cual: lo rechaza la API (422) y sale en el aviso de siempre.
function cantidadTecleada(texto) {
  const limpio = String(texto == null ? "" : texto).trim();
  if (!limpio) return null;
  const n = Number(limpio.replace(",", "."));
  return Number.isFinite(n) ? n : limpio;
}

// F-069 (R4, R12): lo que se manda de una casilla (sin `revisado`); vacía ⇒
// `null`, y un comentario sin cantidad viaja igual (D19).
function elementoImporte(c) {
  return {
    vinculado_ide: c.vinculado_ide,
    ...(c.obra_ide != null ? { obra_ide: c.obra_ide, es_postventa: !!c.es_postventa } : {}),
    cantidad: cantidadTecleada(c.cantidad),
    comentario: (c.comentario || "").trim() || null,
  };
}

function firmaImporte(c) {
  return JSON.stringify(elementoImporte(c));
}

// F-069 (R12, D18; review 1, cambio 1): el PUT lleva SOLO las casillas que
// cambiaron desde lo guardado o con «Revisado» pulsado (`revisado: true`):
// actuar sobre una no toca el `copiado` de otra. Sin ninguna, `[]` (sin PUT).
function cuerpoImportes(casillas) {
  return casillas
    .filter((c) => c.revisado || firmaImporte(c) !== c.guardada)
    .map((c) => ({ ...elementoImporte(c), ...(c.revisado ? { revisado: true } : {}) }));
}

// F-069 (R11): la casilla de un vinculado de cantidad en el editor.
function chipImporte(casilla) {
  const chip = document.createElement("span");
  chip.className = "chip-edit chip-importe" + (casilla.copiado ? " copiado" : "");
  const etiqueta = document.createElement("span");
  etiqueta.className = "cod";
  etiqueta.textContent = casilla.etiqueta;
  chip.appendChild(etiqueta);
  const cantidad = document.createElement("input");
  cantidad.className = "importe-cantidad";
  cantidad.inputMode = "decimal";
  cantidad.value = casilla.cantidad;
  cantidad.placeholder = casilla.unidad === "km" ? "km" : "€";
  cantidad.title = "Admite operaciones: 30+10, 100/3, (8+4)*2";   // F-081 (R21)
  // D18: la marca solo se va al teclear OTRA cantidad que la guardada (o con
  // «Revisado»); la misma, o solo el comentario, no la quitan (como la API).
  function aplicarCantidad() {
    casilla.cantidad = cantidad.value;
    const guardada = casilla.guardada ? JSON.parse(casilla.guardada).cantidad : null;
    casilla.copiado = !!casilla.copiadoGuardado && !casilla.revisado &&
      cantidadTecleada(cantidad.value) === guardada;
    pintarMarca();
    programarGuardado();
  }
  // F-081 (R12): una operación no cuenta hasta confirmarla: ni la cantidad,
  // ni la marca, ni el guardado; se ve en cursiva.
  cantidad.addEventListener("input", () => {
    const operacion = esExpresion(cantidad.value);
    cantidad.classList.toggle("expresion", operacion);
    if (!operacion) aplicarCantidad();
  });
  // F-081 (R13, R14): salir o Enter (el foco no se mueve) confirman: el
  // resultado sigue como si se hubiera tecleado (los topes, en la API); si no
  // es válida, aviso y vuelve lo último válido, sin guardar.
  const confirmar = () => {
    cantidad.classList.remove("expresion");
    if (!esExpresion(cantidad.value)) return;
    const r = confirmarExpresion(cantidad.value, "cantidad");
    if (!r.ok) {
      toast(r.mensaje, true);
      cantidad.value = casilla.cantidad;
      return;
    }
    cantidad.value = textoNumero(r.valor);
    aplicarCantidad();
  };
  cantidad.addEventListener("blur", confirmar);
  cantidad.addEventListener("keydown", (ev) => {
    if (ev.key !== "Enter") return;
    ev.preventDefault();
    confirmar();
  });
  chip.appendChild(cantidad);
  const unidad = document.createElement("span");
  unidad.className = "importe-unidad";
  unidad.textContent = casilla.unidad === "km" ? "km" : "€";
  chip.appendChild(unidad);
  const comentario = document.createElement("input");
  comentario.className = "importe-comentario";
  comentario.maxLength = 200;
  comentario.placeholder = "Comentario";
  comentario.value = casilla.comentario;
  comentario.addEventListener("input", () => {
    casilla.comentario = comentario.value;
    programarGuardado();
  });
  chip.appendChild(comentario);
  const marca = document.createElement("span");
  marca.className = "marca-copiado";
  marca.textContent = "copiado del mes anterior, sin revisar";
  const revisado = document.createElement("button");
  revisado.type = "button";
  revisado.className = "btn secondary small btn-revisado";
  revisado.textContent = "Revisado";
  revisado.addEventListener("click", () => {
    casilla.copiado = false;
    casilla.revisado = true;          // D18: el PUT lleva `revisado: true`
    pintarMarca();
    programarGuardado();
  });
  // La marca y «Revisado», solo mientras la casilla siga copiada.
  function pintarMarca() {
    marca.remove();
    revisado.remove();
    chip.classList.remove("copiado");
    if (!casilla.copiado) return;
    chip.classList.add("copiado");
    chip.appendChild(marca);
    chip.appendChild(revisado);
  }
  pintarMarca();
  return chip;
}

function construirFilaEditor() {
  const tr = document.createElement("tr");
  tr.className = "fila-editor";
  const td = document.createElement("td");
  td.colSpan = state.columnas.length;
  const editor = document.createElement("div");
  editor.className = "editor";
  td.appendChild(editor);
  tr.appendChild(td);
  pintarEditor(editor);
  return tr;
}

function pintarEditor(editor) {
  editor.innerHTML = "";

  state.edicion.forEach((linea, idx) => {
    editor.appendChild(chipEditable(linea, idx, editor));
  });
  // F-030 (R14): las incidencias, aparte y detrás.
  state.incidenciasEdicion.forEach((inc, idx) => {
    editor.appendChild(chipIncidencia(inc, idx, editor));
  });
  // F-069 (R11): tras las incidencias, las cantidades (periodo abierto).
  if (state.periodoEstado === "ABIERTO") {
    (state.importesEdicion || []).forEach((casilla) => {
      editor.appendChild(chipImporte(casilla));
    });
  }

  // --- añadir obra (normal o Postv-) ---
  const anadir = document.createElement("div");
  anadir.className = "anadir";
  const inputObra = document.createElement("input");
  inputObra.className = "obra-input";
  inputObra.placeholder = "Añadir obra o Postv- (código o nombre)…";
  inputObra.autocomplete = "off";
  anadir.appendChild(inputObra);
  // El panel de sugerencias NO va dentro de la fila: lo cuelga de <body>
  // montarAutocompletado (F-042).
  const sugerencias = document.createElement("div");
  sugerencias.className = "sugerencias oculto";
  editor.appendChild(anadir);
  montarAutocompletado(inputObra, sugerencias, editor);

  // --- total en vivo + indicador de guardado ---
  const total = totalEdicion();
  const badge = badgeTotal(total.suma, total.estado);
  badge.classList.add("total-vivo");
  editor.appendChild(badge);
  const guardando = document.createElement("span");
  guardando.className = "guardando";
  guardando.textContent = state.guardadoPendiente ? "●" : "✓";
  editor.appendChild(guardando);

  // --- acciones ---
  const acciones = document.createElement("div");
  acciones.className = "acciones-fila";
  const btnArriba = document.createElement("button");
  btnArriba.className = "btn secondary small";
  btnArriba.textContent = "⤒ Copiar fila superior (F7)";
  btnArriba.addEventListener("click", () => copiarDeArriba(state.editandoIde));
  const btnRepetir = document.createElement("button");
  btnRepetir.className = "btn secondary small";
  btnRepetir.textContent = "↺ Mes anterior (F8)";
  btnRepetir.addEventListener("click", () => copiarTrabajador(state.editandoIde));
  const btnSigrid = document.createElement("button");
  btnSigrid.className = "btn secondary small btn-sigrid-editor";
  btnSigrid.textContent = "⇪ Registrar en Sigrid";
  btnSigrid.title = "Registrar en Sigrid solo este trabajador";
  btnSigrid.addEventListener("click", async () => {
    const ide = state.editandoIde;
    await guardarAhora();              // no registrar sin guardar
    registroPreflight(ide);
  });
  const btnHecho = document.createElement("button");
  btnHecho.className = "btn primary small";
  btnHecho.textContent = "Hecho (Esc)";
  btnHecho.addEventListener("click", () => cerrarEditor());
  acciones.appendChild(btnArriba);
  acciones.appendChild(btnRepetir);
  acciones.appendChild(btnSigrid);
  acciones.appendChild(btnHecho);
  editor.appendChild(acciones);
}

function chipEditable(linea, idx, editor) {
  const chip = document.createElement("span");
  chip.className = "chip-edit" + (linea.es_postventa ? " pv" : "");

  const cod = document.createElement("span");
  cod.className = "cod";
  cod.textContent = etiquetaObra(linea.cod, linea.es_postventa);
  cod.title = linea.descripcion;
  chip.appendChild(cod);

  const pct = document.createElement("input");
  pct.className = "pct-input";
  pct.inputMode = "decimal";
  pct.value = linea.porcentaje ? String(linea.porcentaje).replace(".", ",") : "";
  pct.title = "Admite operaciones: 30+10, 100/3, (8+4)*2";   // F-081 (R21)

  // F-030 (R8-R13): con alguna letra la celda busca una incidencia en vez de
  // un %; sin letras, lo de hoy (R1). `previo` es la celda antes de la
  // primera letra: Escape o salir sin elegir la reponen, y el % de la línea
  // no se toca mientras haya letras (R9). Estas escuchas van ANTES que las
  // de hoy: al elegir, paran las de hoy (Enter no va al buscador de obra y
  // el blur de la celda que se va no la rellena).
  let previo = pct.value;
  let desplegable = null;
  let elegida = false;
  const reponer = () => {
    desplegable.cerrar();
    desplegable = null;
    pct.value = previo;
  };
  const elegirIncidencia = (tipo) => {
    desplegable.cerrar();
    desplegable = null;
    elegida = true;
    if (linea.nueva) {
      // R13: la línea la acaba de crear el buscador de obra; se quita y el
      // guardado diferido la borra en la API.
      state.edicion.splice(state.edicion.indexOf(linea), 1);
    } else {
      pct.value = previo;
    }
    state.incidenciasEdicion.push({
      obra_ide: linea.obra_ide,
      cod: linea.cod,
      descripcion: linea.descripcion,
      codigo: tipo.codigo,
      letra: tipo.letra,
      nombre: tipo.nombre,
      dia_desde: null,
      dia_hasta: null,
    });
    pintarEditor(editor);
    enfocarDiaIncidencia(editor, state.incidenciasEdicion.length - 1);
    programarGuardado();
  };
  pct.addEventListener("keydown", (ev) => {
    if (!desplegable) return;
    if (ev.key === "ArrowDown" || ev.key === "ArrowUp") {
      ev.preventDefault();
      desplegable.mover(ev.key === "ArrowDown" ? 1 : -1);
    } else if (ev.key === "Enter" || (ev.key === "Tab" && desplegable.hayActiva())) {
      // Sin coincidencias, Enter no hace nada (R10).
      ev.preventDefault();
      ev.stopImmediatePropagation();
      desplegable.elegirActiva();
    } else if (ev.key === "Escape") {
      ev.stopPropagation();
      reponer();
    }
  });
  pct.addEventListener("blur", (ev) => {
    if (elegida) {
      ev.stopImmediatePropagation();
      return;
    }
    linea.nueva = false;                 // R13: el foco ha salido de su %
    if (desplegable) reponer();
  });
  pct.addEventListener("input", () => {
    if (/\p{L}/u.test(pct.value)) {
      if (!desplegable) desplegable = montarDesplegableIncidencias(pct, elegirIncidencia);
      desplegable.refrescar(pct.value);
      return;
    }
    if (desplegable) {                   // R12: se borraron las letras
      desplegable.cerrar();
      desplegable = null;
    }
    // F-081 (R7): una operación no cuenta hasta confirmarla (al salir): ni
    // el % de la línea, ni el total, ni el guardado; se ve en cursiva.
    const operacion = esExpresion(pct.value);
    pct.classList.toggle("expresion", operacion);
    if (operacion) return;
    previo = pct.value;
    linea.porcentaje = parsearPct(pct.value);
    refrescarTotalVivo(editor);
    programarGuardado();
  });
  // F-081 (R8-R10): al salir, la operación se evalúa. Con letras no llega
  // aquí como operación: la rama de F-030 ya repuso la celda. Va ANTES que
  // la de «en blanco», que ve después un número o un vacío.
  pct.addEventListener("blur", (ev) => {
    pct.classList.remove("expresion");
    if (!esExpresion(pct.value) || /\p{L}/u.test(pct.value)) return;
    const r = confirmarExpresion(pct.value, "pct");
    if (!r.ok) {
      // R9, R10: aviso, la celda vuelve al % de la línea y no se guarda; si
      // vuelve vacía, tampoco la rellena la escucha de «en blanco».
      toast(r.mensaje, true);
      pct.value = linea.porcentaje ? textoNumero(linea.porcentaje) : "";
      previo = pct.value;
      if (pct.value === "") ev.stopImmediatePropagation();
      return;
    }
    pct.value = textoNumero(r.valor);
    previo = pct.value;
    linea.porcentaje = r.valor;
    refrescarTotalVivo(editor);
    programarGuardado();
  });
  // Si se deja en blanco, se rellena con lo que falta hasta el 100 %.
  pct.addEventListener("blur", () => {
    if (pct.value.trim() !== "") return;
    const restante = restanteSin(linea);
    if (restante > 0) {
      linea.porcentaje = restante;
      pct.value = String(restante).replace(".", ",");
      refrescarTotalVivo(editor);
      programarGuardado();
    }
  });
  pct.addEventListener("keydown", (ev) => {
    if (ev.key === "Enter") {
      ev.preventDefault();
      pct.blur();
      const inputObra = editor.querySelector(".obra-input");
      if (inputObra) inputObra.focus();
    }
  });
  chip.appendChild(pct);

  const btnPv = document.createElement("button");
  btnPv.className = "btn-pv" + (linea.es_postventa ? " activo" : "");
  btnPv.textContent = "PV";
  btnPv.title = "Alternar postventa";
  btnPv.addEventListener("click", () => {
    // F-025 (R23): solo a un modo que la API ofrece para esa obra.
    const ofrecido = linea.es_postventa ? linea.obra_activa : linea.obra_admite_postventa;
    if (!ofrecido) {
      toast(linea.es_postventa
        ? "Esa obra no se ofrece como obra normal"
        : "Esa obra no admite postventa", true);
      return;
    }
    const nuevaClave = `${linea.obra_ide}|${!linea.es_postventa}`;
    const duplicada = state.edicion.some(
      (l, i) => i !== idx && `${l.obra_ide}|${l.es_postventa}` === nuevaClave
    );
    if (duplicada) {
      toast("Ya existe esa obra en ese modo (normal/postventa)", true);
      return;
    }
    linea.es_postventa = !linea.es_postventa;
    pintarEditor(editor);
    programarGuardado();
  });
  chip.appendChild(btnPv);

  const btnX = document.createElement("button");
  btnX.className = "btn-x";
  btnX.textContent = "✕";
  btnX.title = "Quitar";
  btnX.addEventListener("click", () => {
    state.edicion.splice(idx, 1);
    pintarEditor(editor);
    programarGuardado();
  });
  chip.appendChild(btnX);

  // F-069 (R9, R11): el comentario del titular de esta línea.
  const comentario = document.createElement("input");
  comentario.className = "linea-comentario";
  comentario.maxLength = 200;
  comentario.placeholder = "Comentario";
  comentario.value = linea.comentario || "";
  comentario.addEventListener("input", () => {
    linea.comentario = comentario.value;
    programarGuardado();
  });
  chip.appendChild(comentario);

  return chip;
}

// Chip de una incidencia en el editor (F-030, R14, R15): «obra · letra
// nombre · del [ ] al [ ] · ✕». Sin PV y fuera del total en vivo. Un día
// vacío viaja como null y lo completa la API (1 y el último del mes: los
// marcadores solo lo enseñan). Enter en «del» pasa a «al»; Enter en «al» y
// Escape en cualquiera vuelven al buscador de obra.
function chipIncidencia(inc, idx, editor) {
  const chip = document.createElement("span");
  chip.className = "chip-edit chip-inc";

  const cod = document.createElement("span");
  cod.className = "cod";
  cod.textContent = inc.cod;
  cod.title = inc.descripcion;
  chip.appendChild(cod);

  const tipo = document.createElement("span");
  tipo.className = "inc-tipo";
  tipo.textContent = `${inc.letra} ${inc.nombre}`;
  chip.appendChild(tipo);

  const alBuscador = () => {
    const inputObra = editor.querySelector(".obra-input");
    if (inputObra) inputObra.focus();
  };
  const ultimo = new Date(state.anio, state.mes, 0).getDate();
  const dias = {};
  [["desde", "del", "1"], ["hasta", "al", String(ultimo)]].forEach(([campo, rotulo, marcador]) => {
    const etiqueta = document.createElement("span");
    etiqueta.className = "inc-rotulo";
    etiqueta.textContent = rotulo;
    chip.appendChild(etiqueta);
    const dia = document.createElement("input");
    dia.className = "inc-dia inc-" + campo;
    dia.inputMode = "numeric";
    dia.maxLength = 2;
    dia.placeholder = marcador;
    const valor = inc["dia_" + campo];
    dia.value = valor == null ? "" : String(valor);
    dia.addEventListener("input", () => {
      inc["dia_" + campo] = parsearDia(dia.value);
      programarGuardado();
    });
    dia.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter") {
        ev.preventDefault();
        if (campo === "desde") dias.hasta.focus();
        else alBuscador();
      } else if (ev.key === "Escape") {
        alBuscador();
      }
    });
    dias[campo] = dia;
    chip.appendChild(dia);
  });

  const btnX = document.createElement("button");
  btnX.className = "btn-x";
  btnX.textContent = "✕";
  btnX.title = "Quitar la incidencia";
  btnX.addEventListener("click", () => {
    state.incidenciasEdicion.splice(idx, 1);
    pintarEditor(editor);
    programarGuardado();
  });
  chip.appendChild(btnX);

  return chip;
}

// Día tecleado en el chip de una incidencia: 1 o 2 cifras; si no, vacío
// (null), que la API completa (F-030, R17).
function parsearDia(texto) {
  const limpio = String(texto).trim();
  return /^\d{1,2}$/.test(limpio) ? parseInt(limpio, 10) : null;
}

// ------------------------------------------- panel de sugerencias (F-042)
// El panel cuelga de <body> y es `position: fixed` (styles.css): ni
// `.panel { overflow: hidden }` ni `.panel-tabla { overflow: auto }` (la zona
// de trabajadores con scroll propio, F-070) lo recortan, también en la última fila. Hay uno solo a la vez; esta variable
// guarda cómo quitar el vivo (su nodo y sus escuchas de scroll y resize).
let desmontarSugerencias = null;

// Dónde va el panel, en coordenadas de la ventana. `campo` es el
// getBoundingClientRect() del campo de obra, `alto` el alto natural del
// panel (con el tope de 280 px del CSS) y `ventana` {alto, ancho}. Debajo
// del campo; si ahí no cabe y encima hay más sitio, encima. Nunca se sale de
// la ventana: el ancho y el alto se limitan al sitio que hay.
// F-050, T15d: `minimo` (0 en F-042, que no cambia) es el alto útil que el
// panel tiene que poder enseñar aunque ahora mida menos («Cargando…»): con
// él se decide arriba o abajo y es el tope mínimo; si no cabe en ningún
// lado, el panel se mete en la ventana aunque tape su campo.
function posicionSugerencias(campo, alto, ventana, minimo = 0) {
  const HUECO = 4;     // entre el campo y el panel
  const MARGEN = 8;    // con el borde de la ventana
  const ancho = Math.min(430, ventana.ancho - 2 * MARGEN);
  const left = Math.max(MARGEN, Math.min(campo.left, ventana.ancho - MARGEN - ancho));
  const abajo = ventana.alto - campo.bottom - HUECO - MARGEN;
  const arriba = campo.top - HUECO - MARGEN;
  const suelo = Math.max(0, Math.min(minimo, ventana.alto - 2 * MARGEN));
  const quiere = Math.max(alto, suelo);
  const haciaArriba = quiere > abajo && arriba > abajo;
  const altoMax = Math.max(0, Math.min(quiere, Math.max(haciaArriba ? arriba : abajo, suelo)));
  let top = haciaArriba ? campo.top - HUECO - Math.min(alto, altoMax) : campo.bottom + HUECO;
  if (suelo) {
    top = Math.max(MARGEN, haciaArriba ? top : Math.min(top, ventana.alto - MARGEN - altoMax));
  }
  return { top, left, ancho, altoMax, haciaArriba };
}

// Coloca el panel junto al campo (si está abierto).
// F-050, T15f: sin el tope de 14 la lista se desplaza; medirla sin el
// `max-height` de la vez anterior recorta su `scrollTop` (lección de T15e):
// se guarda antes y se repone después.
function colocarSugerencias(input, panel) {
  if (panel.classList.contains("oculto")) return;
  const desplazada = panel.scrollTop;
  panel.style.maxHeight = "";       // alto natural, con el tope del CSS
  const pos = posicionSugerencias(input.getBoundingClientRect(), panel.offsetHeight, {
    alto: document.documentElement.clientHeight,
    ancho: document.documentElement.clientWidth,
  });
  panel.style.top = `${pos.top}px`;
  panel.style.left = `${pos.left}px`;
  panel.style.width = `${pos.ancho}px`;
  panel.style.maxHeight = `${pos.altoMax}px`;
  panel.scrollTop = desplazada;
}

// Quita el panel vivo y sus escuchas. La llaman renderTabla (cerrar el
// editor, cambiar de fila o repintar destruyen el campo) y
// montarAutocompletado antes de montar uno nuevo.
function retirarSugerencias() {
  if (desmontarSugerencias) desmontarSugerencias();
  desmontarSugerencias = null;
}

function montarAutocompletado(input, panel, editor) {
  let candidatas = [];
  let activa = -1;

  retirarSugerencias();
  document.body.appendChild(panel);
  // T15f: el `scroll` de la propia lista (la rueda) no lo recoloca.
  const recolocar = (ev) => {
    if (ev && ev.type === "scroll" && panel.contains(ev.target)) return;
    colocarSugerencias(input, panel);
  };
  // En captura: el scroll de `.panel-tabla` no burbujea hasta window.
  window.addEventListener("scroll", recolocar, true);
  window.addEventListener("resize", recolocar);
  desmontarSugerencias = () => {
    window.removeEventListener("scroll", recolocar, true);
    window.removeEventListener("resize", recolocar);
    panel.remove();
  };

  const refrescar = () => {
    const q = normalizar(input.value);
    candidatas = state.catalogoObras
      .filter((e) => !q || e.clave.includes(q));
    activa = candidatas.length ? 0 : -1;
    panel.innerHTML = "";
    candidatas.forEach((e, i) => {
      const fila = document.createElement("div");
      fila.className = "sugerencia" + (i === activa ? " activa" : "") +
        (e.pv ? " es-pv" : "");
      fila.innerHTML =
        `<span class="cod">${escapeHtml(e.cod)}</span>` +
        `<span class="desc">${escapeHtml(e.obra.descripcion)}</span>`;
      fila.addEventListener("mousedown", (ev) => {
        ev.preventDefault();
        elegir(e);
      });
      panel.appendChild(fila);
    });
    panel.classList.toggle("oculto", !q || candidatas.length === 0);
    colocarSugerencias(input, panel);
  };

  // T15f: la activa, siempre a la vista dentro del panel (como
  // `scrollIntoView` «nearest», sin mover la página).
  const marcarActiva = () => {
    panel.querySelectorAll(".sugerencia").forEach((el, i) => {
      el.classList.toggle("activa", i === activa);
      if (i !== activa) return;
      if (el.offsetTop < panel.scrollTop) {
        panel.scrollTop = el.offsetTop;
      } else if (el.offsetTop + el.offsetHeight > panel.scrollTop + panel.clientHeight) {
        panel.scrollTop = el.offsetTop + el.offsetHeight - panel.clientHeight;
      }
    });
  };

  const elegir = (entrada) => {
    input.value = "";
    panel.classList.add("oculto");
    const existente = state.edicion.find(
      (l) => l.obra_ide === entrada.obra.ide && l.es_postventa === entrada.pv
    );
    if (existente) {
      pintarEditor(editor);
      enfocarPct(editor, state.edicion.indexOf(existente));
      return;
    }
    const restante = 100 - totalEdicion().suma;
    state.edicion.push({
      obra_ide: entrada.obra.ide,
      cod: entrada.obra.cod,
      descripcion: entrada.obra.descripcion,
      es_postventa: entrada.pv,
      porcentaje: restante > 0 ? Math.round(restante * 100) / 100 : 100,
      // Las marcas de la obra, tal y como las da la API (las mira el botón
      // PV); el catálogo solo ofrece entradas ofrecibles.
      obra_activa: entrada.obra.activa,
      obra_admite_postventa: entrada.obra.admite_postventa,
      ofrecible: true,
      // F-030 (R13): recién añadida hasta el primer blur de su %.
      nueva: true,
    });
    pintarEditor(editor);
    enfocarPct(editor, state.edicion.length - 1);
    programarGuardado();
  };

  input.addEventListener("input", refrescar);
  input.addEventListener("focus", refrescar);
  input.addEventListener("keydown", (ev) => {
    const abierto = !panel.classList.contains("oculto");
    if (ev.key === "ArrowDown" && abierto) {
      ev.preventDefault();
      activa = Math.min(activa + 1, candidatas.length - 1);
      marcarActiva();
    } else if (ev.key === "ArrowUp" && abierto) {
      ev.preventDefault();
      activa = Math.max(activa - 1, 0);
      marcarActiva();
    } else if (ev.key === "Enter") {
      ev.preventDefault();
      if (abierto && activa >= 0) elegir(candidatas[activa]);
    } else if (ev.key === "Escape") {
      if (abierto) {
        panel.classList.add("oculto");
        ev.stopPropagation();
      } else {
        cerrarEditor();
      }
    }
  });
  input.addEventListener("blur", () => {
    setTimeout(() => panel.classList.add("oculto"), 150);
  });
}

function enfocarPct(editor, idx) {
  const inputs = editor.querySelectorAll(".pct-input");
  const input = inputs[idx];
  if (input) {
    input.focus();
    input.select();
  }
}

function parsearPct(texto) {
  const n = parseFloat(String(texto).replace(",", "."));
  if (!isFinite(n) || n <= 0) return 0;
  return Math.min(Math.round(n * 100) / 100, 100);
}

// ------------------------------- operaciones en las celdas (F-081)
// La celda de % y la casilla de cantidad admiten operaciones (`30+10`,
// `=100/3`): se evalúan al confirmar y a la API solo llega el resultado. El
// evaluador es propio, sin `eval` ni `Function` (D6): solo lee números,
// `+ - * /`, paréntesis y signo.

// F-081 (R6, D2): decide el camino de la celda; no valida. Un `-` primero es
// el signo de un número llano (`-5`), no una operación.
function esExpresion(texto) {
  if (texto == null) return false;
  const limpio = String(texto).replace(/\s+/g, "");
  return limpio.startsWith("=") || /[+*/()]/.test(limpio) ||
    limpio.indexOf("-", 1) > 0;
}

// F-081 (R1-R4): descenso recursivo sobre una lista de fichas (design §5).
// Nunca lanza: lo mal formado sale como `{ok: false, motivo}`.
function evaluarExpresion(texto) {
  const noValida = { ok: false, motivo: "no válida" };
  const larga = { ok: false, motivo: "demasiado larga" };
  if (texto == null) return noValida;
  const crudo = String(texto);
  if (crudo.length > 100) return larga;          // R4: antes de leerlo
  let s = crudo.trim();
  if (s.startsWith("=")) s = s.slice(1);
  s = s.replace(/\s+/g, "");
  // Fichas: números (coma o punto, un solo separador), operadores y paréntesis.
  const fichas = [];
  let hondo = 0;
  let i = 0;
  while (i < s.length) {
    const c = s[i];
    if ("+-*/()".includes(c)) {
      if (c === "(" && ++hondo > 20) return larga;
      if (c === ")") hondo--;
      fichas.push({ op: c });
      i++;
      continue;
    }
    const m = /^(\d+([.,]\d+)?|[.,]\d+)/.exec(s.slice(i));
    if (!m) return noValida;                     // carácter no admitido
    i += m[0].length;
    if (i < s.length && /[\d.,]/.test(s[i])) return noValida;  // `1.234,5`
    fichas.push({ num: Number(m[0].replace(",", ".")) });
  }
  const MAL = {};
  const DIV0 = {};
  let pos = 0;
  const ve = (...ops) => pos < fichas.length && ops.includes(fichas[pos].op);
  const factor = () => {
    const f = fichas[pos++];
    if (!f) throw MAL;
    if (f.num !== undefined) return f.num;
    if (f.op === "+") return factor();
    if (f.op === "-") return -factor();
    if (f.op === "(") {
      const v = expr();
      if (!ve(")")) throw MAL;
      pos++;
      return v;
    }
    throw MAL;
  };
  const term = () => {
    let v = factor();
    while (ve("*", "/")) {
      const op = fichas[pos++].op;
      const d = factor();
      if (op === "/" && d === 0) throw DIV0;
      v = op === "*" ? v * d : v / d;
    }
    return v;
  };
  const expr = () => {
    let v = term();
    while (ve("+", "-")) {
      const op = fichas[pos++].op;
      const d = term();
      v = op === "+" ? v + d : v - d;
    }
    return v;
  };
  try {
    const valor = expr();
    if (pos !== fichas.length || !Number.isFinite(valor)) return noValida;
    return { ok: true, valor };
  } catch (e) {
    return e === DIV0 ? { ok: false, motivo: "división por cero" } : noValida;
  }
}

// F-081 (R15, D5): dos decimales, mitad hacia arriba sobre la escritura
// decimal (desplazando el exponente en la cadena, no `n * 100`, que daría
// 1,005 ⇒ 1) y el signo aparte.
function redondear2(n) {
  if (!Number.isFinite(n) || Math.abs(n) < 1e-6) return 0;
  if (Math.abs(n) >= 1e15) return n;
  const r = Number(Math.round(Number(Math.abs(n) + "e2")) + "e-2");
  return r === 0 ? 0 : (n < 0 ? -r : r);
}

// F-081: el número con coma decimal, como el resto de la celda.
function textoNumero(n) {
  return String(n).replace(".", ",");
}

// F-081 (R8-R10, R13, R14): evalúa, redondea y, en el % (`rango` "pct"),
// exige (0, 100] (D4); la cantidad no mira el rango, lo valida la API. Pura:
// los `chip*` hacen el DOM con lo que devuelve.
function confirmarExpresion(texto, rango) {
  const r = evaluarExpresion(texto);
  if (!r.ok) {
    return { ok: false,
             mensaje: `Operación no válida: «${String(texto).trim()}» (${r.motivo})` };
  }
  const valor = redondear2(r.valor);
  if (rango === "pct" && (valor <= 0 || valor > 100)) {
    return { ok: false, mensaje:
      `La operación da ${textoNumero(valor)}: el % tiene que estar entre 0 y 100` };
  }
  return { ok: true, valor };
}

function totalEdicion() {
  const suma = state.edicion.reduce(
    (acc, l) => acc + (l.porcentaje > 0 ? l.porcentaje : 0), 0
  );
  const redondeada = Math.round(suma * 100) / 100;
  let estado = "SIN_CARGA";
  if (state.edicion.length) {
    if (Math.abs(redondeada - 100) <= 0.005) estado = "OK";
    else estado = redondeada < 100 ? "FALTA" : "EXCESO";
  }
  return { suma: redondeada, estado };
}

function restanteSin(lineaExcluida) {
  const suma = state.edicion.reduce((acc, l) => {
    if (l === lineaExcluida) return acc;
    return acc + (l.porcentaje > 0 ? l.porcentaje : 0);
  }, 0);
  return Math.max(Math.round((100 - suma) * 100) / 100, 0);
}

function refrescarTotalVivo(editor) {
  const badge = editor.querySelector(".total-vivo");
  if (!badge) return;
  const { suma, estado } = totalEdicion();
  const nuevo = badgeTotal(suma, estado);
  nuevo.classList.add("total-vivo");
  badge.replaceWith(nuevo);
}

// ------------------------------------- incidencias en la celda (F-030)
// Panel de incidencias de la celda del % (F-030, R8, R10): el `.sugerencias`
// de F-042, colgado de <body> y colocado con `colocarSugerencias`. Se
// encadena a `desmontarSugerencias`, así que `retirarSugerencias` (repintar
// la tabla o el editor) lo quita con el de obra: uno solo a la vez. Filtra y
// ordena el catálogo de la API con la búsqueda predictiva de F-061 (ver
// `categoria`). `alElegir(tipo)` recibe la incidencia elegida.
function montarDesplegableIncidencias(input, alElegir) {
  const panel = document.createElement("div");
  panel.className = "sugerencias incidencias";
  let candidatas = [];
  let activa = -1;
  let vivo = false;
  let anterior = null;
  let desmontar = null;

  const recolocar = (ev) => {
    if (ev && ev.type === "scroll" && panel.contains(ev.target)) return;
    colocarSugerencias(input, panel);
  };
  const quitar = () => {
    vivo = false;
    window.removeEventListener("scroll", recolocar, true);
    window.removeEventListener("resize", recolocar);
    panel.remove();
  };
  const montar = () => {
    vivo = true;
    document.body.appendChild(panel);
    window.addEventListener("scroll", recolocar, true);
    window.addEventListener("resize", recolocar);
    anterior = desmontarSugerencias;
    desmontar = () => {
      quitar();
      if (anterior) anterior();
    };
    desmontarSugerencias = desmontar;
  };
  const marcarActiva = () => {
    Array.from(panel.children).forEach((el, i) => {
      el.classList.toggle("activa", i === activa);
      if (i !== activa) return;
      if (el.offsetTop < panel.scrollTop) {
        panel.scrollTop = el.offsetTop;
      } else if (el.offsetTop + el.offsetHeight > panel.scrollTop + panel.clientHeight) {
        panel.scrollTop = el.offsetTop + el.offsetHeight - panel.clientHeight;
      }
    });
  };

  // F-061: búsqueda predictiva. Cada palabra tecleada es el comienzo de
  // alguna palabra de la letra, el código, el nombre o las palabras extra
  // (las de `config.yaml` que manda la API), en cualquier orden y sin tildes
  // ni mayúsculas. Solo filtra y ordena lo que se ofrece: no decide nada que
  // se registre. Palabras: lo que hay entre lo que no sea letra o dígito.
  const trocear = (texto) =>
    normalizar(texto).split(/[^\p{L}\p{N}]+/u).filter(Boolean);
  const empiezaAlguna = (w, palabras) => palabras.some((p) => p.startsWith(w));
  // Distancia de edición que cuenta como UNA el intercambio de dos letras
  // contiguas (Damerau restringida, OSA): «enfremedad» está a 1 de
  // «enfermedad».
  const distancia = (a, b) => {
    const d = Array.from({ length: a.length + 1 }, (_, i) => [i]);
    for (let j = 1; j <= b.length; j++) d[0][j] = j;
    for (let i = 1; i <= a.length; i++) {
      for (let j = 1; j <= b.length; j++) {
        const coste = a[i - 1] === b[j - 1] ? 0 : 1;
        d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + coste);
        if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) {
          d[i][j] = Math.min(d[i][j], d[i - 2][j - 2] + 1);
        }
      }
    }
    return d[a.length][b.length];
  };
  // Una errata en una palabra tecleada de 4 o más letras: el comienzo de
  // alguna palabra (de una letra menos a una más) está a distancia 1.
  const casiEmpieza = (w, palabras) => w.length >= 4 && palabras.some((p) => {
    for (let n = w.length - 1; n <= Math.min(p.length, w.length + 1); n++) {
      if (distancia(w, p.slice(0, n)) <= 1) return true;
    }
    return false;
  });
  // Categoría con la que casa `t` (menor = antes) o null si no casa:
  // 0 letra exacta; 1 código o letra que empieza; 2 nombre que empieza;
  // 3 palabras del nombre; 4 palabras de letra, código, nombre o extra;
  // 5 subcadena de «letra nombre», lo de F-030, para que nada de lo que
  // encontraba deje de encontrarse; 6 con una errata por palabra.
  const categoria = (t, q, tecleadas) => {
    const letra = trocear(t.letra);
    const codigo = trocear(t.codigo || "");
    const nombre = trocear(t.nombre);
    const todas = [...letra, ...codigo, ...nombre,
                   ...(t.palabras || []).flatMap(trocear)];
    const junto = tecleadas.join(" ");
    if (junto && letra.join(" ") === junto) return 0;
    if (junto && (codigo.join(" ").startsWith(junto) || letra.join(" ").startsWith(junto))) return 1;
    if (junto && nombre.join(" ").startsWith(junto)) return 2;
    if (junto && tecleadas.every((w) => empiezaAlguna(w, nombre))) return 3;
    if (junto && tecleadas.every((w) => empiezaAlguna(w, todas))) return 4;
    if (normalizar(t.letra + " " + t.nombre).includes(q)) return 5;
    if (junto && tecleadas.every((w) => empiezaAlguna(w, todas) || casiEmpieza(w, todas))) return 6;
    return null;
  };
  // Empate dentro de una categoría: `orden_busqueda` (la posición en
  // `config.yaml`) de menor a mayor; las que no tienen, detrás, en el orden
  // del catálogo.
  const peso = (t) => (Number.isInteger(t.orden_busqueda) ? t.orden_busqueda : Infinity);

  const refrescar = (texto) => {
    if (!vivo) montar();
    const tecleado = texto.trim();
    const q = normalizar(tecleado);
    const tecleadas = trocear(tecleado);
    candidatas = state.tiposIncidencia
      .map((t, i) => ({ t, i, c: categoria(t, q, tecleadas) }))
      .filter((x) => x.c !== null)
      .sort((a, b) => a.c - b.c || peso(a.t) - peso(b.t) || a.i - b.i)
      .map((x) => x.t);
    activa = candidatas.length ? 0 : -1;
    panel.innerHTML = "";
    candidatas.forEach((t, i) => {
      const fila = document.createElement("div");
      fila.className = "sugerencia inc" + (i === activa ? " activa" : "");
      fila.innerHTML =
        `<span class="cod">${escapeHtml(t.letra)}</span>` +
        `<span class="desc">${escapeHtml(t.nombre)}</span>`;
      fila.addEventListener("mousedown", (ev) => {
        ev.preventDefault();
        alElegir(t);
      });
      panel.appendChild(fila);
    });
    if (!candidatas.length) {
      const fila = document.createElement("div");
      fila.className = "sugerencia vacia";
      fila.innerHTML = `Ninguna incidencia con «${escapeHtml(tecleado)}»`;
      panel.appendChild(fila);
    }
    colocarSugerencias(input, panel);
  };

  return {
    refrescar,
    mover(delta) {
      if (activa < 0) return;
      activa = Math.max(0, Math.min(activa + delta, candidatas.length - 1));
      marcarActiva();
    },
    hayActiva: () => activa >= 0,
    elegirActiva() {
      if (activa >= 0) alElegir(candidatas[activa]);
    },
    cerrar() {
      if (desmontarSugerencias === desmontar) desmontarSugerencias = anterior;
      quitar();
    },
  };
}

// Foco en el «del» de la incidencia `idx` del editor (F-030, R14).
function enfocarDiaIncidencia(editor, idx) {
  const input = editor.querySelectorAll(".inc-desde")[idx];
  if (input) {
    input.focus();
    input.select();
  }
}

// ------------------------------------------- selector de partida (F-050)
// Desplegable con buscador y botones Todas · CD · CI · CP (R25-R27). Lo usan
// la columna Partida y el modal de registro (R29). El front no decide nada:
// pinta lo que sirve la API (catálogo, mayor, propuesta, botón inicial) y
// guarda lo que se elige con `PUT …/partida`.
function clavePartidas(trabajadorIde, obraIde, esPostventa) {
  return [state.anio, state.mes, state.empresa, trabajadorIde, obraIde,
    esPostventa].join("|");
}

function cerrarSelectorPartida() {
  if (selector.cerrar) selector.cerrar();
  selector.cerrar = null;
  selector.abierto = null;
}

// `ancla`: el elemento junto al que sale el panel; `despues`: lo que se hace
// tras guardar (el modal repite su análisis de la obra de la línea).
// M2, punto 3: el panel sale AL INSTANTE con «Cargando partidas…»; otro
// clic en la misma línea con su panel abierto (cargando o no) no abre otro,
// y solo pinta la respuesta del último pedido (la de un panel ya cerrado o
// sustituido se descarta, también su error).
// F-044 (R8): un ancla con `data-vinculado` (la celda de una subfila o su
// botón del modal) abre el selector de ESA subfila: su propia clave, la
// consulta con `vinculado_ide` y el `PUT` con él.
async function abrirSelectorPartida(trabajadorIde, obraIde, esPostventa, ancla, despues) {
  const vinculadoIde = (ancla.dataset && ancla.dataset.vinculado) || null;
  const clave = clavePartidas(trabajadorIde, obraIde, esPostventa) +
    (vinculadoIde ? `|v${vinculadoIde}` : "");
  if (selector.abierto === clave) return;
  const rect = ancla.getBoundingClientRect();
  const llenar = montarSelectorPartida({
    trabajadorIde, obraIde, esPostventa, ancla, rect, despues, clave, vinculadoIde,
  });
  const vivo = selector.cerrar;
  selector.abierto = clave;
  if (state.editandoIde === trabajadorIde) await guardarAhora();
  let resp = selector.cache.get(clave);
  if (!resp) {
    try {
      resp = await api(`/periodos/${state.anio}/${state.mes}/trabajadores/${trabajadorIde}/partidas?obra_ide=${obraIde}&es_postventa=${esPostventa}` +
        (vinculadoIde ? `&vinculado_ide=${vinculadoIde}` : ""));
    } catch (err) {
      if (selector.cerrar !== vivo) return;
      cerrarSelectorPartida();
      toast(err.message, true);
      return;
    }
    selector.cache.set(clave, resp);
  }
  if (selector.cerrar !== vivo) return;
  llenar(resp);
}

// Monta el panel vacío («Cargando partidas…») junto a su ancla y devuelve
// `llenar(resp)`, que pone en ESE panel el buscador, los botones y la lista.
function montarSelectorPartida(ctx) {
  cerrarSelectorPartida();
  const panel = document.createElement("div");
  panel.className = "panel-partida";
  panel.innerHTML = '<div class="vacio">Cargando partidas…</div>';
  document.body.appendChild(panel);

  // Junto a su ancla, como el panel de F-042; si el ancla se ha rehecho
  // (guardado del editor), donde estaba al abrir.
  // T15d, punto 2: se mide el alto NATURAL (sin el tope de la vez anterior:
  // con el de «Cargando…» se quedaba en 34 px) y nunca menos de ALTO_UTIL
  // (buscador, botones Todas · CD · CI · CP y unas cinco filas).
  const ALTO_UTIL = 240;
  // T15e (review 5): sin `max-height` la lista no desborda y el navegador
  // pone su `scrollTop` a 0 al medir: se guarda antes y se repone después
  // (si no, ↓ más allá de lo visible y la rueda la devolvían arriba). Y el
  // `scroll` de la propia lista (la rueda) no mueve el panel.
  const recolocar = (ev) => {
    if (ev && ev.type === "scroll" && panel.contains(ev.target)) return;
    const lista = panel.querySelector(".lista-partidas");
    const desplazada = lista ? lista.scrollTop : 0;
    panel.style.maxHeight = "";
    const pos = posicionSugerencias(
      ctx.ancla.isConnected ? ctx.ancla.getBoundingClientRect() : ctx.rect,
      panel.offsetHeight, {
        alto: document.documentElement.clientHeight,
        ancho: document.documentElement.clientWidth,
      }, ALTO_UTIL);
    panel.style.top = `${pos.top}px`;
    panel.style.left = `${pos.left}px`;
    panel.style.width = `${pos.ancho}px`;
    panel.style.maxHeight = `${pos.altoMax}px`;
    if (lista) lista.scrollTop = desplazada;
  };
  // El clic en su propia ancla no lo cierra (es el segundo clic, punto 3).
  const fuera = (ev) => {
    if (!panel.contains(ev.target) && !ctx.ancla.contains(ev.target)) cerrarSelectorPartida();
  };
  document.addEventListener("mousedown", fuera, true);
  window.addEventListener("scroll", recolocar, true);
  window.addEventListener("resize", recolocar);
  selector.cerrar = () => {
    document.removeEventListener("mousedown", fuera, true);
    window.removeEventListener("scroll", recolocar, true);
    window.removeEventListener("resize", recolocar);
    panel.remove();
  };
  recolocar();

  // Con la respuesta de la API: el buscador, los botones y la lista, en
  // ESE panel.
  return (resp) => {
    panel.innerHTML =
      '<input class="buscar-partida" autocomplete="off" ' +
      'placeholder="Buscar partida (código o descripción)…">' +
      `<div class="mayores">${["", "CD", "CI", "CP"].map((m) =>
        `<button type="button" data-mayor="${m}">${m || "Todas"}</button>`).join("")}</div>` +
      '<div class="lista-partidas"></div>';
    const input = panel.querySelector(".buscar-partida");
    const lista = panel.querySelector(".lista-partidas");
    const base = {
      partidas: ctx.esPostventa ? resp.partidas_postventa : resp.partidas,
      propuesta: resp.propuesta,
    };
    let mayor = resp.ambito || null;
    let opciones = [];
    let activa = 0;

    const elegir = async (op) => {
      if (!op) return;
      const partida = op.automatica ? null : { ide: op.ide, cod: op.cod, res: op.res };
      cerrarSelectorPartida();
      try {
        const datos = await api(
          `/periodos/${state.anio}/${state.mes}/trabajadores/${ctx.trabajadorIde}/partida`,
          ctx.vinculadoIde
            ? { method: "PUT", body: JSON.stringify({ obra_ide: ctx.obraIde,
              es_postventa: ctx.esPostventa, vinculado_ide: Number(ctx.vinculadoIde),
              partida }) }
            : { method: "PUT", body: JSON.stringify({ obra_ide: ctx.obraIde,
              es_postventa: ctx.esPostventa, partida }) });
        selector.cache.delete(ctx.clave);
        // F-044 (R9): la propuesta de sus subfilas sale de la partida de la
        // línea: sus selectores se vuelven a pedir.
        selector.cache.forEach((_, k) => {
          if (k.startsWith(`${ctx.clave}|v`)) selector.cache.delete(k);
        });
        aplicarFila(datos);
        if (ctx.despues) ctx.despues(ctx.obraIde);
      } catch (err) {
        toast(err.message, true);
      }
    };
    const pintar = () => {
      panel.querySelectorAll(".mayores button").forEach((b) =>
        b.classList.toggle("on", (b.dataset.mayor || null) === mayor));
      opciones = listaSelector(base, input.value, mayor).concat([{ automatica: true }]);
      activa = Math.min(activa, opciones.length - 1);
      lista.innerHTML = opciones.length === 1
        ? '<div class="vacio">Sin partidas con ese filtro</div>' : "";
      opciones.forEach((op, i) => {
        const fila = document.createElement("div");
        fila.className = "opcion" + (i === activa ? " activa" : "") +
          (op.propuesta ? " propuesta" : "") + (op.automatica ? " automatica" : "");
        // F-074 (R21, D5): la opción sin elegida dice qué queda; sigue
        // borrando la elegida.
        fila.innerHTML = op.automatica
          ? `<span class="desc">${resp.propuesta
            ? "sin elegir · usar la propuesta"
            : "sin elegir · no encuentra partida"}</span>`
          : `<span class="cod">${escapeHtml(op.cod || "")}</span>` +
            `<span class="desc">${escapeHtml(op.res || "")}</span>` +
            (op.propuesta
              ? `<span class="origen">propuesta · ${escapeHtml(rotuloOrigen(resp.propuesta.metodo, resp.propuesta.origen))}</span>`
              : "");
        fila.addEventListener("mousedown", (ev) => {
          ev.preventDefault();
          elegir(op);
        });
        lista.appendChild(fila);
      });
      const viva = lista.querySelector(".opcion.activa");
      if (viva) viva.scrollIntoView({ block: "nearest" });
      recolocar();
    };

    panel.querySelectorAll(".mayores button").forEach((b) => {
      b.addEventListener("mousedown", (ev) => {
        ev.preventDefault();
        mayor = b.dataset.mayor || null;
        activa = 0;
        pintar();
      });
    });
    input.addEventListener("input", () => { activa = 0; pintar(); });
    // Sus teclas no llegan a `teclas` ni al modal: Esc cierra solo el panel.
    input.addEventListener("keydown", (ev) => {
      ev.stopPropagation();
      if (ev.key === "ArrowDown") {
        ev.preventDefault();
        activa = Math.min(activa + 1, opciones.length - 1);
        pintar();
      } else if (ev.key === "ArrowUp") {
        ev.preventDefault();
        activa = Math.max(activa - 1, 0);
        pintar();
      } else if (ev.key === "Enter") {
        ev.preventDefault();
        elegir(opciones[activa]);
      } else if (ev.key === "Escape") {
        ev.preventDefault();
        cerrarSelectorPartida();
      }
    });
    pintar();
    input.focus();
  };
}

// ---------------------------------------------------------------- guardado
function programarGuardado() {
  state.guardadoPendiente = true;
  marcarGuardando("●");
  clearTimeout(state.timerGuardado);
  state.timerGuardado = setTimeout(guardarAhora, 700);
}

function marcarGuardando(simbolo) {
  const el = document.querySelector(".editor .guardando");
  if (el) el.textContent = simbolo;
}

// Lo que se manda en el PUT de asignaciones: las líneas con %.
function cuerpoLineas(edicion) {
  return edicion
    .filter((l) => l.porcentaje > 0)
    .map((l) => ({
      obra_ide: l.obra_ide,
      es_postventa: l.es_postventa,
      porcentaje: l.porcentaje,
      // F-069 (R9): el comentario, si la línea lo tiene o se tecleó; sin
      // la clave, la API conserva el guardado.
      ...(l.comentario !== undefined
        ? { comentario: (l.comentario || "").trim() || null } : {}),
    }));
}

// Lo que se manda en el PUT de incidencias (F-030, R17). Anexo R30 (R37):
// con su `id` la de lo guardado; sin él, la nueva.
function cuerpoIncidencias(incidencias) {
  return incidencias.map((i) => ({
    ...(i.id != null ? { id: i.id } : {}),
    obra_ide: i.obra_ide,
    codigo: i.codigo,
    dia_desde: i.dia_desde,
    dia_hasta: i.dia_hasta,
  }));
}

// F-030 (R15): un mismo diferido guarda las líneas y las incidencias. Si las
// incidencias no cambiaron, es lo de hoy: el PUT de asignaciones, siempre.
// Si cambiaron, su PUT; y el de asignaciones solo si las líneas también.
// Lo que la API rechace sale en el aviso de siempre y queda pendiente.
async function guardarAhora() {
  clearTimeout(state.timerGuardado);
  if (!state.guardadoPendiente || state.editandoIde === null) return;
  const ide = state.editandoIde;
  const lineas = cuerpoLineas(state.edicion);
  const enviadas = state.incidenciasEdicion.slice();
  const incidencias = cuerpoIncidencias(enviadas);
  const cambianIncidencias = JSON.stringify(incidencias) !== state.incidenciasGuardadas;
  // F-069 (R12, D18): solo las casillas que cambiaron (o con «Revisado»),
  // con lo que se manda de cada una para darla por guardada si va bien.
  // Sin casillas, lo de hoy: ni se mira.
  const casillas = state.importesEdicion || [];
  const importes = casillas.length > 0 ? cuerpoImportes(casillas) : [];
  const enviadasImp = casillas
    .filter((c) => c.revisado || firmaImporte(c) !== c.guardada)
    .map((c) => [c, firmaImporte(c), !!c.copiado]);
  const cambianImportes = importes.length > 0;
  const cambianLineas = !(cambianIncidencias || cambianImportes) ||
    JSON.stringify(lineas) !== state.lineasGuardadas;
  const ruta = `/periodos/${state.anio}/${state.mes}/trabajadores/${ide}`;
  try {
    let datos = null;
    if (cambianLineas) {
      datos = await api(`${ruta}/asignaciones`,
        { method: "PUT", body: JSON.stringify({ lineas }) });
      state.lineasGuardadas = JSON.stringify(lineas);
    }
    if (cambianIncidencias) {
      datos = await api(`${ruta}/incidencias`,
        { method: "PUT", body: JSON.stringify({ incidencias }) });
      // R37: las nuevas toman su `id` y la foto lo lleva (si no, el
      // siguiente diferido vería un cambio que no hay). Solo si la fila
      // trae incidencias: sin ellas no hay `id` que tomar (y los arneses
      // del guardado de R15 no cargan `idsDeLaRespuesta` y siguen igual).
      const guardadas = datos.trabajador.incidencias;
      if (guardadas) idsDeLaRespuesta(enviadas, guardadas);
      state.incidenciasGuardadas = JSON.stringify(incidencias.map((c, k) =>
        (c.id != null || enviadas[k].id == null ? c : { id: enviadas[k].id, ...c })));
    }
    if (cambianImportes) {
      datos = await api(`${ruta}/importes`,
        { method: "PUT", body: JSON.stringify({ importes }) });
      enviadasImp.forEach(([c, firma, copiado]) => {
        c.guardada = firma;
        c.copiadoGuardado = copiado;
        c.revisado = false;
      });
    }
    state.guardadoPendiente = false;
    aplicarFila(datos);
    marcarGuardando("✓");
  } catch (err) {
    marcarGuardando("!");
    toast("No se pudo guardar: " + err.message, true);
  }
}

// Anexo R30 (R37): tras el PUT, cada incidencia nueva (sin `id`) toma el
// de la respuesta con su obra y su código que aún no tenga ninguna, en orden;
// las quitadas no cuentan. Solo lleva la identidad: qué fila es cuál lo
// decide la api.
function idsDeLaRespuesta(enviadas, guardadas) {
  const usados = new Set(enviadas.map((i) => i.id).filter((id) => id != null));
  enviadas.forEach((i) => {
    if (i.id != null) return;
    const g = guardadas.find((x) => !x.quitada && !usados.has(x.id) &&
      x.obra_ide === i.obra_ide && x.codigo === i.codigo);
    if (!g) return;
    i.id = g.id;
    usados.add(g.id);
  });
}

function aplicarFila(datos) {
  const idx = state.trabajadores.findIndex(
    (t) => t.ide === datos.trabajador.ide
  );
  if (idx >= 0) state.trabajadores[idx] = datos.trabajador;
  state.resumen = datos.resumen;
  // F-055 (R36, D9): la escritura encoló sus pendientes; sin recargar.
  marcarPropuestas(datos.propuestas_en_curso);
  renderCabecera();
  if (state.editandoIde !== datos.trabajador.ide) {
    renderTabla();
  } else {
    refrescarCeldasFila(datos.trabajador);
  }
}

// Repinta las celdas de una fila SIN tocar el editor abierto (así los
// chips, el total y el botón de Sigrid reflejan lo ya guardado).
// F-050 (R22): rehace TODAS las subfilas del trabajador (pueden ser más o
// menos que antes); el editor, que va detrás, no se toca.
function refrescarCeldasFila(t) {
  const viejas = document.querySelectorAll(
    `#cuerpo tr.fila[data-ide="${t.ide}"]`);
  if (!viejas.length) return;
  viejas[0].before(construirFila(t));
  viejas.forEach((tr) => tr.remove());
  sincronizarAnchoTabla();          // T15f: su Total puede medir otra cosa
}

// ---------------------------------------------------------------- acciones
async function deshacer(ide) {
  try {
    const datos = await api(
      `/periodos/${state.anio}/${state.mes}/trabajadores/${ide}/deshacer`,
      { method: "POST" }
    );
    if (state.editandoIde === ide) {
      cargarEdicion(datos.trabajador);
      state.guardadoPendiente = false;
    }
    aplicarFila(datos);
    renderTabla();
    toast("Deshecho: " + datos.trabajador.nombre);
  } catch (err) {
    toast(err.message, true);
  }
}

// F8: repetir mes anterior del trabajador.
async function copiarTrabajador(ide) {
  if (ide === null) return;
  try {
    const datos = await api(
      `/periodos/${state.anio}/${state.mes}/trabajadores/${ide}/copiar-anterior`,
      { method: "POST" }
    );
    if (!datos.periodo_origen) {
      toast("No hay periodo anterior con datos", true);
      return;
    }
    if (state.editandoIde === ide) {
      cargarEdicion(datos.trabajador);
      state.guardadoPendiente = false;
    }
    aplicarFila(datos);
    renderTabla();
    const extra = datos.lineas_omitidas_obra_inactiva
      ? ` (${datos.lineas_omitidas_obra_inactiva} líneas omitidas por obra inactiva)`
      : "";
    toast(
      `Copiado de ${MESES[datos.periodo_origen.mes - 1]} ` +
      `${datos.periodo_origen.anio}${extra}`
    );
  } catch (err) {
    toast(err.message, true);
  }
}

// F7: copiar las asignaciones de la fila inmediatamente superior.
async function copiarDeArriba(ide) {
  if (ide === null) return;
  const visibles = trabajadoresVisibles();
  const idx = visibles.findIndex((t) => t.ide === ide);
  if (idx <= 0) {
    toast("No hay fila superior de la que copiar", true);
    return;
  }
  const origen = visibles[idx - 1];
  const lineas = origen.lineas
    .filter((l) => l.ofrecible)
    .map((l) => ({
      obra_ide: l.obra_ide,
      es_postventa: l.es_postventa,
      porcentaje: l.porcentaje,
    }));
  if (!lineas.length) {
    toast(`${origen.nombre} no tiene asignaciones que copiar`, true);
    return;
  }
  try {
    const datos = await api(
      `/periodos/${state.anio}/${state.mes}/trabajadores/${ide}/asignaciones`,
      { method: "PUT", body: JSON.stringify({ lineas }) }
    );
    if (state.editandoIde === ide) {
      cargarEdicion(datos.trabajador);
      state.guardadoPendiente = false;
    }
    aplicarFila(datos);
    renderTabla();
    toast(`Copiado de ${origen.nombre}`);
  } catch (err) {
    toast(err.message, true);
  }
}

async function copiarMesAnterior() {
  if (!confirm(
    "Copiar las asignaciones del último periodo con datos a los " +
    "trabajadores sin carga. No se pisa nada ya introducido. ¿Continuar?"
  )) return;
  try {
    const datos = await api(
      `/periodos/${state.anio}/${state.mes}/copiar-anterior`,
      { method: "POST" }
    );
    if (!datos.periodo_origen) {
      toast("No hay periodo anterior con datos", true);
      return;
    }
    toast(
      `Copiados ${datos.trabajadores_copiados} trabajadores desde ` +
      `${MESES[datos.periodo_origen.mes - 1]} ${datos.periodo_origen.anio} · ` +
      `${datos.con_carga_previa} ya tenían carga · ` +
      `${datos.sin_datos_origen} sin datos de origen`
    );
    marcarPropuestas(datos.propuestas_en_curso);    // F-055 (R36, D9)
    await cargarPeriodo(state.anio, state.mes);
  } catch (err) {
    toast(err.message, true);
  }
}

async function sincronizar() {
  const boton = $("#btn-sync");
  boton.disabled = true;
  boton.textContent = "Sincronizando…";
  try {
    const datos = await api("/sync", { method: "POST" });
    toast(
      `Sigrid OK (${datos.duracion_s}s): ${datos.empleados.recibidos} empleados ` +
      `(+${datos.empleados.altas}/-${datos.empleados.desactivados}), ` +
      `${datos.obras.recibidos} obras ` +
      `(+${datos.obras.altas}/-${datos.obras.desactivados})`
    );
    await cargarPeriodo(state.anio, state.mes);
    // F-061: el sync puede traer tipos de incidencia nuevos; el desplegable
    // usa ya el catálogo nuevo. Si falla, avisa y se queda el que había.
    await cargarTiposIncidencia();
    return true;    // F-054 (R1): con éxito, se compara con Sigrid
  } catch (err) {
    toast(err.message, true);
    return false;
  } finally {
    boton.disabled = false;
    boton.textContent = "Sincronizar Sigrid";
  }
}

// ------------------------------------ traer de Sigrid (F-054, parte A)
// Tras un sync con éxito se compara el cuadrante con los partes de Sigrid
// (R1). El front no compara ni decide: pinta lo que manda la API y envía
// las entradas marcadas (R28).
async function sincronizarYTraer() {
  if (await sincronizar()) await traerDeSigrid([]);
}

// `aceptar` vacío = solo comparar (abre la ventana); con entradas, las
// escribe la API, se cierra la ventana y se recarga el periodo.
async function traerDeSigrid(aceptar) {
  let datos;
  try {
    datos = await api(`/periodos/${state.anio}/${state.mes}/traer-sigrid`, {
      method: "POST", body: JSON.stringify({ aceptar }),
    });
  } catch (err) {
    // R2: mes cerrado (409) o sin periodo (404): nada que comparar, no es
    // un error. Al aceptar sí: es un cierre entre medias, no se guardó.
    if (!aceptar.length && [404, 409].includes(err.status)) return;
    toast(`No se pudo comparar con Sigrid: ${err.message}`, true);
    return;
  }
  if (!aceptar.length) { abrirTraerSigrid(datos); return; }
  cerrarModal();
  const rechazadas = datos.rechazadas || [];
  toast(`Traídas de Sigrid: ${datos.aceptadas}` + (rechazadas.length
    ? ` · ${rechazadas.length} sin traer: ` +
      rechazadas.map((r) => r.motivo).join("; ")
    : ""), rechazadas.length > 0);
  marcarPropuestas(datos.propuestas_en_curso);    // F-055 (R26)
  await cargarPeriodo(state.anio, state.mes);
}

function textoEstadoSigrid(estado) {
  const textos = {
    igual: "igual", distinta: "distinta", solo_sigrid: "solo en Sigrid",
    solo_cuadrante: "solo en el cuadrante", no_traducible: "no se puede traer",
  };
  return textos[estado] || estado;
}

// T23 (R39-R42): el modelo de la ventana. Una fila por entrada, en el
// orden de la respuesta (`i`, también su `data-fila`), con los textos que
// se pintan (sobre ellos se filtra y se ordena) y `marcada = false`: la
// `distinta` y la `solo_sigrid` salen desmarcadas (D12, 2026-11-02).
function modeloTraerSigrid(datos) {
  const filas = [];
  (datos.trabajadores || []).forEach((t) => t.entradas.forEach((e) => {
    filas.push({
      t, e, i: filas.length, marcada: false,
      casilla: e.estado === "distinta" || e.estado === "solo_sigrid",
      textos: {
        trabajador: `${t.cod} · ${t.nombre}`,
        obra: `${e.cod} ${e.descripcion}${e.es_postventa ? " (postventa)" : ""}`,
        estado: textoEstadoSigrid(e.estado),
        detalle: [e.parte_cod ? `parte ${e.parte_cod}` : "",
          e.partida_cod ? `partida ${e.partida_cod}` : "", e.motivo || ""]
          .filter(Boolean).join(" · "),
      },
    });
  }));
  // T24 (R44): «No se traen», agrupadas, con su orden y sus filtros.
  const noTraidas = { filas: agruparNoTraidas(datos.no_traidas || []),
    orden: { col: null },
    filtros: { parte: "", obra: "", recurso: "", motivo: "" } };
  return { filas, orden: { col: null },
    filtros: { trabajador: "", obra: "", estado: "", detalle: "" },
    noTraidas };
}

// Pura (T24, R44-R45): una fila por grupo de líneas con igual parte, obra,
// recurso (`recurso_ide`) y motivo, en el orden de la primera; `n`, cuántas.
// El recurso, `cod · nombre` del maestro o, sin él, su `recurso_ide`.
function agruparNoTraidas(noTraidas) {
  const grupos = new Map();
  noTraidas.forEach((n) => {
    const clave = JSON.stringify([n.parte_cod, n.obra_cod, n.recurso_ide,
      n.motivo]);
    const grupo = grupos.get(clave);
    if (grupo) { grupo.n += 1; return; }
    grupos.set(clave, { i: grupos.size, n: 1, textos: {
      parte: n.parte_cod || "—",
      obra: n.obra_cod || "—",
      recurso: n.recurso_cod ? `${n.recurso_cod} · ${n.recurso_nombre}`
        : String(n.recurso_ide),
      motivo: n.motivo,
    } });
  });
  return [...grupos.values()];
}

// Pura (T24, R44 con R40-R41): las filas de «No se traen» que se ven.
// Filtros «contiene» sin distinguir mayúsculas sobre lo pintado; Líneas,
// numérica; `sort` estable sobre una copia: en empate, el de la primera.
function noTraidasVisibles(filas, filtros, orden) {
  const visibles = filas.filter((f) => Object.keys(filtros).every((k) =>
    f.textos[k].toLowerCase().includes(filtros[k].toLowerCase())));
  if (!orden.col) return visibles;
  return visibles.sort((a, b) => {
    const c = orden.col === "lineas" ? a.n - b.n
      : a.textos[orden.col].toLowerCase()
        .localeCompare(b.textos[orden.col].toLowerCase(), "es");
    return orden.asc ? c : -c;
  });
}

// Pura (R40, R41): las filas que se ven. Texto «contiene» sin distinguir
// mayúsculas sobre lo pintado y estado exacto; luego el orden de la
// columna, con la raya al final en los dos sentidos. `sort` es estable: en
// empate, el orden de la respuesta. No cambia `filas` ni ninguna `marcada`.
function filasTraerVisibles(filas, filtros, orden) {
  const contiene = (texto, filtro) =>
    texto.toLowerCase().includes(filtro.toLowerCase());
  const visibles = filas.filter((f) =>
    contiene(f.textos.trabajador, filtros.trabajador) &&
    contiene(f.textos.obra, filtros.obra) &&
    contiene(f.textos.detalle, filtros.detalle) &&
    (!filtros.estado || f.e.estado === filtros.estado));
  if (!orden.col) return visibles;
  const numerica = orden.col === "cuadrante" || orden.col === "sigrid";
  const valor = (f) => (numerica ? f.e[`pct_${orden.col}`] : f.textos[orden.col]);
  const raya = (v) => v === null || v === undefined;
  return visibles.sort((a, b) => {
    const va = valor(a);
    const vb = valor(b);
    if (raya(va) || raya(vb)) return raya(va) - raya(vb);
    const c = numerica ? va - vb
      : va.toLowerCase().localeCompare(vb.toLowerCase(), "es");
    return orden.asc ? c : -c;
  });
}

// Pura (R42): el rótulo del botón de aceptar.
function textoAceptarTraer(n, ocultas) {
  return `Aceptar ${n} marcadas` +
    (ocultas > 0 ? ` (${ocultas} ocultas por el filtro)` : "");
}

function textoBotonTraer(modelo, visibles) {
  const marcadas = modelo.filas.filter((f) => f.marcada);
  return textoAceptarTraer(marcadas.length,
    marcadas.filter((f) => !visibles.includes(f)).length);
}

// R28: casilla solo en `distinta` y `solo_sigrid`, con lo que diga el
// modelo (al abrir, desmarcadas).
function filaEntradaSigrid(f) {
  const casilla = f.casilla
    ? `<input type="checkbox" class="chk-traer" data-fila="${f.i}"` +
      `${f.marcada ? " checked" : ""}>`
    : "";
  const pct = (v) => (v === null || v === undefined ? "—" : fmtPct(v));
  return `<tr><td>${casilla}</td><td>${escapeHtml(f.textos.trabajador)}</td>` +
    `<td>${escapeHtml(f.textos.obra)}</td>` +
    `<td>${escapeHtml(f.textos.estado)}</td>` +
    `<td>${pct(f.e.pct_cuadrante)}</td><td>${pct(f.e.pct_sigrid)}</td>` +
    `<td>${escapeHtml(f.textos.detalle)}</td></tr>`;
}

function cuerpoTraerSigrid(visibles) {
  return visibles.length ? visibles.map(filaEntradaSigrid).join("")
    : '<tr><td colspan="7" class="motivo">Ninguna entrada con estos filtros.</td></tr>';
}

// R40, T24 (R43): títulos ordenables con el marcado de la cabecera
// estándar (`renderCabeceraTabla`): `th-sort` y la flecha en `sort-arrow`,
// ▲ o ▼ solo en la columna ordenada. Sin mover ni redimensionar columnas.
function titulosOrdenables(orden, columnas) {
  return columnas.map(([col, titulo]) =>
    `<th class="th-sort" data-orden="${col}">${titulo}<span class="sort-arrow">` +
    `${col === orden.col ? (orden.asc ? " ▲" : " ▼") : ""}</span></th>`).join("");
}

// La casilla, sin título ni orden.
function titulosTraerSigrid(orden) {
  return "<th></th>" + titulosOrdenables(orden, [["trabajador", "Trabajador"],
    ["obra", "Obra"], ["estado", "Estado"], ["cuadrante", "Cuadrante"],
    ["sigrid", "Sigrid"], ["detalle", "Detalle"]]);
}

function titulosNoTraidas(orden) {
  return titulosOrdenables(orden, [["parte", "Parte"], ["obra", "Obra"],
    ["recurso", "Recurso"], ["lineas", "Líneas"], ["motivo", "Motivo"]]);
}

// T24 (R43): la celda de un filtro de texto; en la última columna, con
// «Limpiar» (`limpiar`, el `id` del botón).
function celdaFiltroTraer(clave, limpiar) {
  return `<th><div class="filtro-celda"><input class="col-filter" type="text" ` +
    `data-filtro="${clave}" placeholder="Contiene…">` +
    (limpiar ? `<button type="button" class="filter-clear" id="${limpiar}">` +
      "Limpiar</button>" : "") + "</div></th>";
}

function filaNoTraida(f) {
  return `<tr><td>${escapeHtml(f.textos.parte)}</td>` +
    `<td>${escapeHtml(f.textos.obra)}</td>` +
    `<td>${escapeHtml(f.textos.recurso)}</td>` +
    `<td>${f.n > 1 ? `×${f.n}` : ""}</td>` +
    `<td>${escapeHtml(f.textos.motivo)}</td></tr>`;
}

function cuerpoNoTraidas(visibles) {
  return visibles.length ? visibles.map(filaNoTraida).join("")
    : '<tr><td colspan="5" class="motivo">Ninguna línea con estos filtros.</td></tr>';
}

// T24 (R43): las escuchas de la cabecera de una tabla de la ventana (`id`
// `<tabla>-titulos`, `-filtros` y `-limpiar`) sobre su parte del modelo
// (`orden`, `filtros`). El clic en la flecha ordena por su `th`; Escape en
// un filtro de texto lo vacía (la ventana sigue abierta); «Limpiar» vacía
// los filtros y los campos de esa tabla, sin tocar orden ni casillas, y
// sin repintar la cabecera.
function enlazarCabeceraTraer(tabla, parte, repintar) {
  $(`#${tabla}-titulos`).addEventListener("click", (ev) => {
    const th = ev.target.closest("[data-orden]");
    if (!th) return;
    const col = th.dataset.orden;
    parte.orden = { col, asc: parte.orden.col !== col || !parte.orden.asc };
    repintar();
  });
  const filtros = $(`#${tabla}-filtros`);
  filtros.addEventListener("input", (ev) => {
    parte.filtros[ev.target.dataset.filtro] = ev.target.value;
    repintar();
  });
  filtros.addEventListener("keydown", (ev) => {
    if (ev.key !== "Escape" || ev.target.tagName !== "INPUT") return;
    ev.target.value = "";
    parte.filtros[ev.target.dataset.filtro] = "";
    repintar();
  });
  $(`#${tabla}-limpiar`).addEventListener("click", () => {
    Object.keys(parte.filtros).forEach((k) => { parte.filtros[k] = ""; });
    filtros.querySelectorAll(".col-filter").forEach((c) => { c.value = ""; });
    repintar();
  });
}

function pintarTraerSigrid(datos, modelo) {
  const resumen = [
    `${datos.lineas_leidas} líneas leídas en los partes`,
    `${datos.excluidas_pruebas} de la obra de pruebas`,
    `${datos.de_vinculados} de recursos vinculados`,
    `${datos.fuera_maestro} de recursos fuera del maestro`,
  ].join(" · ");
  let html = `<h2>Porcentajes en Sigrid · ${String(state.mes).padStart(2, "0")}/${state.anio}</h2>` +
    `<p>${escapeHtml(resumen)}</p>`;
  [datos.motivo_postventa, datos.motivo_var].filter(Boolean).forEach((m) => {
    html += `<p class="aviso">${escapeHtml(m)}</p>`;
  });
  if (!(datos.trabajadores || []).length) {
    html += "<p>Ningún trabajador del cuadrante tiene porcentajes en Sigrid este mes.</p>";
  }
  const casillas = modelo.filas.some((f) => f.casilla);
  if (casillas) {
    html += `<div class="acciones-traer">` +
      `<button class="btn secondary" id="btn-traer-desmarcar">Desmarcar todas</button>` +
      `<button class="btn secondary" id="btn-traer-marcar">Marcar las visibles</button></div>`;
  }
  // T27 (R48): las tablas y «No se traen» van en la zona que se desplaza,
  // entre los botones y el pie (los dos, fuera y quietos); la zona se pinta
  // siempre, vacía si no hay tablas. Hija directa de `.modal` (styles.css).
  html += `<div class="zona-traer" id="traer-zona">`;
  if (modelo.filas.length) {
    // R39-R43: una sola tabla con la cabecera estándar: títulos ordenables
    // y, debajo, los filtros, con «Limpiar» en la última columna. El
    // `<select` de Estado vive aquí (F-050 R29, acotado por T23).
    const estados = ["distinta", "solo_sigrid", "igual", "solo_cuadrante",
      "no_traducible"];
    html += `<table class="tabla-reg filterable"><thead>` +
      `<tr id="traer-titulos">${titulosTraerSigrid(modelo.orden)}</tr>` +
      `<tr id="traer-filtros" class="filter-row"><th></th>` +
      `${celdaFiltroTraer("trabajador")}${celdaFiltroTraer("obra")}` +
      `<th><div class="filtro-celda"><select class="col-filter" data-filtro="estado">` +
      `<option value="">Todos</option>` +
      estados.map((s) => `<option value="${s}">${escapeHtml(textoEstadoSigrid(s))}</option>`).join("") +
      `</select></div></th><th></th><th></th>` +
      `${celdaFiltroTraer("detalle", "traer-limpiar")}</tr></thead>` +
      `<tbody id="traer-cuerpo">${cuerpoTraerSigrid(modelo.filas)}</tbody></table>`;
  }
  // T24 (R44): «No se traen (N)», N = filas; tabla sin casillas.
  const nt = modelo.noTraidas;
  if (nt.filas.length) {
    html += `<h3>No se traen (${nt.filas.length})</h3>` +
      `<table class="tabla-reg filterable"><thead>` +
      `<tr id="no-traidas-titulos">${titulosNoTraidas(nt.orden)}</tr>` +
      `<tr id="no-traidas-filtros" class="filter-row">` +
      `${celdaFiltroTraer("parte")}${celdaFiltroTraer("obra")}` +
      `${celdaFiltroTraer("recurso")}<th></th>` +
      `${celdaFiltroTraer("motivo", "no-traidas-limpiar")}</tr></thead>` +
      `<tbody id="no-traidas-cuerpo">${cuerpoNoTraidas(nt.filas)}</tbody></table>`;
  }
  html += "</div>" + `<div class="pie-modal">` +
    `<button class="btn secondary" id="btn-traer-cerrar">Cerrar</button>` +
    (casillas ? `<button class="btn primary" id="btn-traer-aceptar">` +
      `${textoBotonTraer(modelo, modelo.filas)}</button>` : "") +
    "</div>";
  return html;
}

// Lee el modelo, no el DOM: la marcada oculta por el filtro no se pinta y
// también se manda (R28). El cuerpo, el de hoy.
function aceptadasMarcadas(modelo) {
  return modelo.filas.filter((f) => f.marcada).map((f) => ({
    trabajador_ide: f.t.trabajador_ide,
    obra_ide: f.e.obra_ide,
    es_postventa: f.e.es_postventa,
  }));
}

// Sin pulsar «Aceptar N marcadas» no se manda nada (R21, R28). Ordenar y
// filtrar repintan solo los títulos, el `<tbody>` y el botón (los filtros
// no se repintan: no pierden el foco); la casilla cambia su `marcada`.
// T24: «No se traen» tiene su propio orden y sus filtros (`noTraidas`).
function abrirTraerSigrid(datos) {
  const modelo = modeloTraerSigrid(datos);
  abrirModal(pintarTraerSigrid(datos, modelo));
  const aceptar = $("#btn-traer-aceptar");
  const visibles = () =>
    filasTraerVisibles(modelo.filas, modelo.filtros, modelo.orden);
  const repintarBoton = (v) => {
    if (aceptar) aceptar.textContent = textoBotonTraer(modelo, v);
  };
  const repintar = () => {
    const v = visibles();
    $("#traer-titulos").innerHTML = titulosTraerSigrid(modelo.orden);
    $("#traer-cuerpo").innerHTML = cuerpoTraerSigrid(v);
    repintarBoton(v);
  };
  const nt = modelo.noTraidas;
  if (nt.filas.length) {
    enlazarCabeceraTraer("no-traidas", nt, () => {
      $("#no-traidas-titulos").innerHTML = titulosNoTraidas(nt.orden);
      $("#no-traidas-cuerpo").innerHTML =
        cuerpoNoTraidas(noTraidasVisibles(nt.filas, nt.filtros, nt.orden));
    });
  }
  if (modelo.filas.length) {
    enlazarCabeceraTraer("traer", modelo, repintar);
    $("#traer-cuerpo").addEventListener("change", (ev) => {
      modelo.filas[Number(ev.target.dataset.fila)].marcada = ev.target.checked;
      repintarBoton(visibles());
    });
  }
  if (aceptar) {
    aceptar.addEventListener("click", () => {
      const marcadas = aceptadasMarcadas(modelo);
      if (!marcadas.length) {
        toast("No hay ninguna entrada marcada", true);
        return undefined;
      }
      return traerDeSigrid(marcadas);
    });
    $("#btn-traer-desmarcar").addEventListener("click", () => {
      modelo.filas.forEach((f) => { f.marcada = false; });
      repintar();
    });
    $("#btn-traer-marcar").addEventListener("click", () => {
      visibles().forEach((f) => { if (f.casilla) f.marcada = true; });
      repintar();
    });
  }
  $("#btn-traer-cerrar").addEventListener("click", cerrarModal);
}

async function cambiarEstadoPeriodo(accion) {
  try {
    await api(`/periodos/${state.anio}/${state.mes}/${accion}`, {
      method: "POST",
    });
    await cargarPeriodo(state.anio, state.mes);
    toast(accion === "cerrar" ? "Periodo cerrado" : "Periodo reabierto");
  } catch (err) {
    toast(err.message, true);
  }
}

// ---------------------------------------------------------------- eventos
function enlazarEventos() {
  $("#btn-mes-prev").addEventListener("click", () => moverMes(-1));
  $("#btn-mes-next").addEventListener("click", () => moverMes(1));
  // F-054 (R1): tras un sync con éxito, se compara con Sigrid. La flecha
  // resuelve la función al pulsar (los arneses de `enlazarEventos` no la
  // cargan).
  $("#btn-sync").addEventListener("click", () => sincronizarYTraer());
  $("#btn-copiar-mes").addEventListener("click", copiarMesAnterior);
  $("#btn-completar").addEventListener("click", abrirCompletar);
  $("#btn-export").addEventListener("click", () => {
    window.location.href =
      "/api/v1" + conEmpresa(`/periodos/${state.anio}/${state.mes}/export.xlsx`);
  });
  $("#selector-empresa").addEventListener("change", (ev) =>
    cambiarEmpresa(ev.target.value));
  $("#btn-cerrar").addEventListener("click", () => {
    if (confirm("¿Cerrar el periodo? Quedará en solo lectura.")) {
      cambiarEstadoPeriodo("cerrar");
    }
  });
  $("#btn-reabrir").addEventListener("click", () =>
    cambiarEstadoPeriodo("reabrir")
  );

  $("#buscador").addEventListener("input", (ev) => {
    state.filtroTexto = ev.target.value;
    renderTabla();
  });
  $("#buscador").addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") ev.target.blur();
    if (ev.key === "ArrowDown") {
      ev.preventDefault();
      ev.target.blur();
      moverSeleccion(0);
    }
  });
  const chkPendientes = $("#solo-pendientes");
  // Los navegadores restauran el estado del checkbox al recargar sin
  // disparar "change": se sincroniza con el estado real de la app.
  chkPendientes.checked = state.soloPendientes;
  chkPendientes.addEventListener("change", () => {
    state.soloPendientes = chkPendientes.checked;
    renderTabla();
  });

  document.addEventListener("keydown", teclas);
  // F-050 T15e: al salir de la tabla no queda ningún bloque sombreado (el
  // repintado bajo el ratón quizá no reciba nunca su `mouseleave`).
  $("#cuerpo").addEventListener("mouseleave", () => {
    state.resaltadas.forEach((x) => x.classList.remove("resaltada"));
    state.ratonIde = null;
    state.resaltadas = [];
  });
  // F-050 (M2, punto 1): la tabla se reajusta si cambia el sitio de su panel
  // (ventana, barra de scroll vertical que aparece al cargar el mes).
  new ResizeObserver(() => sincronizarAnchoTabla()).observe($("#tabla").parentElement);
  // F-070 (R7): y su cabecera se vuelve a medir al cambiar de alto
  // (primera pintura, repintado, filtros que pasan a otra línea).
  new ResizeObserver(() => medirCabeceraTabla()).observe($("#cabecera-tabla"));
  window.addEventListener("beforeunload", () => {
    if (state.guardadoPendiente) guardarAhora();
  });
}

async function moverMes(delta) {
  await cerrarEditor();
  let mes = state.mes + delta;
  let anio = state.anio;
  if (mes < 1) { mes = 12; anio -= 1; }
  if (mes > 12) { mes = 1; anio += 1; }
  state.seleccionIde = null;
  state.filtroEstado = null;
  state.filtroIncidencia = null;   // F-063: otro mes, otros tipos
  fijarSeleccion([]);
  await cargarPeriodo(anio, mes);
}

function teclas(ev) {
  const abierto = state.periodoEstado === "ABIERTO";
  const objetivo = state.editandoIde !== null
    ? state.editandoIde
    : state.seleccionIde;

  // F7 / F8 funcionan siempre (también dentro de inputs del editor).
  if (ev.key === "F7" && abierto && objetivo !== null) {
    ev.preventDefault();
    copiarDeArriba(objetivo);
    return;
  }
  if (ev.key === "F8" && abierto && objetivo !== null) {
    ev.preventDefault();
    copiarTrabajador(objetivo);
    return;
  }

  const enInput = ["INPUT", "TEXTAREA", "SELECT"].includes(
    document.activeElement.tagName
  );

  if (state.editandoIde !== null) {
    if (ev.key === "Escape" && !enInput) cerrarEditor();
    if (ev.key === "z" && (ev.ctrlKey || ev.metaKey)) {
      ev.preventDefault();
      deshacer(state.editandoIde);
    }
    return;
  }
  if (enInput) return;

  if (ev.key === "/") {
    ev.preventDefault();
    $("#buscador").focus();
  } else if (ev.key === "ArrowDown") {
    ev.preventDefault();
    moverSeleccion(1);
  } else if (ev.key === "ArrowUp") {
    ev.preventDefault();
    moverSeleccion(-1);
  } else if (ev.key === "Enter" && state.seleccionIde !== null) {
    if (abierto) abrirEditor(state.seleccionIde);
  } else if ((ev.key === "r" || ev.key === "R") && state.seleccionIde !== null) {
    if (abierto) copiarTrabajador(state.seleccionIde);
  } else if (ev.key === "z" && (ev.ctrlKey || ev.metaKey)) {
    if (state.seleccionIde !== null && abierto) {
      ev.preventDefault();
      deshacer(state.seleccionIde);
    }
  } else if (ev.key === "Escape" && state.seleccion.size) {
    fijarSeleccion([]);
  } else if ((ev.key === "c" || ev.key === "C") &&
             !ev.ctrlKey && !ev.metaKey && !ev.altKey) {
    if (abierto) abrirCompletar();
  } else if (["PageDown", "PageUp", "Home", "End"].includes(ev.key) &&
             $("#modal-registro").classList.contains("oculto")) {
    // F-070 (R10, R11; D5): la página no se desplaza; las teclas de página
    // mueven la zona de trabajadores, sin mover el cursor. Con un campo, el
    // editor o una ventana abiertos (arriba ya han salido o aquí no entran),
    // hacen lo de siempre.
    ev.preventDefault();
    paginarZona(ev.key);
  }
}

// F-070 (R10): AvPág/RePág, su alto visible menos el de la cabecera fija;
// Inicio/Fin, al principio/al final (el navegador recorta el `scrollTop`).
function paginarZona(tecla) {
  const zona = $(".panel-tabla");
  const cab = $("#cabecera-tabla");
  const pagina = Math.max(0, zona.clientHeight - (cab ? cab.offsetHeight : 0));
  if (tecla === "PageDown") zona.scrollTop += pagina;
  else if (tecla === "PageUp") zona.scrollTop = Math.max(0, zona.scrollTop - pagina);
  else if (tecla === "Home") zona.scrollTop = 0;
  else if (tecla === "End") zona.scrollTop = zona.scrollHeight;
}

function moverSeleccion(delta) {
  const visibles = trabajadoresVisibles();
  if (!visibles.length) return;
  let idx = visibles.findIndex((t) => t.ide === state.seleccionIde);
  if (idx === -1) idx = 0;
  else idx = Math.min(Math.max(idx + delta, 0), visibles.length - 1);
  state.seleccionIde = visibles[idx].ide;
  renderTabla();
  const tr = $(`#cuerpo tr.fila[data-ide="${state.seleccionIde}"]`);
  if (tr) tr.scrollIntoView({ block: "nearest" });
}

// ---------------------------------------------------------------- go
document.addEventListener("DOMContentLoaded", init);

// ------------------------------------------- Registro en Sigrid
// `pisar`: las claves de las casillas que se vuelven a marcar al repintar el
// modal (F-049); `seq`: la última petición de preflight (solo esa pinta);
// `lineas`: por `registro_id`, el trabajador, la obra y el modo de cada
// acción con selector de partida (F-050, R29). La partida elegida en el
// modal se GUARDA en el cuadrante: no viaja en el cuerpo del registro.
// `pf`: lo pintado en el modal; `analizando`: por obra, el `seq` del último
// preflight repetido aún en vuelo (F-050, M2 punto 5).
// `vistas` (F-064): las claves que `marcadaPorDefecto` señala y ya se han
// enseñado en este modal; la que no está sale marcada una sola vez.
// `cero` (F-054): las claves `cero:` marcadas de las sobrantes.
// `paquete` (F-078): el alcance del botón general (`origen`, `ides`,
// `ocultos`, `nombres`) al pedir el preflight, o `null` (un trabajador);
// `enVuelo`: hay un preflight del botón general en curso.
const registro = { pisar: new Set(), vistas: new Set(), cero: new Set(), trabajadorIde: null, paquete: null, enVuelo: false, seq: 0, lineas: {}, pf: null, analizando: new Map(), cortado: false };

// Hotfix 2026-11-11: tras un corte del `registro/ejecutar` (502 del proxy a
// los 200 s, 504 del balanceador a los 230 s o fallo de red) el servidor
// sigue escribiendo. Se espera esto (ms) antes de recargar el cuadrante, y
// mientras tanto `registro.cortado` impide relanzar el registro.
const ESPERA_RECARGA_TRAS_CORTE = 60000;

// F-088 (R3): de cada obra del `pf`, lo que viaja al Excel del registro.
const CLAVES_PF_OBRA = ["obra", "ok", "error", "forzada_pruebas", "obra_destino", "partes", "acciones", "vinculados", "conflictos", "incidencias", "rachas", "cierres_racha", "no_coincide"];

// Abrir o repintar el modal cierra el selector de partida que hubiera,
// también uno que aún cargaba (F-050, M2 punto 4): no puede quedar colgando
// del cuadrante de detrás ni de una línea que el repintado ya ha quitado.
function abrirModal(html) {
  cerrarSelectorPartida();
  const ov = $("#modal-registro");
  ov.innerHTML = `<div class="modal">${html}</div>`;
  ov.classList.remove("oculto");
  ov.addEventListener("click", (e) => { if (e.target === ov) cerrarModal(); },
    { once: true });
}
function cerrarModal() { $("#modal-registro").classList.add("oculto"); }

// La partida que se escribiría en una acción (F-050, R29): su código aunque
// no esté en ningún catálogo, «partida N» sin código, «sin partida» sin
// ella (F-049 c). Texto plano: quien lo pinta lo escapa.
function textoPartidaAccion(a) {
  if (!a.paride) return "sin partida";
  return a.partida_cod || `partida ${a.paride}`;
}

// F-078 (R13, R14; D3, D4, D11): a quién registra el botón general. Solo
// elige a quién (la api decide qué líneas van). `visibles`: los trabajadores
// de la tabla con los filtros, en su orden; `seleccion`: la múltiple de
// F-029 (un `Set` de `ide`). Con 2 o más seleccionados a la vista, esos;
// con 2 o más seleccionados pero menos de 2 a la vista, bloqueado (la
// selección está oculta: no pasa a los visibles); con 0 o 1 (el cursor
// cuenta como 1), todos los visibles. Nunca un `ide` que no se vea.
function alcanceRegistro(visibles, seleccion) {
  const vis = visibles.filter((t) => seleccion.has(t.ide)).map((t) => t.ide);
  const ocultos = seleccion.size - vis.length;
  if (vis.length >= 2) {
    return { origen: "seleccionados", ides: vis, ocultos, bloqueado: false };
  }
  if (seleccion.size >= 2) {
    return { origen: "seleccionados", ides: [], ocultos, bloqueado: true };
  }
  return { origen: "visibles", ides: visibles.map((t) => t.ide), ocultos: 0,
    bloqueado: false };
}

// F-078 (R12, D10): el rótulo del botón con su alcance.
function rotuloRegistro(a) {
  return `Registrar ${a.origen} (${a.ides.length})`;
}

// «1 trabajador» o «N trabajadores» (F-078, R20 y R21).
function nTrabajadores(n) {
  return n === 1 ? "1 trabajador" : `${n} trabajadores`;
}

// F-078 (R12, R14): el `title` del botón: a quién registra, o por qué no.
function tituloRegistro(a) {
  if (a.bloqueado) {
    return "No se registra: la selección está oculta por el filtro " +
      "(quita el filtro, o Esc para quitar la selección y registrar los visibles)";
  }
  if (!a.ides.length) return "No hay trabajadores visibles que registrar";
  const ocultos = a.ocultos === 1
    ? " (1 seleccionado oculto por el filtro no se registra)"
    : a.ocultos > 1
      ? ` (${a.ocultos} seleccionados ocultos por el filtro no se registran)` : "";
  const quienes = a.origen === "seleccionados"
    ? (a.ides.length === 1 ? "seleccionado" : "seleccionados")
    : (a.ides.length === 1 ? "visible" : "visibles");
  return `Registra en Sigrid a ${nTrabajadores(a.ides.length)} ${quienes}` +
    ocultos;
}

// F-078 (R20, D5): lo que el modal del preflight de un paquete añade: al
// título, «· N trabajadores (seleccionados | visibles)»; debajo, la lista
// plegable de sus nombres (escapados) y, si los hay, los seleccionados que
// el filtro oculta y no se registran.
function cabeceraPaquete(a, nombres) {
  const k = a.ocultos || 0;
  const ocultos = k === 1
    ? '<div class="aviso">1 seleccionado oculto por el filtro no se registra</div>'
    : k > 1
      ? `<div class="aviso">${k} seleccionados ocultos por el filtro no se registran</div>`
      : "";
  return {
    titulo: ` · ${nTrabajadores(a.ides.length)} (${a.origen})`,
    detalle: `<details class="paquete-registro"><summary>Ver ${nTrabajadores(nombres.length)}</summary>` +
      `<ul>${nombres.map((n) => `<li>${escapeHtml(n)}</li>`).join("")}</ul></details>` +
      ocultos,
  };
}

// El preflight del periodo para el trabajador de la petición (todos o uno).
// Las partidas son las guardadas en el cuadrante (F-050, R29). Con `obraIde`,
// solo esa obra (M2, punto 5); sin ella no viaja (JSON omite `undefined`).
// F-078 (R16, R18, R22): con paquete, su lista congelada (`trabajador_ides`)
// y sin trabajador; sin él, el cuerpo de siempre (sin la clave).
function pedirPreflight(obraIde) {
  const body = registro.paquete
    ? JSON.stringify({ trabajador_ide: null, obra_ide: obraIde, trabajador_ides: registro.paquete.ides })
    : JSON.stringify({ trabajador_ide: registro.trabajadorIde, obra_ide: obraIde });
  return api(
    `/periodos/${state.anio}/${state.mes}/registro/preflight`,
    { method: "POST", body });
}

// `paquete` (F-078): el alcance del botón general, con sus `nombres`; queda
// congelado para el repreflight de una obra y `ejecutar` (R18). Sin él (el
// «⇪ Sigrid» de un trabajador), lo de siempre.
async function registroPreflight(trabajadorIde = null, paquete = null) {
  if (registro.cortado) {          // hotfix 2026-11-11: no relanzar
    toast("El registro anterior sigue en curso; espera a que se recargue el cuadrante.", true);
    return;
  }
  registro.trabajadorIde = trabajadorIde;
  registro.paquete = paquete;
  const seq = ++registro.seq;
  registro.analizando.clear();     // lo que se repetía era del modal de antes
  const btn = $("#btn-registro");
  btn.disabled = true; btn.textContent = "Analizando…";
  registro.enVuelo = true;         // F-078: el repintado no toca el botón
  try {
    const pf = await pedirPreflight();
    if (seq !== registro.seq) return;
    // Modal nuevo: nada marcado ni visto; las casillas de
    // `marcadaPorDefecto` vuelven a salir marcadas (F-064).
    registro.pisar = new Set();
    registro.vistas = new Set();
    registro.cero = new Set();      // F-054 (D17): las sobrantes, desmarcadas
    registro.pf = pf;
    pintarModalPreflight(pf);
  } catch (err) { toast(err.message, true); }
  finally {
    // F-078 (R19): vuelve al rótulo de su alcance, y `pintarBotonRegistro`
    // (si está: los arneses de antes no la cargan) lo recalcula.
    registro.enVuelo = false;
    btn.disabled = false;
    btn.textContent = (btn.dataset && btn.dataset.rotulo) || "Registrar en Sigrid";
    if (typeof pintarBotonRegistro === "function") pintarBotonRegistro();
  }
}

// F-050 (M2, punto 5): el preflight de UNA obra sustituye a esa obra, en su
// sitio, en el último pintado; las demás se quedan como estaban. Si la obra
// ya no viene (sin líneas), sale del modal; si no estaba, se añade al final.
// Sin pintado previo, el nuevo tal cual. El `ok` de arriba se recalcula con
// todas las obras, como la api (sin obras, `true`).
function unirPreflight(previo, nuevo, obraIde) {
  if (!previo) return nuevo;
  const sitio = previo.obras.findIndex((o) => o.obra.ide === obraIde);
  const obras = previo.obras.filter((o) => o.obra.ide !== obraIde);
  obras.splice(sitio < 0 ? obras.length : sitio, 0, ...nuevo.obras);
  return { ...previo, obras, ok: obras.every((o) => o.ok) };
}

// F-049 (ampliación a): al cambiar una partida (F-050: ya guardada con el
// selector) se repite el preflight y se repinta, para que los avisos digan
// lo que se va a escribir. Las casillas marcadas se conservan por su clave.
// F-050 (M2, punto 5): solo de `obraIde`, la obra de la línea, y esa obra se
// sustituye en lo pintado (sin obra, la petición entera, como antes). De
// cada obra pinta solo su último pedido, y ninguno de un modal anterior;
// nunca reabre un modal ya cerrado. Mientras alguna obra se analiza no se
// puede pulsar «Registrar».
async function repreflightPartida(obraIde) {
  const seq = ++registro.seq;
  registro.analizando.set(obraIde, seq);
  const btn = $("#btn-ejecutar-registro");
  if (btn) { btn.disabled = true; btn.textContent = "Analizando…"; }
  const vigente = () => registro.analizando.get(obraIde) === seq;
  try {
    const pf = await pedirPreflight(obraIde);
    if (!vigente()) return;
    registro.analizando.delete(obraIde);
    if ($("#modal-registro").classList.contains("oculto")) return;
    registro.pisar = new Set([...document.querySelectorAll(".chk-pisar:checked")]
      .map((c) => c.value));
    // F-054: lo marcado de las sobrantes se conserva al repintar.
    registro.cero = new Set([...document.querySelectorAll(".chk-cero:checked")]
      .map((c) => c.value));
    registro.pf = obraIde ? unirPreflight(registro.pf, pf, obraIde) : pf;
    // F-070 (R17, D4): el repintado no vuelve arriba: la zona nueva se queda
    // donde estaba la de antes.
    const zona = $("#registro-zona");
    const desplazada = zona ? zona.scrollTop : 0;
    pintarModalPreflight(registro.pf);
    const zonaNueva = $("#registro-zona");
    if (zonaNueva) zonaNueva.scrollTop = desplazada;
    const nuevo = $("#btn-ejecutar-registro");
    if (registro.analizando.size && nuevo) {
      nuevo.disabled = true; nuevo.textContent = "Analizando…";
    }
  } catch (err) {
    if (!vigente()) return;
    registro.analizando.delete(obraIde);
    toast(err.message, true);
    // El de ahora: otra obra que volvió bien ha podido repintar el modal.
    const actual = $("#btn-ejecutar-registro");
    if (actual && !registro.analizando.size) {
      actual.disabled = false; actual.textContent = "Registrar";
    }
  }
}

// F-049: los avisos del preflight se rotulan según su `motivo`. Funciones
// puras (sin DOM): devuelven texto plano y quien lo pinta lo escapa. Solo
// formatean lo que manda el transfer (`Conflicto` serializado con `asdict`):
// no deciden qué se confirma ni qué se escribe. `can`, `suma_*` y `exceso`
// llegan en la escala 0-1 de Sigrid.

// % de lo que se escribiría: la suma de `nuevas`, como la propiedad
// `nueva_can` del `Conflicto` del transfer (que `asdict` no publica).
function pctNuevas(c) {
  const suma = (c.nuevas || []).reduce((s, n) => s + (Number(n.can) || 0), 0);
  return fmtPct(suma * 100);
}

function rotuloConflicto(c) {
  // F-044 (R31): el aviso de un vinculado lleva su tipo y su código y el
  // trabajador al que sigue; el de un trabajador, el de siempre.
  const quien = c.vinculado
    ? `${`${c.vinculado.tipo || ""} ${c.vinculado.cod || ""}`.trim()} de ` +
      `${c.nombre || "su trabajador"}`
    : c.nombre || String(c.recurso_ide);
  const hora = c.hora_codigo || "";
  const enParte = c.parte_cod ? ` en el parte ${c.parte_cod}` : "";
  const nuevo = pctNuevas(c);
  const motivo = c.motivo || "pisado";
  if (motivo === "sin_partida") {
    return { tipo: motivo, titulo: "Sin partida",
      detalle: `${quien}, ${hora} ${nuevo}${enParte}: se escribiría sin ` +
        `partida de imputación. Elige una partida en la tabla o marca la ` +
        `casilla para escribirlo sin partida` };
  }
  if (motivo === "sobrecarga") {
    const ya = (c.contexto || []).map((l) =>
      `${l.hora_codigo || ""} ${fmtPct((Number(l.can) || 0) * 100)}`).join(", ");
    return { tipo: motivo, titulo: "Sobrecarga",
      detalle: `${quien}${enParte}: ya tiene ` +
        `${fmtPct(c.suma_existente * 100)}${ya ? ` (${ya})` : ""}, ` +
        `se añade ${nuevo} y sumaría ${fmtPct(c.suma_total * 100)}, un ` +
        `${fmtPct(c.exceso * 100)} por encima de la jornada. Marca la ` +
        `casilla para escribirlo igualmente` };
  }
  if (motivo === "pisado") {
    // F-051 (R4-R6): el pisado edita, nunca elimina. El transfer dice
    // cuál se edita en su sitio (`edita_ide`) y cuáles se ponen a 0
    // (`a_cero_ides`); sin `edita_ide` (transfer anterior), la de menor
    // `ide`, que es la que editaría él. Aquí solo se formatea. El detalle
    // termina como antes, en «se escribe N%» (opción B, 2026-10-20).
    const lineas = c.lineas || [];
    const linea = (l) => `línea ${l.ide} (${l.hora_codigo || ""} ` +
      `${fmtPct((Number(l.can) || 0) * 100)}, fec ${l.fecha_int})`;
    const porIde = (ide) => lineas.find((l) => l.ide === ide) || { ide };
    const edita = porIde(c.edita_ide != null ? c.edita_ide
      : Math.min(...lineas.map((l) => l.ide)));
    const aCero = (c.a_cero_ides || []).map((ide) => linea(porIde(ide)));
    return { tipo: motivo, titulo: "Pisar",
      detalle: `${hora} de ${quien}${enParte}: se edita la ${linea(edita)}` +
        (aCero.length ? `; quedan a 0: ${aCero.join(", ")}` : "") +
        ` y se escribe ${nuevo}` };
  }
  // Un motivo que este front aún no conoce no se disfraza de «Pisar»: se
  // enseña tal cual, con lo que se escribiría.
  return { tipo: motivo, titulo: "Confirmar",
    detalle: `${quien}, ${hora} ${nuevo}${enParte}: ${motivo}` };
}

// F-030 (R32): la sección «Incidencias» de cada obra del modal de registro.
// Solo formatea lo que manda el transfer (dos líneas por incidencia: `ini`
// con su CI* y `fin` con CIZ) con lo que el cuadrante ya sabe de ella
// (trabajador, letra y días). No decide nada ni pide confirmación (R28).
function datosIncidencia(id) {
  for (const t of state.trabajadores || []) {
    const i = (t.incidencias || []).find((x) => x.id === id);
    if (i) return { trabajador: t.nombre, i };
  }
  return null;
}

function textoLineaIncidencia(a) {
  const fec = String(a.fecha_int || "");
  const dia = fec.length === 8 ? ` ${fec.slice(6)}/${fec.slice(4, 6)}` : "";
  const hora = a.hora_codigo ? ` ${a.hora_codigo}` : "";
  const parte = a.parte_cod ? ` en el parte ${a.parte_cod}` : "";
  // Anexo R30 (R46): la que cambia de día, «se cambia del d al d».
  const que = a.accion === "escribir" ? `se escribe${parte}`
    : a.accion === "editar"
      ? `se cambia del ${Number(String(a.fec_antes).slice(6))} al ` +
        `${Number(fec.slice(6))}${parte}`
      : a.accion === "ya_registrado" ? "ya registrada"
        // F-062 (R22, R25): sin línea propia (sigue otra racha) o sin CIZ.
        : a.accion === "continua" ? "continúa la racha (sin línea)"
          : a.accion === "abierta" ? "queda abierta (sin CIZ este mes)"
            : `no se escribe: ${a.motivo || ""}`;
  // F-062 (R16): `devolver` lleva el CIZ ajeno a su día original.
  const rol = a.rol === "ini" ? "inicio"
    : a.rol === "devolver" ? "se devuelve" : "fin";
  return `${rol}${hora}${dia}: ${que}`;
}

function seccionIncidencias(o) {
  const lineas = o.incidencias || [];
  if (!lineas.length) return "";
  const filas = [...new Set(lineas.map((a) => a.id))].map((id) => {
    const d = datosIncidencia(id);
    const celdas = d
      ? [d.trabajador, d.i.obra_cod, `${d.i.letra} ${d.i.nombre}`,
        `del ${d.i.dia_desde} al ${d.i.dia_hasta}`]
      : [`incidencia ${id}`, "", "", ""];
    const que = lineas.filter((a) => a.id === id).map(textoLineaIncidencia)
      .join(" · ");
    return `<tr>${[...celdas, que].map((c) => `<td>${escapeHtml(c)}</td>`)
      .join("")}</tr>`;
  }).join("");
  return `<h4>Incidencias</h4><table class="tabla-reg tabla-inc"><thead><tr>` +
    `<th>Trabajador</th><th>Obra</th><th>Incidencia</th><th>Días</th>` +
    `<th>Qué se hará</th></tr></thead><tbody>${filas}</tbody></table>`;
}

// F-062 (R25, design §10): las rachas, sus cierres y lo que no coincide con
// Sigrid. Solo formatean lo que manda el transfer (`rachas`, `cierres_racha`,
// `no_coincide`) con lo que el cuadrante ya sabe (trabajador, letra y días):
// ni calculan ni deciden. «No coincide con Sigrid» sustituye a la lista de
// quitadas de F-030 (R38).
function diaMes(fec) {
  const f = String(fec || "");
  return f.length === 8 ? `${f.slice(6)}/${f.slice(4, 6)}` : "";
}

function nombreTrabajador(ide) {
  const t = (state.trabajadores || []).find((x) => x.ide === ide);
  return t ? t.nombre : `recurso ${ide}`;
}

function textoRacha(r) {
  const parte = (p) => (p ? ` en el parte ${p}` : "");
  const papel = r.papel === "continua"
    ? `continúa la racha del ${diaMes(r.inicio_fec)}` +
      (r.inicio_parte ? ` (parte ${r.inicio_parte})` : "")
    : "abre";
  let cierre;
  if (r.cierre === "cierra") {
    cierre = `cierra el ${diaMes(r.cierre_fec)}` +
      parte(r.cierre_parte);
  } else if (r.cierre === "cubierta") {
    cierre = `ya cerrada el ${diaMes(r.cierre_fec)}` +
      parte(r.cierre_parte);
  } else if (r.cierre === "cadena") {
    const d = datosIncidencia(r.duena_id);
    cierre = "en la cadena de " + (d
      ? `${d.i.letra} del ${d.i.dia_desde} al ${d.i.dia_hasta}`
      : `la incidencia ${r.duena_id}`);
  } else {
    cierre = "queda abierta";
  }
  return [papel, cierre, ...(r.avisos || []).map((a) => `aviso: ${a}`)]
    .join(" · ");
}

function pintarRachas(o) {
  const rachas = o.rachas || [];
  if (!rachas.length) return "";
  const filas = rachas.map((r) => {
    const d = datosIncidencia(r.id);
    const celdas = d
      ? [d.trabajador, d.i.obra_cod, `${d.i.letra} ${d.i.nombre}`,
        `del ${d.i.dia_desde} al ${d.i.dia_hasta}`]
      : [`incidencia ${r.id}`, "", "", ""];
    return `<tr>${[...celdas, textoRacha(r)]
      .map((c) => `<td>${escapeHtml(c)}</td>`).join("")}</tr>`;
  }).join("");
  return `<h4>Rachas</h4><table class="tabla-reg tabla-inc"><thead><tr>` +
    `<th>Trabajador</th><th>Obra</th><th>Incidencia</th><th>Días</th>` +
    `<th>Racha</th></tr></thead><tbody>${filas}</tbody></table>`;
}

function pintarCierresRacha(o) {
  const cierres = o.cierres_racha || [];
  if (!cierres.length) return "";
  const filas = cierres.map((c) => {
    const inicio = `${diaMes(c.inicio_fec)}` +
      (c.inicio_parte ? ` (parte ${c.inicio_parte})` : "");
    const que = c.accion === "escribir"
      ? `se cierra el ${diaMes(c.fecha_int)}` +
        (c.parte_cod ? ` en el parte ${c.parte_cod}` : "")
      : c.accion === "ya_registrado" ? `ya cerrada el ${diaMes(c.fecha_int)}`
        : c.accion === "pendiente" ? "pendiente de confirmar: no se ha escrito"
          : `no se cierra: ${c.motivo || ""}`;
    // R31 (D17): la racha que empezó antes de M−1 se cierra solo si se
    // confirma, con la misma casilla que un conflicto (su `clave` va en
    // `pisar_claves`).
    const confirmar = c.accion === "escribir" && c.requiere_confirmar;
    const casilla = confirmar
      ? `<input type="checkbox" class="chk-pisar" value="${escapeHtml(c.clave)}"` +
        `${registro.pisar.has(c.clave) ? " checked" : ""}> `
      : "";
    const celdas = [nombreTrabajador(c.recurso_ide), c.codigo, inicio]
      .map((x) => `<td>${escapeHtml(x)}</td>`).join("");
    const texto = confirmar ? `${que} (marca la casilla para cerrarla)` : que;
    return `<tr>${celdas}<td>${casilla}${escapeHtml(texto)}</td></tr>`;
  }).join("");
  return `<h4>Cierres de rachas</h4><table class="tabla-reg tabla-inc">` +
    `<thead><tr><th>Trabajador</th><th>Incidencia</th><th>Inicio</th>` +
    `<th>Qué se hará</th></tr></thead><tbody>${filas}</tbody></table>`;
}

function pintarNoCoincide(pf) {
  // Sin líneas en Sigrid (la quitada que ya se retiró), sin aviso.
  const items = (pf.obras || []).flatMap((o) => o.no_coincide || [])
    .filter((n) => (n.lineas || []).length);
  if (!items.length) return "";
  const filas = items.map((n) => {
    const d = n.incidencia_id != null ? datosIncidencia(n.incidencia_id) : null;
    const inc = n.incidencia_id == null ? "sin incidencia"
      : d ? `${d.i.letra} del ${d.i.dia_desde} al ${d.i.dia_hasta}`
        : `incidencia ${n.incidencia_id}`;
    const lineas = n.lineas.map((l) => [`${l.codigo} ${diaMes(l.fecha_int)}`,
      l.parte_cod ? `parte ${l.parte_cod}` : "", `línea ${l.ide}`]
      .filter(Boolean).join(" · ")).join("; ");
    return `<tr>${[nombreTrabajador(n.recurso_ide), inc, n.motivo, lineas]
      .map((x) => `<td>${escapeHtml(x)}</td>`).join("")}</tr>`;
  }).join("");
  return `<h4>No coincide con Sigrid</h4><table class="tabla-reg tabla-inc">` +
    `<thead><tr><th>Trabajador</th><th>Incidencia</th><th>Motivo</th>` +
    `<th>Editar a mano en Sigrid</th></tr></thead><tbody>${filas}</tbody></table>`;
}

function pintarModalPreflight(pf) {
  registro.lineas = {};
  // F-078 (R20): el de un paquete dice a quién, en el título y debajo.
  const paq = registro.paquete
    ? cabeceraPaquete(registro.paquete, registro.paquete.nombres || []) : null;
  let html = `<h2>Registrar en Sigrid · ${MESES[state.mes - 1]} ${state.anio}` +
    `${paq ? paq.titulo : ""}</h2>${paq ? paq.detalle : ""}`;
  // F-070 (R16, D3): en tres zonas, como «Sincronizar Sigrid» (F-054 R48):
  // arriba, quietos, el título y el detalle del paquete; en medio, la zona
  // que se desplaza, con todo lo de las obras, «No coincide» y sobrantes;
  // abajo, el pie. La zona va hija directa de `.modal` (`abrirModal`).
  html += `<div class="zona-registro" id="registro-zona">`;
  (pf.obras || []).forEach((o) => {
    html += `<h3>Obra ${escapeHtml(o.obra.codigo || "")} · ` +
      `${escapeHtml(o.obra.nombre || "")}</h3>`;
    if (!o.ok) { html += `<div class="conflicto">${escapeHtml(o.error || "error")}</div>`; return; }
    if (o.forzada_pruebas) {
      html += `<div class="aviso-pruebas">MODO PRUEBAS: se escribirá en la obra ` +
        `${escapeHtml(o.obra_destino.codigo || "")}</div>`;
    }
    (o.partes || []).forEach((p) => {
      html += `<div class="motivo">Parte ${p.ano}/${String(p.mes).padStart(2, "0")} ` +
        `(${escapeHtml(p.obra_cod || "")}): ${p.existe ? "existe" : "se creará"} ` +
        `${escapeHtml(p.cod || "")}</div>`;
    });
    // F-044 (R31): bajo cada línea, sus recursos vinculados con la acción,
    // el % (el del trabajador), la hora y la partida con el MISMO selector
    // de F-050 para esa subfila (`data-vinculado`); en VAR, fija. Solo
    // pinta lo que manda el transfer. Sin vinculados, las filas de hoy.
    const vinculados = o.vinculados || [];
    const filaVinculado = (a, v) => {
      const aviso = v.aviso ? `<div class="aviso">${escapeHtml(v.aviso)}</div>` : "";
      let sel;
      if (v.accion !== "escribir") {
        // F-074 (R22): la omitida porque su partida definida no vale lleva
        // el selector de su subfila, con la partida que nombra el transfer.
        if (v.partida_no_valida) {
          registro.lineas[a.registro_id] = {
            trabajador: a.recurso_ide, obra_ide: o.obra.ide,
            es_postventa: a.es_postventa,
          };
        }
        sel = (v.partida_no_valida
          ? `<button type="button" class="sel-partida" data-reg="${a.registro_id}" ` +
            `data-vinculado="${v.recurso_ide}">${escapeHtml(v.partida_no_valida)}</button>`
          : "") +
          `<span class="motivo">${escapeHtml(v.motivo || "")}</span>` +
          (v.tex_nuevo ? htmlTexNuevo(v) : "");
      } else if (a.partida_metodo === "var") {
        sel = `<span class="partida-fija">${escapeHtml(v.partida_cod || "")}</span>` + aviso;
      } else {
        registro.lineas[a.registro_id] = {
          trabajador: a.recurso_ide, obra_ide: o.obra.ide,
          es_postventa: a.es_postventa,
        };
        const origen = rotuloOrigen(v.partida_metodo, v.partida_origen);
        sel = `<button type="button" class="sel-partida" data-reg="${a.registro_id}" ` +
          `data-vinculado="${v.recurso_ide}">${escapeHtml(textoPartidaAccion(v))}</button>` +
          (origen ? `<div class="origen-partida">${escapeHtml(origen)}</div>` : "") +
          aviso;
      }
      // F-069 (R29): el de cantidad que se escribe, con su importe.
      const importe = v.accion === "escribir" && v.reparto
        ? `<div class="importe-vin">${escapeHtml(textoImporteVinculado(v))}</div>` : "";
      return `<tr class="fila-vinculado-reg">` +
        `<td>↳ ${escapeHtml(v.tipo_res || v.tipo || "")} ${escapeHtml(v.cod || "")}${importe}</td>` +
        `<td>${v.destino === "postventa" ? "Postventa" : "Obra"}</td>` +
        `<td>${escapeHtml(v.accion)}</td>` +
        `<td class="num">${v.can != null ? fmtPct(v.can * 100) : ""}</td>` +
        `<td>${escapeHtml(v.hora_codigo || "")}</td><td>${sel}</td></tr>`;
    };
    const filas = (o.acciones || []).map((a) => {
      const aviso = a.aviso ? `<div class="aviso">${escapeHtml(a.aviso)}</div>` : "";
      // F-050 (R29): el botón con la partida de la línea; su clic abre el
      // MISMO selector que la columna Partida para esa línea.
      const botonPartida = (texto) => {
        registro.lineas[a.registro_id] = {
          trabajador: a.recurso_ide, obra_ide: o.obra.ide,
          es_postventa: a.es_postventa,
        };
        return `<button type="button" class="sel-partida" data-reg="${a.registro_id}">` +
          `${escapeHtml(texto)}</button>`;
      };
      let sel;
      if (a.accion === "escribir" && a.partida_metodo === "var") {
        // Partida VAR fija: la decide el transfer, no se edita (F-039).
        sel = `<span class="partida-fija">${escapeHtml(a.partida_cod || "")}</span>` + aviso;
      } else if (a.accion === "escribir") {
        // La partida a escribir y de dónde sale.
        const origen = rotuloOrigen(a.partida_metodo, a.partida_origen);
        sel = botonPartida(textoPartidaAccion(a)) +
          (origen ? `<div class="origen-partida">${escapeHtml(origen)}</div>` : "") +
          aviso;
      } else {
        // R29 (ampliación del 2026-10-10): la omitida por R20 (su elegida ya
        // no es hoja activa) también lleva el botón, con la partida que
        // nombra el motivo del transfer (MOTIVO_PARTIDA_NO_HOJA de
        // propuesta_partida.py). Solo se lee ese texto: el front no decide
        // qué partida vale. Sin motivo, exec(undefined) no casa.
        // F-074 (R22): y la omitida porque su partida definida (elegida o
        // propuesta) no vale, por `partida_no_valida`, que la nombra.
        const r20 = /^la partida (.+) elegida no es una partida hoja activa del presupuesto de la obra /
          .exec(a.motivo);
        const noValida = a.partida_no_valida || (r20 && r20[1]);
        sel = (noValida ? botonPartida(noValida) : "") +
          `<span class="motivo">${escapeHtml(a.motivo || "")}</span>` +
          (a.tex_nuevo ? htmlTexNuevo(a) : "");
      }
      return `<tr><td>${escapeHtml(a.nombre || "")}</td>` +
        `<td>${a.destino === "postventa" ? "Postventa" : "Obra"}</td>` +
        `<td>${a.accion}</td>` +
        `<td class="num">${a.can != null ? fmtPct(a.can * 100) : ""}</td>` +
        `<td>${escapeHtml(a.hora_codigo || "")}</td><td>${sel}</td></tr>` +
        vinculados.filter((v) => v.registro_id === a.registro_id)
          .map((v) => filaVinculado(a, v)).join("");
    }).join("");
    html += `<table class="tabla-reg"><thead><tr><th>Trabajador</th>` +
      `<th>Destino</th><th>Acción</th><th>%</th><th>Cód. hora</th>` +
      `<th>Partida de imputación (clic para cambiarla)</th></tr></thead>` +
      `<tbody>${filas}</tbody></table>`;
    (o.conflictos || []).forEach((c) => {
      // F-064 (enmienda de F-044 R20/R31): la casilla que `marcadaPorDefecto`
      // señala sale MARCADA la primera vez que se enseña en este modal;
      // luego manda lo que el humano deje en ella, que se relee del DOM
      // antes de repintar. El resto, desmarcadas como siempre.
      if (marcadaPorDefecto(c) && !registro.vistas.has(c.clave)) {
        registro.vistas.add(c.clave);
        registro.pisar.add(c.clave);
      }
      // F-049: rótulo por tipo; la casilla sigue llevando la misma `clave`.
      const r = rotuloConflicto(c);
      html += `<div class="conflicto"><label class="check">` +
        `<input type="checkbox" class="chk-pisar" value="${escapeHtml(c.clave)}"` +
        `${registro.pisar.has(c.clave) ? " checked" : ""}> ` +
        `<strong>${escapeHtml(r.titulo)}</strong> · ${escapeHtml(r.detalle)}` +
        `</label></div>`;
    });
    // F-030 (R32): solo si la obra trae incidencias; sin ellas, como antes.
    if ((o.incidencias || []).length) html += seccionIncidencias(o);
    // F-062 (R25): las rachas y sus cierres; sin ellos, como antes.
    if ((o.rachas || []).length) html += pintarRachas(o);
    if ((o.cierres_racha || []).length) html += pintarCierresRacha(o);
  });
  // F-062 (R25): «No coincide con Sigrid», en vez de las quitadas de F-030
  // R38; sin nada que avisar, como antes (los arneses del modal de
  // F-049/F-050 no lo cargan y siguen igual).
  if ((pf.obras || []).some((o) => (o.no_coincide || []).length)) {
    html += pintarNoCoincide(pf);
  }
  // F-054 (R33): las sobrantes; sin ellas, como antes.
  if ((pf.sobrantes || []).length) html += pintarSobrantes(pf);
  html += `</div>`;   // F-070: cierra la zona; el pie, fuera
  html += `<div class="pie-modal">` +
    `<button class="btn secondary" onclick="cerrarModal()">Cancelar</button>` +
    `<button class="btn primary" id="btn-ejecutar-registro">Registrar</button></div>`;
  abrirModal(html);
  document.querySelectorAll(".sel-partida").forEach((boton) => {
    boton.addEventListener("click", () => {
      const l = registro.lineas[boton.dataset.reg];
      abrirSelectorPartida(l.trabajador, l.obra_ide, l.es_postventa, boton, repreflightPartida);
    });
  });
  $("#btn-ejecutar-registro").addEventListener("click", registroEjecutar);
}

// F-064: qué casilla del modal sale marcada por defecto. Función pura y
// nombrada; va justo detrás de `pintarModalPreflight`, su único usuario.
const marcadaPorDefecto = (c) => {
  // La de un conflicto de recurso vinculado con motivo «pisado» o sin
  // motivo (que `rotuloConflicto` también rotula «Pisar»). Solo mira el
  // conflicto que manda el transfer; junto a `rotuloConflicto`, es el único
  // sitio del front que mira el `motivo` (test de F-013 R4 del transfer).
  return Boolean(c.vinculado) && (c.motivo || "pisado") === "pisado";
};

// F-054 (R33-R34, D17): líneas de Sigrid en obras que la plataforma no
// tiene. Una casilla `.chk-cero` por confirmable, siempre desmarcada (sin
// `marcadaPorDefecto`); las demás, aviso con su motivo. Solo pinta lo que
// manda el transfer: ni calcula ni decide.
function pintarSobrantes(pf) {
  let html = "<h3>En Sigrid, en obras que no tiene en la plataforma</h3>" +
    `<div class="motivo">Marca las que se ponen a 0 %: la línea sigue en su parte, a 0.</div>`;
  pf.sobrantes.forEach((s) => {
    const quien = s.vinculado
      ? `${s.vinculado.tipo || ""} ${s.vinculado.cod || ""} de ` +
        nombreTrabajador(s.vinculado.titular_ide)
      : nombreTrabajador(s.recurso_ide);
    const texto = `${quien} · obra ${s.obra_cod || s.obra_ide} · ` +
      `parte ${s.parte_cod || "—"} · ${s.hora || ""} · ` +
      `${s.partida_cod || "sin partida"} · ${fmtPct((s.can || 0) * 100)}`;
    if (s.confirmable) {
      html += `<div class="conflicto"><label class="check">` +
        `<input type="checkbox" class="chk-cero" value="${escapeHtml(s.clave)}"` +
        `${registro.cero.has(s.clave) ? " checked" : ""}> ` +
        `<strong>Poner a 0</strong> · ${escapeHtml(texto)}</label></div>`;
    } else {
      html += `<div class="aviso">${escapeHtml(texto)}: ` +
        `${escapeHtml(s.motivo || "")}</div>`;
    }
  });
  return html;
}

async function registroEjecutar() {
  const pisar = [...document.querySelectorAll(".chk-pisar:checked")]
    .map((c) => c.value);
  // F-054 (R35): las sobrantes marcadas, tal como las publicó el preflight;
  // aparte de `pisar_claves` y solo si hay alguna.
  const ceros = new Set([...document.querySelectorAll(".chk-cero:checked")]
    .map((c) => c.value));
  const sobrantes = ((registro.pf && registro.pf.sobrantes) || [])
    .filter((x) => ceros.has(x.clave));
  // F-088 (R1, R2, R4): el Excel de lo que se manda, con las mismas casillas,
  // justo antes de `ejecutar` y SIN esperarlo: `ejecutar` y su desenlace no
  // dependen de él. Sin la descarga (los arneses de antes), nada.
  if (typeof descargarExcelRegistro === "function") {
    try {
      descargarExcelRegistro({ preflight: pfParaExportar(registro.pf),
        pisar_claves: pisar, cero_claves: sobrantes.map((x) => x.clave) });
    } catch (err) {
      toast(`No se pudo descargar el Excel del registro: ${err.message}`, true);
    }
  }
  const btn = $("#btn-ejecutar-registro");
  btn.disabled = true; btn.textContent = "Registrando…";
  try {
    const r = await api(
      `/periodos/${state.anio}/${state.mes}/registro/ejecutar`,
      { method: "POST", body: JSON.stringify({
          pisar_claves: pisar, trabajador_ide: registro.trabajadorIde,
          usuario: document.body.dataset.usuario || "local",
          ...(sobrantes.length ? { sobrantes_a_cero: sobrantes } : {}),
          // F-078 (R18, R22): el paquete congelado al pedir el preflight.
          ...(registro.paquete ? { trabajador_ides: registro.paquete.ides } : {}) }) });
    let esc = 0, omi = 0, pend = 0, vinOmi = 0;
    (r.obras || []).forEach((o) => {
      esc += (o.escritas || []).length;
      // F-044 (R31): un recurso vinculado omitido (`vinculado_ide`) no es
      // una línea omitida: se cuenta aparte.
      omi += (o.omitidas || []).filter((x) => x.vinculado_ide == null).length;
      vinOmi += (o.omitidas || []).filter((x) => x.vinculado_ide != null).length;
      pend += (o.pendientes_confirmacion || []).length;
      // R31 (D17): el cierre sin confirmar tampoco se ha escrito.
      pend += (o.cierres_racha || [])
        .filter((c) => c.accion === "pendiente").length;
    });
    cerrarModal();
    // F-054 (R35): una sobrante sin poner a 0 no sale como éxito.
    const ceroOmitidas = r.sobrantes_a_cero ? r.sobrantes_a_cero.omitidas : [];
    // F-078 (R21, D5): el de un paquete dice primero a cuántos.
    const quienes = registro.paquete
      ? `${nTrabajadores(registro.paquete.ides.length)} · ` : "";
    toast(`${quienes}Sigrid: ${esc} escritas · ${omi} omitidas · ` +
      `${pend} pendientes de confirmar${pend ? " (repite y marca pisar)" : ""}` +
      (vinOmi ? ` · ${vinOmi} recursos vinculados omitidos` : "") +
      // F-054 (R35): lo puesto a 0 y lo que no se pudo.
      (r.sobrantes_a_cero
        ? ` · ${r.sobrantes_a_cero.puestas.length} puestas a 0` +
          (ceroOmitidas.length
            ? ` · ${ceroOmitidas.length} sin poner a 0: ` +
              ceroOmitidas.map((x) => x.motivo).join("; ") : "")
        : ""),
      !r.ok || ceroOmitidas.length > 0);
  } catch (err) {
    if (esCorteDelProxy(err)) { esperarRegistroCortado(err); return; }
    toast(err.message, true);
    btn.disabled = false; btn.textContent = "Registrar";
  }
}

// F-088 (R3): el `pf` del modal recortado para el Excel: de la raíz, solo
// `obras` y `sobrantes`; de cada obra, solo `CLAVES_PF_OBRA`, intactas (el
// catálogo de partidas no viaja). Pura: no cambia `registro.pf`.
function pfParaExportar(pf) {
  const raiz = pf || {};
  const obras = (raiz.obras || []).map((o) => Object.fromEntries(
    CLAVES_PF_OBRA.filter((k) => k in o).map((k) => [k, o[k]])));
  return { obras, sobrantes: raiz.sobrantes || [] };
}

// F-088 (R5, R6): pide el Excel de lo que se manda a registrar y lo
// descarga; si falla, solo avisa. Nunca rechaza: el registro no la espera.
function descargarExcelRegistro(cuerpo) {
  return descargarExcel(
    `/periodos/${state.anio}/${state.mes}/registro/enviado.xlsx`, cuerpo)
    .catch((err) => {
      toast(`No se pudo descargar el Excel del registro: ${err.message}`, true);
    });
}

// F-088 (R5): POST con JSON y descarga del binario con el nombre de su
// `Content-Disposition` (sin él, `registro_sigrid.xlsx`). No usa `api()`, que
// espera JSON. El `Error` lleva `status` como el de `api()`. El fichero va a
// la carpeta de descargas del navegador: la página no la elige.
async function descargarExcel(ruta, cuerpo) {
  let respuesta;
  try {
    respuesta = await fetch("/api/v1" + conEmpresa(ruta), {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(cuerpo) });
  } catch (e) {
    const error = new Error(e.message);
    error.status = 0;
    throw error;
  }
  if (!respuesta.ok) {
    let datos = null;
    try { datos = await respuesta.json(); } catch (e) { datos = null; }
    const error = new Error((datos && datos.error) || `Error HTTP ${respuesta.status}`);
    error.status = respuesta.status;
    throw error;
  }
  const blob = await respuesta.blob();
  const m = /filename="([^"]+)"/.exec(respuesta.headers.get("Content-Disposition") || "");
  const url = URL.createObjectURL(blob);
  const enlace = document.createElement("a");
  enlace.href = url;
  enlace.download = m ? m[1] : "registro_sigrid.xlsx";
  document.body.appendChild(enlace);
  enlace.click();
  enlace.remove();
  URL.revokeObjectURL(url);
}

// Hotfix 2026-11-11: la respuesta del registro no llegó (502 del proxy, 504
// del balanceador o fallo de red), pero eso no dice que el registro fallase.
function esCorteDelProxy(err) {
  return [0, 502, 504].includes(err && err.status);
}

// Cierra el modal, avisa con un aviso fijo y bloquea el registro; pasada la
// espera, recarga el cuadrante del mes registrado (aunque se haya cambiado
// de mes) y lo desbloquea. Qué quedó escrito lo dice el cuadrante, no esto.
function esperarRegistroCortado(err) {
  const anio = state.anio, mes = state.mes;
  cerrarModal();
  registro.cortado = true;
  const lanzar = $("#btn-registro");
  lanzar.disabled = true; lanzar.textContent = "Registro en curso…";
  const aviso = toast(`El registro sigue en curso en el servidor (${err.message}). ` +
    `Recargo el cuadrante en ${ESPERA_RECARGA_TRAS_CORTE / 1000} s; no lo relances.`,
  true, true);
  setTimeout(async () => {
    await cargarPeriodo(anio, mes);
    aviso.remove();
    registro.cortado = false;
    // F-078 (R19): el rótulo de su alcance (sin él, el de siempre), y
    // `pintarBotonRegistro` (si está: el arnés del hotfix no la carga) lo
    // recalcula con la tabla recargada.
    lanzar.disabled = false;
    lanzar.textContent = (lanzar.dataset && lanzar.dataset.rotulo) || "Registrar en Sigrid";
    if (typeof pintarBotonRegistro === "function") pintarBotonRegistro();
    toast("Cuadrante recargado; revisa el resultado del registro.");
  }, ESPERA_RECARGA_TRAS_CORTE);
}

// F-078 (R12, R14, R15): el botón general dice a quién registra (rótulo y
// `title`) y se desactiva si el periodo no está abierto, no hay nadie a
// quien registrar o la selección está oculta. Se llama en cada pintado de la
// tabla. Tras un corte o con un preflight en vuelo, solo guarda el rótulo
// (para cuando se restaure): el texto y el bloqueo de ese momento se quedan.
function pintarBotonRegistro(visibles = trabajadoresVisibles()) {
  const btn = $("#btn-registro");
  if (!btn) return;
  const a = alcanceRegistro(visibles, state.seleccion);
  const rotulo = rotuloRegistro(a);
  if (btn.dataset) btn.dataset.rotulo = rotulo;
  const abierto = state.periodoEstado === "ABIERTO";
  btn.title = abierto ? tituloRegistro(a)
    : "No se registra: el periodo no está abierto";
  if (registro.cortado || registro.enVuelo) return;
  btn.textContent = rotulo;
  btn.disabled = !abierto || a.bloqueado || !a.ides.length;
}

// F-078 (R13, R15-R17): el clic del botón general. Calcula el alcance en ese
// momento (lo que dice el rótulo); sin nadie a quien registrar, nada. Con el
// editor abierto, lo guarda antes (D9). La lista va congelada en el paquete.
async function registrarPaquete() {
  if (registro.cortado) {          // hotfix 2026-11-11: no relanzar
    toast("El registro anterior sigue en curso; espera a que se recargue el cuadrante.", true);
    return;
  }
  if (state.periodoEstado !== "ABIERTO") return;
  const visibles = trabajadoresVisibles();
  const a = alcanceRegistro(visibles, state.seleccion);
  if (a.bloqueado || !a.ides.length) return;
  const nombres = visibles.filter((t) => a.ides.includes(t.ide)).map((t) => t.nombre);
  if (state.editandoIde !== null) await guardarAhora();
  await registroPreflight(null, { ...a, nombres });
}

document.addEventListener("DOMContentLoaded", () => {
  const b = $("#btn-registro");
  if (b) b.addEventListener("click", () => registrarPaquete());
});
