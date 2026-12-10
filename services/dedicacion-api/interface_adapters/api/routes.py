# interface_adapters/api/routes.py
"""Endpoints REST del servicio dedicacion-api."""
from __future__ import annotations

import logging
from collections.abc import Iterable
from datetime import datetime
from typing import Annotated, Any
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Body, Depends, Query, Response

from application.use_cases import (
    CambiarEstadoPeriodo,
    CambiarPartida,
    CompletarHasta100,
    CopiarPeriodoAnterior,
    CopiarTrabajadorAnterior,
    CrearObtenerPeriodo,
    DeshacerUltimaModificacion,
    GuardarAsignaciones,
    GuardarImportes,
    GuardarIncidencias,
    ListarEmpresas,
    ListarPeriodos,
    ListarTiposIncidencia,
    ObtenerCuadrante,
    ObtenerFilaTrabajador,
)
from application.envio_registro import EnvioDelRegistro, validar_cuerpo
from application.estado_partida import Marcas
from application.palabras_incidencia import palabras_por_codigo
from application.traer_sigrid import TraerDeSigrid
from config.settings import cargar_config
from domain.errors import (
    ErrorDominio,
    LineasInvalidas,
    ObraNoValida,
    TrabajadorNoValido,
)
from domain.models import EstadoPeriodo, FiltroEmpresa
from domain.permisos import autorizados_de, puede_cerrar_periodo
from interface_adapters.api.deps import (
    Contenedor,
    obtener_contenedor,
    obtener_usuario,
)
from interface_adapters.api.schemas import (
    AsignacionesIn,
    CompletarIn,
    CompletarOut,
    CopiaPeriodoOut,
    CopiaTrabajadorOut,
    CuadranteOut,
    EmpresaOut,
    EmpresasOut,
    FilaOut,
    ImportesIn,
    IncidenciasIn,
    PartidaIn,
    PeriodoCreadoOut,
    PeriodoIn,
    PeriodoOut,
    PropuestasOut,
    SyncOut,
    TipoIncidenciaOut,
    TraerSigridIn,
    TraerSigridOut,
    TiposIncidenciaOut,
    a_completar_out,
    a_copia_periodo_out,
    a_obra_out,
    a_periodo_out,
    a_resumen_out,
    a_sync_out,
    a_trabajador_out,
    a_traer_sigrid_out,
    lineas_a_dicts,
)

router = APIRouter(prefix="/api/v1")
logger = logging.getLogger(__name__)

Cont = Annotated[Contenedor, Depends(obtener_contenedor)]
Usuario = Annotated[str, Depends(obtener_usuario)]
#: Empresa elegida en el selector (F-024, R6). Sin ella, la por defecto
#: (`EMPRESA_IMPUTACION`); si no es un entero > 0, 422 sin tocar nada.
EmpresaQ = Annotated[int | None, Query(gt=0)]


def _tipos(contenedor: Contenedor) -> Any:
    """F-069 (R1): los tipos de cantidad del contenedor; uno sin ellos (los
    dobles de los tests de antes) es «ninguno», como hoy."""
    return getattr(contenedor, "importes", None) or {}


def _filtro(contenedor: Contenedor, empresa: int | None) -> FiltroEmpresa:
    """Filtro de la petición. `EMPRESA_IMPUTACION` es a la vez la por
    defecto y la empresa de las obras (D1 de F-034); separarlas mañana es
    cambiar solo esta función y `RegistroSigrid._filtro`."""
    empresa_imputacion = contenedor.settings.empresa_imputacion
    return FiltroEmpresa(empresa=empresa or empresa_imputacion,
                         por_defecto=empresa_imputacion,
                         empresa_obras=empresa_imputacion)


def _encolar(contenedor: Contenedor, anio: int, mes: int,
             trabajadores: Iterable[int] | None = None,
             ) -> tuple[bool, Marcas]:
    """F-055 (R29, R30, R37): encola las propuestas pendientes del periodo
    (o de `trabajadores`) y devuelve `propuestas_en_curso` y (F-057) las
    líneas del periodo que siguen en la cola, leídas DESPUÉS de encolar.
    Siempre tras cerrar la UoW de la ruta; si encolar falla, `(False, ∅)` y
    un log: la respuesta no cambia por ello.

    F-074 (R13, R14): las `Marcas` enteras (pendientes y no encontradas, de
    líneas y subfilas) de la misma foto, con `encolar_marcas`. Una cola sin
    él (la de antes de F-074, o un doble de los tests de rutas) da solo las
    pendientes de líneas, como hasta ahora."""
    pm = contenedor.propuestas_mes
    solo = None if trabajadores is None else list(trabajadores)
    try:
        encolar_marcas = getattr(pm, "encolar_marcas", None)
        if encolar_marcas is not None:
            return encolar_marcas(anio, mes, solo)
        en_curso, pendientes = pm.encolar(anio, mes, solo)
        return en_curso, Marcas(pendientes=frozenset(pendientes))
    except Exception:                               # noqa: BLE001
        logger.warning("[propuestas] no se pudieron encolar las de %02d/%s",
                       mes, anio, exc_info=True)
        return False, Marcas()


def _entero_opcional(valor: Any, campo: str,
                     error: type[ErrorDominio]) -> int | None:
    """Un campo opcional del cuerpo como entero (F-050, review 3; F-056): un
    `"694"` de texto o un `694.0` valen como `694`, y `0` o un negativo son
    enteros. Lo que no es un entero (texto, decimales, booleano, lista,
    infinito) lanza `error`, que es 422 sin analizar ni escribir."""
    if valor is None:
        return None
    try:
        if isinstance(valor, bool) or (isinstance(valor, float)
                                       and not valor.is_integer()):
            raise ValueError
        return int(valor)
    except (TypeError, ValueError):
        raise error(f"{campo} no es un entero: {valor!r}") from None


def _obra_ide(valor: Any) -> int | None:
    """`obra_ide` del cuerpo del preflight (F-050, M2 punto 5)."""
    return _entero_opcional(valor, "obra_ide", ObraNoValida)


def _trabajador_ide(valor: Any) -> int | None:
    """`trabajador_ide` del cuerpo del registro (F-056): sin validar, un `0`,
    `""` o `false` quitaba el filtro y `ejecutar` registraba el mes entero."""
    return _entero_opcional(valor, "trabajador_ide", TrabajadorNoValido)


def _trabajador_ides(valor: Any, trabajador_ide: int | None
                     ) -> list[int] | None:
    """`trabajador_ides` del cuerpo del registro (F-078, R2-R4): el
    paquete. `None` si no viene; si no, una lista NO vacía de enteros (cada
    uno como `trabajador_ide`, sin `null` dentro), sin repetidos y en su
    orden. Una lista vacía, un elemento que no es entero o la lista junto a
    un `trabajador_ide` no nulo son 422: un paquete mal formado nunca
    registra el mes entero."""
    if valor is None:
        return None
    if not isinstance(valor, list) or not valor:
        raise TrabajadorNoValido(
            f"trabajador_ides no es una lista no vacía de enteros: {valor!r}")
    if trabajador_ide is not None:
        raise TrabajadorNoValido(
            "trabajador_ides no se admite junto a trabajador_ide")
    ides: list[int] = []
    for x in valor:
        # `None` dentro no es «sin filtro» (`_entero_opcional` lo admite).
        if x is None:
            raise TrabajadorNoValido(
                f"trabajador_ides lleva un elemento nulo: {valor!r}")
        ide = _entero_opcional(x, "trabajador_ides (elemento)",
                               TrabajadorNoValido)
        if ide not in ides:
            ides.append(ide)
    return ides


# --------------------------- Salud ------------------------------------
@router.get("/health", tags=["salud"])
def health(contenedor: Cont) -> dict[str, Any]:
    return {
        "ok": True,
        "service": contenedor.settings.service_name,
        "version": contenedor.settings.service_version,
        "sigrid_configurado": contenedor.settings.sigrid_configurado,
    }


# --------------------------- Sincronización ---------------------------
@router.post("/sync", response_model=SyncOut, tags=["sync"])
def sincronizar(contenedor: Cont) -> SyncOut:
    with contenedor.uow() as uow:
        resultado = contenedor.sync_pipeline.ejecutar(uow)
    # F-055 (R29, R32): tras el éxito, olvida «sin propuesta» y lanza las
    # propuestas de cada periodo ABIERTO (no se espera).
    contenedor.propuestas_mes.tras_sync()
    return a_sync_out(resultado)


@router.get("/sync/preview", tags=["sync"])
def preview_sync(contenedor: Cont) -> dict[str, Any]:
    return contenedor.preview_sync.ejecutar()


# --------------------------- Empresas ---------------------------------
@router.get("/empresas", response_model=EmpresasOut, tags=["empresas"])
def listar_empresas(contenedor: Cont) -> EmpresasOut:
    """Empresas del selector y la por defecto (F-024 R1); nombre y baja del
    catálogo de Sigrid sincronizado (F-032)."""
    caso = ListarEmpresas(contenedor.settings.empresa_imputacion)
    with contenedor.uow() as uow:
        por_defecto, empresas = caso.ejecutar(uow)
    return EmpresasOut(
        por_defecto=por_defecto,
        empresas=[EmpresaOut(empresa=e.numero, nombre=e.nombre, de_baja=e.de_baja)
                  for e in empresas],
    )


# --------------------------- Incidencias ------------------------------
@router.get("/incidencias", response_model=TiposIncidenciaOut,
            tags=["incidencias"])
def listar_incidencias(contenedor: Cont) -> TiposIncidenciaOut:
    """Catálogo del desplegable de incidencias (F-030, R6): las activas por
    orden de letra, sincronizadas de `auxhor`. Cada una con sus palabras
    extra y la posición de su entrada en `config.yaml` (F-061)."""
    with contenedor.uow() as uow:
        tipos = ListarTiposIncidencia().ejecutar(uow)
    extra = palabras_por_codigo(
        cargar_config()["sync"]["incidencias"].get("palabras_extra"))
    salida = []
    for t in tipos:
        orden, palabras = extra.get(t.codigo, (None, []))
        salida.append(TipoIncidenciaOut(
            codigo=t.codigo, letra=t.letra, nombre=t.nombre,
            palabras=palabras, orden_busqueda=orden))
    return TiposIncidenciaOut(incidencias=salida)


# --------------------------- Periodos ---------------------------------
@router.get("/periodos", tags=["periodos"])
def listar_periodos(contenedor: Cont) -> dict[str, list[PeriodoOut]]:
    with contenedor.uow() as uow:
        periodos = ListarPeriodos().ejecutar(uow)
    return {"periodos": [a_periodo_out(p) for p in periodos]}


@router.post("/periodos", response_model=PeriodoCreadoOut, tags=["periodos"])
def crear_periodo(payload: PeriodoIn, contenedor: Cont) -> PeriodoCreadoOut:
    with contenedor.uow() as uow:
        periodo, creado = CrearObtenerPeriodo().ejecutar(
            uow, payload.anio, payload.mes
        )
    return PeriodoCreadoOut(
        anio=periodo.anio, mes=periodo.mes, estado=periodo.estado.value, creado=creado
    )


def _autorizados(contenedor: Contenedor) -> frozenset[str]:
    """F-046 (R1): los autorizados a cerrar y reabrir, leídos de los
    `settings` en cada petición (`USUARIOS_CIERRE_PERIODO`)."""
    return autorizados_de(contenedor.settings.usuarios_cierre_periodo)


@router.post("/periodos/{anio}/{mes}/cerrar", response_model=PeriodoOut,
             tags=["periodos"])
def cerrar_periodo(anio: int, mes: int, contenedor: Cont,
                   usuario: Usuario) -> PeriodoOut:
    """F-046: solo los autorizados (`#regla-cierre`); el resto, 403."""
    with contenedor.uow() as uow:
        periodo = CambiarEstadoPeriodo().ejecutar(
            uow, anio, mes, EstadoPeriodo.CERRADO, usuario,
            _autorizados(contenedor)
        )
    return a_periodo_out(periodo)


@router.post("/periodos/{anio}/{mes}/reabrir", response_model=PeriodoOut,
             tags=["periodos"])
def reabrir_periodo(anio: int, mes: int, contenedor: Cont,
                    usuario: Usuario) -> PeriodoOut:
    """F-046: solo los autorizados (`#regla-cierre`); el resto, 403."""
    with contenedor.uow() as uow:
        periodo = CambiarEstadoPeriodo().ejecutar(
            uow, anio, mes, EstadoPeriodo.ABIERTO, usuario,
            _autorizados(contenedor)
        )
    return a_periodo_out(periodo)


@router.post("/periodos/{anio}/{mes}/copiar-anterior",
             response_model=CopiaPeriodoOut, tags=["periodos"])
def copiar_periodo_anterior(
    anio: int, mes: int, contenedor: Cont, usuario: Usuario,
    empresa: EmpresaQ = None,
) -> CopiaPeriodoOut:
    filtro = _filtro(contenedor, empresa)
    with contenedor.uow() as uow:
        resultado = CopiarPeriodoAnterior(_tipos(contenedor)).ejecutar(
            uow, anio, mes, usuario, filtro=filtro
        )
    return a_copia_periodo_out(resultado).model_copy(
        update={"propuestas_en_curso": _encolar(contenedor, anio, mes)[0]})


# --------------------------- Cuadrante --------------------------------
@router.get("/periodos/{anio}/{mes}/cuadrante", response_model=CuadranteOut,
            tags=["cuadrante"])
def obtener_cuadrante(
    anio: int, mes: int, contenedor: Cont, usuario: Usuario,
    empresa: EmpresaQ = None,
) -> CuadranteOut:
    """`puede_deshacer` de cada fila es el del usuario que pregunta (F-027),
    y `puede_cerrar_periodo`, también (F-046, R16).
    Un periodo ABIERTO encola sus propuestas pendientes (F-055, R29) y
    publica `propuestas_en_curso`; no las espera (R30)."""
    filtro = _filtro(contenedor, empresa)
    with contenedor.uow() as uow:
        cuadrante = ObtenerCuadrante().ejecutar(uow, anio, mes, filtro,
                                                usuario=usuario)
    en_curso, marcas = _encolar(contenedor, anio, mes)
    return CuadranteOut(
        propuestas_en_curso=en_curso,
        # F-046 (R16): la misma regla que cerrar y reabrir.
        puede_cerrar_periodo=puede_cerrar_periodo(
            usuario, _autorizados(contenedor)),
        periodo=a_periodo_out(cuadrante.periodo),
        empresa=cuadrante.empresa,
        obras=[a_obra_out(o) for o in cuadrante.obras],
        trabajadores=[
            a_trabajador_out(f, filtro.empresa_obras,
                             tipos=_tipos(contenedor), marcas=marcas)
            for f in cuadrante.filas
        ],
        resumen=a_resumen_out(cuadrante.resumen),
    )


@router.get("/periodos/{anio}/{mes}/propuestas", response_model=PropuestasOut,
            response_model_exclude_unset=True, tags=["cuadrante"])
def propuestas_del_mes(anio: int, mes: int,
                       contenedor: Cont) -> PropuestasOut:
    """F-055 (R35): si hay propuestas en curso y las automáticas con
    propuesta guardada del periodo; F-057: las líneas que siguen en la cola
    (`pendientes`). Solo lee."""
    with contenedor.uow() as uow:
        return PropuestasOut(**contenedor.propuestas_mes.estado(uow, anio,
                                                                mes))


@router.put(
    "/periodos/{anio}/{mes}/trabajadores/{trabajador_ide}/incidencias",
    response_model=FilaOut,
    tags=["cuadrante"],
)
def guardar_incidencias(
    anio: int,
    mes: int,
    trabajador_ide: int,
    payload: IncidenciasIn,
    contenedor: Cont,
    usuario: Usuario,
    empresa: EmpresaQ = None,
) -> FilaOut:
    """F-030 (R17-R19): sustituye las incidencias del trabajador; responde
    como el PUT de asignaciones."""
    filtro = _filtro(contenedor, empresa)
    with contenedor.uow() as uow:
        fila, resumen = GuardarIncidencias().ejecutar(
            uow, anio, mes, trabajador_ide,
            [i.model_dump() for i in payload.incidencias], usuario,
            filtro=filtro,
        )
    en_curso, marcas = _encolar(contenedor, anio, mes, [trabajador_ide])
    return FilaOut(
        trabajador=a_trabajador_out(fila, filtro.empresa_obras,
                                    tipos=_tipos(contenedor),
                                    marcas=marcas),
        resumen=a_resumen_out(resumen),
        propuestas_en_curso=en_curso,
    )


@router.put(
    "/periodos/{anio}/{mes}/trabajadores/{trabajador_ide}/asignaciones",
    response_model=FilaOut,
    tags=["cuadrante"],
)
def guardar_asignaciones(
    anio: int,
    mes: int,
    trabajador_ide: int,
    payload: AsignacionesIn,
    contenedor: Cont,
    usuario: Usuario,
    empresa: EmpresaQ = None,
) -> FilaOut:
    filtro = _filtro(contenedor, empresa)
    with contenedor.uow() as uow:
        fila, resumen = GuardarAsignaciones().ejecutar(
            uow, anio, mes, trabajador_ide, lineas_a_dicts(payload), usuario,
            filtro=filtro,
        )
    en_curso, marcas = _encolar(contenedor, anio, mes, [trabajador_ide])
    return FilaOut(
        trabajador=a_trabajador_out(fila, filtro.empresa_obras,
                                    tipos=_tipos(contenedor),
                                    marcas=marcas),
        resumen=a_resumen_out(resumen),
        propuestas_en_curso=en_curso,
    )


@router.put(
    "/periodos/{anio}/{mes}/trabajadores/{trabajador_ide}/importes",
    response_model=FilaOut,
    tags=["cuadrante"],
)
def guardar_importes(
    anio: int,
    mes: int,
    trabajador_ide: int,
    payload: ImportesIn,
    contenedor: Cont,
    usuario: Usuario,
    empresa: EmpresaQ = None,
) -> FilaOut:
    """F-069 (R4-R7): sustituye la cantidad y el comentario de los
    vinculados de cantidad que llegan (`null` borra; lo que no llega no se
    toca); responde como el PUT de asignaciones. 422 si algo no vale, sin
    guardar nada; 404 sin periodo; 409 cerrado."""
    filtro = _filtro(contenedor, empresa)
    with contenedor.uow() as uow:
        fila, resumen = GuardarImportes(_tipos(contenedor)).ejecutar(
            uow, anio, mes, trabajador_ide,
            [i.model_dump() for i in payload.importes], usuario,
            filtro=filtro,
        )
    en_curso, marcas = _encolar(contenedor, anio, mes, [trabajador_ide])
    return FilaOut(
        trabajador=a_trabajador_out(fila, filtro.empresa_obras,
                                    tipos=_tipos(contenedor),
                                    marcas=marcas),
        resumen=a_resumen_out(resumen),
        propuestas_en_curso=en_curso,
    )


@router.get(
    "/periodos/{anio}/{mes}/trabajadores/{trabajador_ide}/partidas",
    tags=["cuadrante"],
)
def partidas_de_linea(
    anio: int,
    mes: int,
    trabajador_ide: int,
    obra_ide: int,
    contenedor: Cont,
    es_postventa: bool = False,
    empresa: EmpresaQ = None,
    vinculado_ide: Annotated[int | None, Query(gt=0)] = None,
) -> dict[str, Any]:
    """Catálogo con el mayor de cada partida, propuesta, elegida y botón
    preelegido (`ambito`) de UNA línea (F-050, R17). Lo calcula el
    transfer; si no responde, 502 y el cuadrante sigue igual. F-044 (R8):
    con `vinculado_ide`, los de la subfila de ese vinculado."""
    filtro = _filtro(contenedor, empresa)
    extra = {} if vinculado_ide is None else {"vinculado_ide": vinculado_ide}
    with contenedor.uow() as uow:
        return contenedor.partidas_linea.ejecutar(
            uow, anio, mes, trabajador_ide, obra_ide, es_postventa,
            empresa_obras=filtro.empresa_obras, **extra,
        )


@router.put(
    "/periodos/{anio}/{mes}/trabajadores/{trabajador_ide}/partida",
    response_model=FilaOut,
    tags=["cuadrante"],
)
def cambiar_partida(
    anio: int,
    mes: int,
    trabajador_ide: int,
    payload: PartidaIn,
    contenedor: Cont,
    usuario: Usuario,
    empresa: EmpresaQ = None,
) -> FilaOut:
    """Cambia la partida elegida de UNA línea y deja un evento `PARTIDA`
    (F-050, R13). `partida` nula = automática. F-044 (R8): con
    `vinculado_ide`, la de esa subfila (evento `PARTIDA_VINCULADO`)."""
    filtro = _filtro(contenedor, empresa)
    # F-074 (R15): al cambiar la del titular, sus subfilas salen de la
    # memoria de «sin propuesta» antes de encolar (una cola sin esa memoria,
    # nada que olvidar).
    with contenedor.uow() as uow:
        fila, resumen = CambiarPartida(al_borrar_subfilas=getattr(
            contenedor.propuestas_mes, "olvidar_subfilas", None)).ejecutar(
            uow, anio, mes, trabajador_ide, payload.obra_ide,
            payload.es_postventa,
            payload.partida.model_dump() if payload.partida else None,
            usuario, filtro=filtro, vinculado_ide=payload.vinculado_ide,
        )
    en_curso, marcas = _encolar(contenedor, anio, mes, [trabajador_ide])
    return FilaOut(
        trabajador=a_trabajador_out(fila, filtro.empresa_obras,
                                    tipos=_tipos(contenedor),
                                    marcas=marcas),
        resumen=a_resumen_out(resumen),
        propuestas_en_curso=en_curso,
    )


@router.post(
    "/periodos/{anio}/{mes}/trabajadores/{trabajador_ide}/deshacer",
    response_model=FilaOut,
    tags=["cuadrante"],
)
def deshacer(
    anio: int, mes: int, trabajador_ide: int, contenedor: Cont, usuario: Usuario,
    empresa: EmpresaQ = None,
) -> FilaOut:
    filtro = _filtro(contenedor, empresa)
    with contenedor.uow() as uow:
        fila, resumen = DeshacerUltimaModificacion().ejecutar(
            uow, anio, mes, trabajador_ide, usuario, filtro=filtro
        )
    en_curso, marcas = _encolar(contenedor, anio, mes, [trabajador_ide])
    return FilaOut(
        trabajador=a_trabajador_out(fila, filtro.empresa_obras,
                                    tipos=_tipos(contenedor),
                                    marcas=marcas),
        resumen=a_resumen_out(resumen),
        propuestas_en_curso=en_curso,
    )


@router.post(
    "/periodos/{anio}/{mes}/trabajadores/{trabajador_ide}/copiar-anterior",
    response_model=CopiaTrabajadorOut,
    tags=["cuadrante"],
)
def copiar_trabajador_anterior(
    anio: int, mes: int, trabajador_ide: int, contenedor: Cont, usuario: Usuario,
    empresa: EmpresaQ = None,
) -> CopiaTrabajadorOut:
    filtro = _filtro(contenedor, empresa)
    with contenedor.uow() as uow:
        fila, resumen, origen, omitidas = CopiarTrabajadorAnterior(
            _tipos(contenedor)).ejecutar(
            uow, anio, mes, trabajador_ide, usuario, filtro=filtro
        )
    en_curso, marcas = _encolar(contenedor, anio, mes, [trabajador_ide])
    return CopiaTrabajadorOut(
        trabajador=a_trabajador_out(fila, filtro.empresa_obras,
                                    tipos=_tipos(contenedor),
                                    marcas=marcas),
        resumen=a_resumen_out(resumen),
        periodo_origen=a_periodo_out(origen) if origen else None,
        lineas_omitidas_obra_inactiva=omitidas,
        propuestas_en_curso=en_curso,
    )


@router.post(
    "/periodos/{anio}/{mes}/completar",
    response_model=CompletarOut,
    tags=["cuadrante"],
)
def completar_lote(
    anio: int,
    mes: int,
    payload: CompletarIn,
    contenedor: Cont,
    usuario: Usuario,
    empresa: EmpresaQ = None,
) -> CompletarOut:
    """Completa hasta el 100 % en la obra destino a los trabajadores del
    lote, en una transacción (F-029, docs/ARCHITECTURE.md#regla-completar).
    No registra en Sigrid ni llama al transfer."""
    filtro = _filtro(contenedor, empresa)
    with contenedor.uow() as uow:
        resultados, resumen = CompletarHasta100().ejecutar(
            uow, anio, mes, payload.trabajadores, payload.obra_ide,
            payload.es_postventa, usuario, filtro=filtro,
        )
    return a_completar_out(resultados, resumen).model_copy(update={
        "propuestas_en_curso": _encolar(contenedor, anio, mes,
                                        payload.trabajadores)[0]})


# ------------------- Traer de Sigrid (F-054, parte A) -----------------
@router.post(
    "/periodos/{anio}/{mes}/traer-sigrid",
    response_model=TraerSigridOut,
    tags=["sigrid"],
)
def traer_sigrid(
    anio: int,
    mes: int,
    contenedor: Cont,
    usuario: Usuario,
    payload: TraerSigridIn | None = None,
    empresa: EmpresaQ = None,
) -> TraerSigridOut:
    """Compara el cuadrante con lo que ya hay en los partes de Sigrid y
    escribe solo las entradas de `aceptar` (F-054, R18-R27;
    docs/ARCHITECTURE.md#regla-traer-sigrid). Sin `aceptar`, nada se
    escribe. Lee Sigrid a través del transfer; no escribe en Sigrid."""
    filtro = _filtro(contenedor, empresa)
    aceptar = [a.model_dump() for a in (payload.aceptar if payload else [])]
    caso: TraerDeSigrid = contenedor.traer_sigrid
    with contenedor.uow() as uow:
        resultado = caso.ejecutar(uow, anio, mes, usuario, filtro=filtro,
                                  aceptar=aceptar)
    # R26: las propuestas, solo de los trabajadores escritos.
    en_curso = (_encolar(contenedor, anio, mes, resultado.tocados)[0]
                if resultado.tocados else False)
    return a_traer_sigrid_out(resultado).model_copy(
        update={"propuestas_en_curso": en_curso})


# --------------------------- Export -----------------------------------
@router.get("/periodos/{anio}/{mes}/export.xlsx", tags=["export"])
def exportar(
    anio: int, mes: int, contenedor: Cont, usuario: Usuario,
    empresa: EmpresaQ = None,
) -> Response:
    filtro = _filtro(contenedor, empresa)
    with contenedor.uow() as uow:
        # F-087: todos los comentarios del mes, haya subfilas o no.
        cuadrante = ObtenerCuadrante().ejecutar(
            uow, anio, mes, filtro, usuario=usuario, todos_los_importes=True)
    contenido = contenedor.exporter.exportar(cuadrante.periodo, cuadrante.filas)
    plantilla = cargar_config()["export"]["nombre_fichero"]
    nombre = plantilla.format(anio=anio, mes=mes, empresa=cuadrante.empresa)
    return Response(
        content=contenido,
        media_type=(
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        ),
        headers={"Content-Disposition": f'attachment; filename="{nombre}"'},
    )


_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def _ahora_madrid() -> datetime:
    """F-088 (R8, D7): la fecha y hora de Madrid al recibir la petición; los
    tests la sustituyen."""
    return datetime.now(ZoneInfo("Europe/Madrid"))


@router.post("/periodos/{anio}/{mes}/registro/enviado.xlsx", tags=["export"])
def exportar_envio(
    anio: int, mes: int, contenedor: Cont,
    payload: Any = Body(default=None), empresa: EmpresaQ = None,
) -> Response:
    """F-088: el Excel de lo que el modal manda a registrar (el `pf` del
    preflight y las casillas), con las hojas «Incidencias» y «Se envía a
    registrar». Solo lo pinta: no llama al transfer, ni a Sigrid, ni al
    registro, y no escribe en PostgreSQL (R9); solo lee los nombres del mes.
    Un cuerpo que no vale es 422 sin abrir la base (R10)."""
    validar_cuerpo(payload)          # R10: antes de abrir la base
    filtro = _filtro(contenedor, empresa)
    momento = _ahora_madrid()
    caso = EnvioDelRegistro()
    with contenedor.uow() as uow:
        resultado = caso.ejecutar(uow, anio, mes, payload)
    contenido = contenedor.exporter_registro.exportar(
        resultado.periodo, momento, resultado.pruebas, resultado.envio,
        resultado.incidencias)
    plantilla = cargar_config()["export"]["nombre_fichero_registro"]
    nombre = plantilla.format(anio=anio, mes=mes, empresa=filtro.empresa,
                              momento=f"{momento:%Y%m%d-%H%M%S}")
    return Response(
        content=contenido, media_type=_XLSX,
        headers={"Content-Disposition": f'attachment; filename="{nombre}"'},
    )


# Referencia usada solo para tipado en tiempo de análisis.
_ = ObtenerFilaTrabajador


# ----------------------- Registro en Sigrid ---------------------------
@router.post("/periodos/{anio}/{mes}/registro/preflight", tags=["sigrid"])
def registro_preflight(anio: int, mes: int, contenedor: Cont,
                       payload: dict = Body(default={}),
                       empresa: EmpresaQ = None) -> dict[str, Any]:
    """Analiza qué se registraría (no escribe). Admite `trabajador_ide`
    para el registro de una sola línea, `obra_ide` para analizar solo esa
    obra (F-050: el modal tras cambiar una partida) y `overrides` de
    partida. La empresa llega por query, como en el resto de rutas del
    periodo (F-024). `trabajador_ide` se valida antes de nada (F-056), y
    `trabajador_ides` (el paquete, F-078) justo después."""
    trabajador_ide = _trabajador_ide(payload.get("trabajador_ide"))
    trabajador_ides = _trabajador_ides(payload.get("trabajador_ides"),
                                       trabajador_ide)
    filtro = _filtro(contenedor, empresa)
    overrides = {int(k): int(v) for k, v in
                 (payload.get("overrides") or {}).items()}
    return contenedor.registro_sigrid.preflight(
        anio, mes, overrides,
        trabajador_ide=trabajador_ide, **_paquete(trabajador_ides),
        empresa=filtro.empresa, obra_ide=_obra_ide(payload.get("obra_ide")))


@router.post("/periodos/{anio}/{mes}/registro/ejecutar", tags=["sigrid"])
def registro_ejecutar(anio: int, mes: int, contenedor: Cont,
                      payload: dict = Body(default={}),
                      empresa: EmpresaQ = None) -> dict[str, Any]:
    """Escribe en Sigrid vía porcentajes-transfer y deja la traza, con la
    empresa elegida (F-024). `trabajador_ide` se valida antes de nada
    (F-056): un valor que no es entero es 422 y no se escribe. Lo mismo
    `trabajador_ides`, el paquete (F-078)."""
    trabajador_ide = _trabajador_ide(payload.get("trabajador_ide"))
    trabajador_ides = _trabajador_ides(payload.get("trabajador_ides"),
                                       trabajador_ide)
    filtro = _filtro(contenedor, empresa)
    overrides = {int(k): int(v) for k, v in
                 (payload.get("overrides") or {}).items()}
    return contenedor.registro_sigrid.ejecutar(
        anio, mes, pisar_claves=list(payload.get("pisar_claves") or []),
        overrides=overrides, usuario=str(payload.get("usuario") or "local"),
        trabajador_ide=trabajador_ide, **_paquete(trabajador_ides),
        empresa=filtro.empresa,
        # F-054 (R35): las sobrantes confirmadas, tal como las publicó el
        # preflight; sin ellas, como hoy.
        sobrantes_a_cero=_sobrantes_a_cero(payload.get("sobrantes_a_cero")))


def _paquete(trabajador_ides: list[int] | None) -> dict[str, Any]:
    """F-078 (R5): sin paquete, la llamada al registro de hoy (sin la
    clave); con él, `trabajador_ides`."""
    if trabajador_ides is None:
        return {}
    return {"trabajador_ides": trabajador_ides}


def _sobrantes_a_cero(valor: Any) -> list[dict] | None:
    """F-054 (R35): una lista de objetos con su `hmores_ide` entero; otra
    cosa es 422 sin escribir nada."""
    if valor is None:
        return None
    if not isinstance(valor, list) or not all(
            isinstance(x, dict) and isinstance(x.get("hmores_ide"), int)
            and not isinstance(x.get("hmores_ide"), bool) for x in valor):
        raise LineasInvalidas(
            "sobrantes_a_cero debe ser una lista de líneas con hmores_ide")
    return valor
