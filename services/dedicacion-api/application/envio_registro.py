# application/envio_registro.py
"""F-088 · Lo que se manda a registrar en Sigrid, en filas para el Excel.

Al pulsar «Registrar» en el modal, el front manda a la api lo que el modal
tiene (el `pf` del preflight, recortado, y las casillas marcadas) y la api
devuelve un libro con dos hojas (specs/F-088-incidencias-registro-excel):

  - «Se envía a registrar» (`filas_envio`, R11-R16): todas las líneas de
    trabajadores y vinculados, las incidencias `CI*`, los cierres de racha y
    las sobrantes, con qué se hará.
  - «Incidencias» (`filas_incidencias`, R17-R18): lo que pide atención.

Solo **formatea y empareja** lo que mandó el transfer en el preflight: no
decide qué se escribe (lo decide el transfer al ejecutar), no llama al
transfer ni a Sigrid y no escribe en PostgreSQL (R9). Es lo pedido, no el
resultado en Sigrid. Los textos son los del modal (`app.js`) en Python, no
una copia de su HTML. Un elemento con claves que faltan o `null` no rompe
nada: sus celdas quedan vacías (R20).
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any, NamedTuple

from application.use_cases import _periodo_o_error
from domain.errors import CuerpoExportInvalido
from domain.models import Incidencia, Periodo
from domain.ports import UnitOfWork

#: R16: columnas de «Se envía a registrar».
COLUMNAS_ENVIO = [
    "Obra", "Nombre obra", "Trabajador", "Vinculado", "Destino",
    "Qué se hará", "%", "Cód. hora", "Partida", "Origen de la partida",
    "Parte", "Aviso / motivo", "Confirmación",
]
#: R18: columnas de «Incidencias».
COLUMNAS_INCIDENCIAS = [
    "Obra", "Nombre obra", "Trabajador", "Vinculado", "Destino", "Tipo",
    "%", "Cód. hora", "Partida", "Parte", "Motivo", "Confirmada",
]

#: R11: «Qué se hará» de una acción por su `accion`; otra, tal cual.
_QUE_ACCION = {"escribir": "Se escribe", "omitir": "Se omite",
               "ya_registrado": "Ya registrada"}
#: Listas de cada obra del `pf` que viajan (R3) y se validan (R10).
_LISTAS_OBRA = ("partes", "acciones", "vinculados", "conflictos",
                "incidencias", "rachas", "cierres_racha", "no_coincide")
#: F-089: los textos de «Origen de la partida» por `partida_metodo`, los de
#: `rotuloOrigen` del modal (`app.js` del front). Un test compara las dos
#: tablas: se cambian a la vez.
TEXTOS_ORIGEN = {
    "parte_anterior": "parte anterior",
    "ultimo_parte": "último parte",
    "auto_nombre": "casada por nombre",
    "auto_categoria": "casada por categoría",
    "postventa": "obra de postventa",
    "var": "partida fija",
    "manual": "elegida",
    "ci_tipo": "CI del tipo",
    "titular": "la del trabajador",
    "capitulo_ci4": "capítulo CI.4 en empate",
    "delegacion": "partida de delegación",
    "viaje": "regla de viajes",
}
_ERROR_OBRA = "Error de la obra: no se registra"


@dataclass(frozen=True)
class FilaEnvio:
    """Una fila de «Se envía a registrar», con las columnas de R16."""
    obra_cod: str
    obra_nombre: str
    trabajador: str
    vinculado: str
    destino: str
    que_se_hara: str
    can: float | None
    hora: str
    partida: str
    origen: str
    parte: str
    aviso_motivo: str
    confirmacion: str


@dataclass(frozen=True)
class FilaIncidencia:
    """Una fila de «Incidencias», con las columnas de R18. `confirmada`:
    «Sí», «No» o vacía."""
    obra_cod: str
    obra_nombre: str
    trabajador: str
    vinculado: str
    destino: str
    tipo: str
    can: float | None
    hora: str
    partida: str
    parte: str
    motivo: str
    confirmada: str


class ResultadoEnvio(NamedTuple):
    """Lo que necesita el libro: el periodo, las filas de las dos hojas y si
    alguna obra va en modo pruebas (R21)."""
    periodo: Periodo
    envio: list[FilaEnvio]
    incidencias: list[FilaIncidencia]
    pruebas: bool


#: id de incidencia → (trabajador, incidencia), las del mes (R19).
MapaIncidencias = Mapping[int, tuple[int, Incidencia]]


# =========================== validación (R10) ============================ #
def _lista_de_objetos(valor: Any, nombre: str) -> list[dict]:
    if valor is None:
        return []
    if not isinstance(valor, list) or not all(isinstance(x, dict)
                                              for x in valor):
        raise CuerpoExportInvalido(f"{nombre} debe ser una lista de objetos")
    return valor


def _claves(valor: Any, nombre: str) -> set[str]:
    if valor is None:
        return set()
    if not isinstance(valor, list) or not all(isinstance(x, str)
                                              for x in valor):
        raise CuerpoExportInvalido(f"{nombre} debe ser una lista de textos")
    return set(valor)


def validar_cuerpo(cuerpo: Any) -> tuple[dict, set[str], set[str]]:
    """El `pf`, las `pisar_claves` y las `cero_claves` del cuerpo (R10), o
    `CuerpoExportInvalido` (422). Claves desconocidas se ignoran; una que
    falta, o `null`, cuenta como vacía; un tipo raro dentro de un elemento,
    422 (`_ensayar`). No copia ni cambia el `pf`."""
    if not isinstance(cuerpo, dict):
        raise CuerpoExportInvalido("el cuerpo debe ser un objeto")
    pf = cuerpo.get("preflight")
    if pf is None:
        raise CuerpoExportInvalido("falta preflight")
    if not isinstance(pf, dict):
        raise CuerpoExportInvalido("preflight debe ser un objeto")
    obras = pf.get("obras")
    if obras is not None and not isinstance(obras, list):
        raise CuerpoExportInvalido("preflight.obras debe ser una lista")
    for obra in obras or []:
        if not isinstance(obra, dict):
            raise CuerpoExportInvalido("cada obra debe ser un objeto")
        if obra.get("obra") is not None and not isinstance(obra["obra"], dict):
            raise CuerpoExportInvalido("la obra de cada obra debe ser un objeto")
        for nombre in _LISTAS_OBRA:
            _lista_de_objetos(obra.get(nombre), nombre)
    _lista_de_objetos(pf.get("sobrantes"), "sobrantes")
    pisar = _claves(cuerpo.get("pisar_claves"), "pisar_claves")
    cero = _claves(cuerpo.get("cero_claves"), "cero_claves")
    _ensayar(pf, pisar, cero)
    return pf, pisar, cero


def _ensayar(pf: Mapping, pisar: set[str], cero: set[str]) -> None:
    """Un tipo raro dentro de un elemento válido (`registros: 5`, `id: [1]`)
    también es un cuerpo malo (422), no un 500 (observación 3 de la review
    1): se arman las filas sin los nombres ni las incidencias del mes, que
    no cambian qué se lee del `pf`, antes de abrir la `uow`."""
    try:
        filas_envio(pf, pisar, cero, {}, {})
        filas_incidencias(pf, pisar, cero, {}, {})
    except (TypeError, AttributeError) as exc:
        raise CuerpoExportInvalido(
            f"un elemento del preflight trae un tipo que no vale: {exc}"
        ) from exc


def hay_pruebas(pf: Mapping) -> bool:
    """R21: alguna obra se escribe en la obra de pruebas."""
    return any(o.get("forzada_pruebas") for o in _obras(pf))


# ============================== ayudantes ================================ #
def _obras(pf: Mapping) -> list[dict]:
    return [o for o in (pf.get("obras") or []) if isinstance(o, dict)]


def _lista(d: Mapping, clave: str) -> list[dict]:
    return [x for x in (d.get(clave) or []) if isinstance(x, dict)]


def _txt(valor: Any) -> str:
    return "" if valor is None else str(valor)


def _num(valor: Any) -> float | None:
    """Un número del `pf` (`can`); lo que no es un número, vacío."""
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return None
    return float(valor)


def _pct(valor: Any) -> str:
    """Fracción de Sigrid como texto en español («55 %», «33,33 %»), como
    `fmtPct` del front."""
    n = round((_num(valor) or 0.0) * 100, 2)
    texto = str(int(n)) if n == int(n) else f"{n:.2f}".rstrip("0")
    return texto.replace(".", ",") + " %"


def _dia_mes(fec: Any) -> str:
    """`AAAAMMDD` → «dd/mm»; otra cosa, vacío."""
    f = _txt(fec)
    return f"{f[6:]}/{f[4:6]}" if len(f) == 8 else ""


def _destino(valor: Any) -> str:
    if valor is None:
        return ""
    return "Postventa" if valor == "postventa" else "Obra"


def _origen(d: Mapping) -> str:
    """F-089: de dónde sale la partida de una acción o un vinculado, como
    `rotuloOrigen` del modal: el texto de su `partida_metodo` (uno
    desconocido, tal cual) y su `partida_origen` si la hay; sin método,
    vacío."""
    metodo, origen = d.get("partida_metodo"), d.get("partida_origen")
    if not metodo:
        return ""
    texto = TEXTOS_ORIGEN.get(metodo) or _txt(metodo)
    return f"{texto}: {origen}" if origen else texto


def _nombre_recurso(ide: Any, nombres: Mapping[int, str]) -> str:
    if ide is None:
        return ""
    return nombres.get(ide) or f"recurso {ide}"


def _quien(d: Mapping, nombres: Mapping[int, str]) -> str:
    """R19: acción, vinculado y conflicto, por su `nombre`; sin él, por su
    `recurso_ide` con los trabajadores del mes."""
    return _txt(d.get("nombre")) or _nombre_recurso(d.get("recurso_ide"),
                                                    nombres)


def _rotulo_vinculado(v: Any, con_tipo_res: bool = True) -> str:
    if not isinstance(v, Mapping):
        return ""
    tipo = (v.get("tipo_res") if con_tipo_res else None) or v.get("tipo")
    return f"{_txt(tipo)} {_txt(v.get('cod'))}".strip()


def _obra_de(o: Mapping) -> tuple[str, str]:
    obra = o.get("obra") if isinstance(o.get("obra"), Mapping) else {}
    return _txt(obra.get("codigo")), _txt(obra.get("nombre"))


def _tipo_conflicto(c: Mapping) -> str:
    """R17 e: el tipo por su `motivo`; sin él, «Pisar»; otro, «Confirmar»."""
    motivo = c.get("motivo") or "pisado"
    return {"sin_partida": "Sin partida", "sobrecarga": "Sobrecarga",
            "pisado": "Pisar"}.get(motivo, "Confirmar")


def _can_conflicto(c: Mapping) -> float | None:
    nuevas = _lista(c, "nuevas")
    if not nuevas:
        return None
    return round(sum(_num(n.get("can")) or 0.0 for n in nuevas), 4)


def _texto_conflicto(c: Mapping) -> str:
    """El detalle del conflicto, como `rotuloConflicto` del modal."""
    motivo = c.get("motivo") or "pisado"
    if motivo == "sin_partida":
        return "se escribiría sin partida de imputación"
    if motivo == "sobrecarga":
        ya = ", ".join(f"{_txt(l.get('hora_codigo'))} {_pct(l.get('can'))}"
                       for l in _lista(c, "contexto"))
        return (f"ya tiene {_pct(c.get('suma_existente'))}"
                f"{f' ({ya})' if ya else ''}, se añade "
                f"{_pct(_can_conflicto(c))} y sumaría "
                f"{_pct(c.get('suma_total'))}, {_pct(c.get('exceso'))} por "
                "encima de la jornada")
    if motivo == "pisado":
        lineas = {l.get("ide"): l for l in _lista(c, "lineas")}

        def linea(ide: Any) -> str:
            l = lineas.get(ide, {})
            return (f"línea {_txt(ide)} ({_txt(l.get('hora_codigo'))} "
                    f"{_pct(l.get('can'))}, fec {_txt(l.get('fecha_int'))})")
        ides = [i for i in lineas if isinstance(i, int)]
        edita = c.get("edita_ide")
        if edita is None and ides:
            edita = min(ides)
        if edita is None:
            return "se edita una línea ya registrada"
        a_cero = [linea(i) for i in (c.get("a_cero_ides") or [])]
        return (f"se edita la {linea(edita)}"
                + (f"; quedan a 0: {', '.join(a_cero)}" if a_cero else ""))
    return _txt(motivo)


def _conflictos_de(o: Mapping, registro_id: Any,
                   vinculado: Mapping | None) -> list[dict]:
    """R15: los conflictos de la obra con ese `registro_id` en `registros`:
    los de trabajador (sin `vinculado`) o los del vinculado con su `tipo` y
    `cod`. Solo empareja; no decide si se escribirá."""
    if registro_id is None:
        return []
    salida = []
    for c in _lista(o, "conflictos"):
        if registro_id not in (c.get("registros") or []):
            continue
        cv = c.get("vinculado")
        if vinculado is None:
            if cv is None:
                salida.append(c)
        elif isinstance(cv, Mapping) and (cv.get("tipo"), cv.get("cod")) == (
                vinculado.get("tipo"), vinculado.get("cod")):
            salida.append(c)
    return salida


def _confirmacion(conflictos: Iterable[Mapping], pisar: set[str]) -> str:
    return " · ".join(
        f"{_tipo_conflicto(c)}: "
        f"{'confirmada' if c.get('clave') in pisar else 'sin confirmar'}"
        for c in conflictos)


def _texto_linea_incidencia(a: Mapping) -> str:
    """Una línea `CI*` del preflight, como `textoLineaIncidencia`."""
    dia = _dia_mes(a.get("fecha_int"))
    dia = f" {dia}" if dia else ""
    hora = f" {a['hora_codigo']}" if a.get("hora_codigo") else ""
    parte = f" en el parte {a['parte_cod']}" if a.get("parte_cod") else ""
    accion = a.get("accion")
    if accion == "escribir":
        que = f"se escribe{parte}"
    elif accion == "editar":
        antes = _txt(a.get("fec_antes"))[6:]
        ahora = _txt(a.get("fecha_int"))[6:]
        que = (f"se cambia del {int(antes) if antes.isdigit() else ''} al "
               f"{int(ahora) if ahora.isdigit() else ''}{parte}")
    elif accion == "ya_registrado":
        que = "ya registrada"
    elif accion == "continua":
        que = "continúa la racha (sin línea)"
    elif accion == "abierta":
        que = "queda abierta (sin CIZ este mes)"
    else:
        que = f"no se escribe: {_txt(a.get('motivo'))}"
    rol = {"ini": "inicio", "devolver": "se devuelve"}.get(a.get("rol"), "fin")
    return f"{rol}{hora}{dia}: {que}"


def _texto_cierre(c: Mapping) -> str:
    """Un cierre de racha, como `pintarCierresRacha`."""
    accion = c.get("accion")
    dia = _dia_mes(c.get("fecha_int"))
    if accion == "escribir":
        return (f"se cierra el {dia}"
                + (f" en el parte {c['parte_cod']}" if c.get("parte_cod")
                   else ""))
    if accion == "ya_registrado":
        return f"ya cerrada el {dia}"
    if accion == "pendiente":
        return "pendiente de confirmar: no se ha escrito"
    return f"no se cierra: {_txt(c.get('motivo'))}"


def _grupos_incidencia(o: Mapping) -> list[tuple[Any, list[dict]]]:
    """R13: las líneas `CI*` de la obra agrupadas por `id`, en el orden en
    que aparece cada una, como el modal."""
    grupos: dict[Any, list[dict]] = {}
    for linea in _lista(o, "incidencias"):
        grupos.setdefault(linea.get("id"), []).append(linea)
    return list(grupos.items())


@dataclass(frozen=True)
class _DatosIncidencia:
    trabajador: str
    descripcion: str
    codigo: str


def _datos_incidencia(id_: Any, lineas: list[dict],
                      nombres: Mapping[int, str],
                      incidencias: MapaIncidencias) -> _DatosIncidencia:
    """R19: la incidencia por su `id` con las del mes (letra, nombre, «del
    D al D»); si no está, «incidencia N» y Trabajador vacío: el transfer no
    publica el `recurso_ide` de las líneas `CI*` (`CLAVES_INCIDENCIA`,
    R16)."""
    conocida = incidencias.get(id_) if id_ is not None else None
    if conocida is not None:
        trabajador, inc = conocida
        return _DatosIncidencia(
            _nombre_recurso(trabajador, nombres),
            f"{inc.letra} {inc.nombre} del {inc.dia_desde} al {inc.dia_hasta}",
            inc.codigo)
    codigo = next((l.get("hora_codigo") for l in lineas
                   if l.get("hora_codigo")), None)
    return _DatosIncidencia(
        "", "" if id_ is None else f"incidencia {id_}", _txt(codigo))


def _partes(lineas: Iterable[Mapping]) -> str:
    vistos: list[str] = []
    for l in lineas:
        p = l.get("parte_cod")
        if p and p not in vistos:
            vistos.append(p)
    return ", ".join(vistos)


def _parte_accion(o: Mapping, a: Mapping) -> str:
    """F-089 (sustituye a la enmienda de R16 de F-088): la «Parte» de una
    acción de trabajador, que no la trae: la suya de `obra.partes`, con la
    regla del transfer (`parte_de` de su pipeline). Un delegado, el de
    delegación de su año; los demás, el mensual de su año y mes de su obra de
    destino. Si ninguno casa, o no se sabe cuál, vacía: antes que equivocada.

    El front no manda la obra de postventa: es la de los partes que no son de
    `obra_destino`. Sin ellos vale el de `obra_destino` si las dos obras son
    la misma: en modo pruebas, siempre; en real, solo si la línea no se omite
    (el transfer da parte a toda la que escribe)."""
    if a.get("delegado"):
        suyas = [p for p in _lista(o, "partes")
                 if p.get("delegacion") and p.get("ano") == a.get("ano")]
    else:
        destino = o.get("obra_destino")
        cod = destino.get("codigo") if isinstance(destino, Mapping) else None
        if not cod:
            return ""
        del_mes = [p for p in _lista(o, "partes")
                   if not p.get("delegacion") and p.get("ano") == a.get("ano")
                   and p.get("mes") == a.get("mes")]
        suyas = [p for p in del_mes if p.get("obra_cod") == cod]
        # Una omitida antes de resolver su destino viaja con `destino`
        # «obra» aunque sea de postventa: manda `es_postventa`.
        if ((a.get("es_postventa") or a.get("destino") == "postventa")
                and not o.get("forzada_pruebas")):
            otras = [p for p in del_mes if p.get("obra_cod") != cod]
            if otras or a.get("accion") == "omitir":
                suyas = [p for p in otras if p.get("obra_cod")]
    return _txt(suyas[0].get("cod")) if len(suyas) == 1 else ""


def _quien_sobrante(s: Mapping, nombres: Mapping[int, str]) -> tuple[str, str]:
    v = s.get("vinculado")
    if isinstance(v, Mapping):
        return (_nombre_recurso(v.get("titular_ide"), nombres),
                _rotulo_vinculado(v, con_tipo_res=False))
    return _nombre_recurso(s.get("recurso_ide"), nombres), ""


def _obra_sobrante(s: Mapping) -> str:
    return _txt(s.get("obra_cod") or s.get("obra_ide"))


# ======================= «Se envía a registrar» ========================== #
def filas_envio(pf: Mapping, pisar: set[str], cero: set[str],
                nombres: Mapping[int, str],
                incidencias: MapaIncidencias) -> list[FilaEnvio]:
    """R11-R16: obra a obra, en el orden del `pf`, sus acciones (cada una
    con sus vinculados detrás), sus incidencias `CI*` y sus cierres de
    racha; al final, las sobrantes."""
    filas: list[FilaEnvio] = []
    for o in _obras(pf):
        filas.extend(_envio_obra(o, pisar, nombres, incidencias))
    for s in _lista(pf, "sobrantes"):
        trabajador, vinculado = _quien_sobrante(s, nombres)
        if s.get("clave") in cero:
            que, motivo = "Se pone a 0", ""
        elif s.get("confirmable"):
            que, motivo = "No se toca", ""
        else:
            que, motivo = "No se puede poner a 0", _txt(s.get("motivo"))
        filas.append(FilaEnvio(
            _obra_sobrante(s), "", trabajador, vinculado, "", que,
            _num(s.get("can")), _txt(s.get("hora")),
            _txt(s.get("partida_cod")) or "sin partida", "",
            _txt(s.get("parte_cod")), motivo, ""))
    return filas


def _envio_obra(o: Mapping, pisar: set[str], nombres: Mapping[int, str],
                incidencias: MapaIncidencias) -> list[FilaEnvio]:
    cod, nombre = _obra_de(o)
    if not o.get("ok"):
        return [FilaEnvio(cod, nombre, "", "", "", _ERROR_OBRA, None, "", "",
                          "", "", _txt(o.get("error")), "")]
    filas: list[FilaEnvio] = []
    vinculados = _lista(o, "vinculados")
    for a in _lista(o, "acciones"):
        filas.append(FilaEnvio(
            cod, nombre, _quien(a, nombres), "", _destino(a.get("destino")),
            _QUE_ACCION.get(a.get("accion"), _txt(a.get("accion"))),
            _num(a.get("can")), _txt(a.get("hora_codigo")),
            _txt(a.get("partida_cod")), _origen(a), _parte_accion(o, a),
            _txt(a.get("aviso") or a.get("motivo")),
            _confirmacion(_conflictos_de(o, a.get("registro_id"), None),
                          pisar)))
        rid = a.get("registro_id")
        for v in (x for x in vinculados
                  if rid is not None and x.get("registro_id") == rid):
            filas.append(FilaEnvio(
                cod, nombre, _quien(v, nombres), _rotulo_vinculado(v),
                _destino(v.get("destino")),
                _QUE_ACCION.get(v.get("accion"), _txt(v.get("accion"))),
                _num(v.get("can")), _txt(v.get("hora_codigo")),
                _txt(v.get("partida_cod")), _origen(v),
                _txt(v.get("parte_cod")),
                _txt(v.get("aviso") or v.get("motivo")),
                _confirmacion(_conflictos_de(o, rid, v), pisar)))
    for id_, lineas in _grupos_incidencia(o):
        d = _datos_incidencia(id_, lineas, nombres, incidencias)
        filas.append(FilaEnvio(
            cod, nombre, d.trabajador, "", "",
            " · ".join(_texto_linea_incidencia(l) for l in lineas), None,
            d.codigo, "", "", _partes(lineas), d.descripcion, ""))
    for c in _lista(o, "cierres_racha"):
        inicio = (f"racha iniciada el {_dia_mes(c.get('inicio_fec'))}"
                  + (f" (parte {c['inicio_parte']})" if c.get("inicio_parte")
                     else ""))
        confirmacion = ""
        if c.get("requiere_confirmar"):
            confirmacion = ("Cierre: confirmada" if c.get("clave") in pisar
                            else "Cierre: sin confirmar")
        filas.append(FilaEnvio(
            cod, nombre, _nombre_recurso(c.get("recurso_ide"), nombres), "",
            "", _texto_cierre(c), None, _txt(c.get("codigo")), "", "",
            _txt(c.get("parte_cod")), inicio, confirmacion))
    return filas


# ============================ «Incidencias» ============================== #
def filas_incidencias(pf: Mapping, pisar: set[str], cero: set[str],
                      nombres: Mapping[int, str],
                      incidencias: MapaIncidencias) -> list[FilaIncidencia]:
    """R17-R18: una fila por cada elemento que pide atención, y por nada
    más, obra a obra como el `pf` (error de la obra; acciones omitidas o
    con aviso; vinculados igual; conflictos; `CI*` con alguna línea
    omitida; cierres por confirmar o que no se hacen; avisos de racha) y,
    al final, lo que no coincide con Sigrid y las sobrantes."""
    filas: list[FilaIncidencia] = []
    for o in _obras(pf):
        filas.extend(_incidencias_obra(o, pisar, nombres, incidencias))
    for o in _obras(pf):
        cod, nombre = _obra_de(o)
        for n in _lista(o, "no_coincide"):
            lineas = _lista(n, "lineas")
            if not lineas:
                continue
            texto = "; ".join(" · ".join(x for x in (
                f"{_txt(l.get('codigo'))} {_dia_mes(l.get('fecha_int'))}"
                .strip(),
                f"parte {l['parte_cod']}" if l.get("parte_cod") else "",
                f"línea {_txt(l.get('ide'))}") if x) for l in lineas)
            filas.append(FilaIncidencia(
                cod, nombre, _nombre_recurso(n.get("recurso_ide"), nombres),
                "", "", "No coincide con Sigrid", None, "", "", "",
                f"{_txt(n.get('motivo'))}: {texto}", ""))
    for s in _lista(pf, "sobrantes"):
        trabajador, vinculado = _quien_sobrante(s, nombres)
        filas.append(FilaIncidencia(
            _obra_sobrante(s), "", trabajador, vinculado, "",
            "Sobrante en Sigrid", _num(s.get("can")), _txt(s.get("hora")),
            _txt(s.get("partida_cod")) or "sin partida",
            _txt(s.get("parte_cod")), _txt(s.get("motivo")),
            "Sí" if s.get("clave") in cero else "No"))
    return filas


def _fila_accion(cod: str, nombre: str, a: Mapping, vinculado: str,
                 parte: str, nombres: Mapping[int, str]
                 ) -> FilaIncidencia | None:
    """R17 b-d: la omitida («Omitida», con la partida que no vale si la
    trae) o la que se escribe con aviso («Aviso»); el resto, ninguna.
    `parte`: la de la columna «Parte», la misma que en la otra hoja."""
    if a.get("accion") == "omitir":
        tipo, motivo = "Omitida", a.get("motivo")
        partida = a.get("partida_no_valida") or a.get("partida_cod")
    elif a.get("accion") == "escribir" and a.get("aviso"):
        tipo, motivo, partida = "Aviso", a.get("aviso"), a.get("partida_cod")
    else:
        return None
    return FilaIncidencia(
        cod, nombre, _quien(a, nombres), vinculado,
        _destino(a.get("destino")), tipo, _num(a.get("can")),
        _txt(a.get("hora_codigo")), _txt(partida), parte, _txt(motivo), "")


def _incidencias_obra(o: Mapping, pisar: set[str], nombres: Mapping[int, str],
                      incidencias: MapaIncidencias) -> list[FilaIncidencia]:
    cod, nombre = _obra_de(o)
    if not o.get("ok"):
        return [FilaIncidencia(cod, nombre, "", "", "", "Error de la obra",
                               None, "", "", "", _txt(o.get("error")), "")]
    filas: list[FilaIncidencia] = []
    for a in _lista(o, "acciones"):
        fila = _fila_accion(cod, nombre, a, "", _parte_accion(o, a),
                            nombres)
        if fila is not None:
            filas.append(fila)
    for v in _lista(o, "vinculados"):
        fila = _fila_accion(cod, nombre, v, _rotulo_vinculado(v),
                            _txt(v.get("parte_cod")), nombres)
        if fila is not None:
            filas.append(fila)
    for c in _lista(o, "conflictos"):
        filas.append(FilaIncidencia(
            cod, nombre, _quien(c, nombres),
            _rotulo_vinculado(c.get("vinculado"), con_tipo_res=False), "",
            _tipo_conflicto(c), _can_conflicto(c), _txt(c.get("hora_codigo")),
            "", _txt(c.get("parte_cod")), _texto_conflicto(c),
            "Sí" if c.get("clave") in pisar else "No"))
    for id_, lineas in _grupos_incidencia(o):
        if not any(l.get("accion") == "omitir" for l in lineas):
            continue
        d = _datos_incidencia(id_, lineas, nombres, incidencias)
        texto = " · ".join(_texto_linea_incidencia(l) for l in lineas)
        filas.append(FilaIncidencia(
            cod, nombre, d.trabajador, "", "", "Incidencia no se escribe",
            None, d.codigo, "", _partes(lineas),
            f"{d.descripcion}: {texto}" if d.descripcion else texto, ""))
    for c in _lista(o, "cierres_racha"):
        accion = c.get("accion")
        if accion == "escribir" and c.get("requiere_confirmar"):
            tipo = "Cierre de racha por confirmar"
            confirmada = "Sí" if c.get("clave") in pisar else "No"
        elif accion not in ("escribir", "ya_registrado", "pendiente"):
            tipo, confirmada = "Cierre de racha no se hace", ""
        else:
            continue
        filas.append(FilaIncidencia(
            cod, nombre, _nombre_recurso(c.get("recurso_ide"), nombres), "",
            "", tipo, None, _txt(c.get("codigo")), "",
            _txt(c.get("parte_cod")), _texto_cierre(c), confirmada))
    for r in _lista(o, "rachas"):
        d = _datos_incidencia(r.get("id"), [], nombres, incidencias)
        for aviso in r.get("avisos") or []:
            filas.append(FilaIncidencia(
                cod, nombre, d.trabajador, "", "", "Aviso de racha", None,
                d.codigo, "", "",
                f"{d.descripcion}: {aviso}" if d.descripcion
                else _txt(aviso), ""))
    return filas


# ============================ caso de uso ================================ #
class EnvioDelRegistro:
    """R8-R10: valida el cuerpo, lee el periodo, los trabajadores del mes y
    sus incidencias (solo para los nombres, R19) y arma las filas. Sin
    `commit` ni llamadas al transfer ni a Sigrid (R9)."""

    def ejecutar(self, uow: UnitOfWork, anio: int, mes: int,
                 cuerpo: Any) -> ResultadoEnvio:
        pf, pisar, cero = validar_cuerpo(cuerpo)
        periodo_id, periodo = _periodo_o_error(uow, anio, mes)
        nombres = {t.ide: t.nombre
                   for t in uow.trabajadores.listar_para_periodo(periodo_id)}
        por_id: dict[int, tuple[int, Incidencia]] = {}
        for trabajador, lista in uow.incidencias.de_periodo(periodo_id).items():
            for inc in lista:
                if inc.id is not None:
                    por_id[inc.id] = (trabajador, inc)
        return ResultadoEnvio(
            periodo, filas_envio(pf, pisar, cero, nombres, por_id),
            filas_incidencias(pf, pisar, cero, nombres, por_id),
            hay_pruebas(pf))
