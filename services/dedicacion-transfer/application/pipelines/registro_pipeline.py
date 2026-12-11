# application/pipelines/registro_pipeline.py
"""Pipeline de registro de PORCENTAJES en los partes de trabajo de Sigrid.

Orquesta las reglas; no las enuncia. La fuente normativa es
`docs/ARCHITECTURE.md` § Semántica de dominio imprescindible.

Pasos (el preflight ejecuta 0-8; la escritura, 0-10):

  0. EMPRESA de la petición y OBRA DE ORIGEN, en los dos modos
     (ARCHITECTURE.md#regla-empresa). Sin empresa, o con la obra en otra
     empresa, todas las líneas salen omitidas aquí, sin seguir.
  1. Resolver los DESTINOS: la obra normal (en pruebas, la de pruebas) y,
     si hay líneas de postventa, la obra de postventa como destino, SIN
     casar su partida (F-074: la trae cada línea, casada en el sync;
     ARCHITECTURE.md#regla-p5), todas en la empresa de la petición.
  2. El RECURSO de cada línea es el que manda la API (`recurso_ide`); el
     transfer no lo elige ni lee `res.conide`
     (ARCHITECTURE.md#regla-recurso). Sin él, la regla omite la línea.
  3. Cargar los tipos de hora de los recursos implicados (reshor).
  4. Aplicar las REGLAS de la línea (ARCHITECTURE.md#regla-p1 … #regla-p3,
     #regla-p5). La línea que trae `var_paride` (una entrada VAR del
     cuadrante) va a esa partida o se omite, antes del override manual
     (ARCHITECTURE.md#regla-var). F-074: cada línea va a su partida
     DEFINIDA (la elegida, la fija VAR o la `propuesta_*` guardada; en
     postventa, la de su obra), validada por `ide` en una sola lectura por
     petición; si no vale, se omite nombrándola (`partida_no_valida`). Sin
     definida, la de obra normal va a la Regla C (sin partida, a confirmar)
     y la de postventa se omite con su motivo. Sin lecturas de presupuesto,
     historial ni cuentas: la PROPUESTA (`proponer`) solo corre en segundo
     plano (ARCHITECTURE.md#regla-partida).
  4 bis. CUENTA ANALÍTICA de cada acción `escribir` en el centro de su obra
     destino (ARCHITECTURE.md#regla-analitica): la del recurso y, si no da,
     la de la partida de coste. Una lectura de partidas por petición y una
     de cuentas por centro, sin `try`: si fallan, la petición falla.
  5. Elegir el parte de cada DESTINO+MES entre TODOS los del periodo
     (ARCHITECTURE.md#regla-analitica): el En registro de mayor `ide`; si
     no hay ninguno, uno nuevo (complementario si hay cerrados) con el
     código de la empresa de la obra.
  6. Idempotencia por synckey ('porcentajes:{id}') -> ya_registrado, en
     cualquier parte, también cerrado.
  6 bis. CONFLICTOS de línea SIN PARTIDA, por línea
     (ARCHITECTURE.md#regla-sin-partida) -> confirmar la imputación sin
     partida. Van los PRIMEROS: los otros dos avisos dan por hecho que esa
     línea se escribe.
  7. CONFLICTOS de pisado, por identidad de la línea
     (ARCHITECTURE.md#regla-conflicto), contra las líneas de TODOS los
     partes del periodo -> confirmar pisado; si choca con un parte
     CERRADO, la acción se omite (`parte_cerrado`).
  7 bis. CONFLICTOS de sobrecarga, por jornada del recurso en el parte
     (ARCHITECTURE.md#regla-capacidad) -> confirmar escritura. Van DESPUÉS
     de los de pisado: su cifra ya presupone que el pisado ocurre.
  8. (fin del preflight)

  Las INCIDENCIAS de la petición (F-030, ARCHITECTURE.md#regla-incidencia)
  se deciden tras el paso 4 con `reglas_incidencias` y comparten con las
  líneas la empresa (paso 0), las horas (paso 3), la validación de la
  partida, la cuenta analítica (4 bis), el parte (5), el modo pruebas y el
  alta (9); NO entran en los pasos 6 bis, 7 ni 7 bis (R28). Antes del
  paso 5, F-062 (`rachas.py`): UNA lectura de las `CI*`/`CIZ` en ventana
  (`incidencias_en_ventana`) y la racha de cada cadena del mes, los cierres
  del mes anterior y «no coincide». Sin incidencias, todo es como antes.
  9. Crear los partes que falten (alta protegida, releer el periodo y,
     si no aparece uno En registro, UN reintento con otro código).
 10. EDITAR en su sitio la línea al 0 % de cada acción (`linea_cero`) y
     el choque de cada pisado confirmado, poner a 0 los choques que sobran
     e insertar el resto (por lotes), tras releer lo que se va a tocar;
     nunca un DELETE (ARCHITECTURE.md#regla-cero, F-051).
"""
from __future__ import annotations

import logging
import time
import unicodedata
from dataclasses import asdict
from datetime import datetime, timezone
from typing import Optional

from application.pipelines.registro_vinculados import (
    EscrituraVinculados, PasoVinculados, motivo_de_conflicto,
)
from application.services.texto_linea import (
    PREFIJO_NUESTRAS, anotar_tex, hay_comentarios, tex_a_actualizar, tex_de,
)
from application.services.reglas_vinculados import decidir_vinculados
from application.services.cuenta_analitica import (
    origen_subcuenta, resolver_cuenta, subcuenta_de_linea,
)
from application.services.delegacion import (
    AVISO_ALTA_DELEGACION, AVISO_SIN_PARTIDA_DELEG,
    MOTIVO_PARTIDA_NO_DELEGACION, MOTIVO_SIN_MENSUAL, MOTIVO_SIN_OBRA_DELEG,
    SYNCKEY_PARTE_DELEGACION, AjustesDelegacion, ajustes_de, es_delegado,
    es_partida_de_delegacion, parte_de_delegacion, partida_de_delegacion,
    sin_partes_de_delegacion,
    solo_delegacion_en_registro, tipo_de,
)
from application.services.estado_parte import (
    aviso_de_parte, elegir_parte, motivo_choque, nombre_estado,
)
from application.services.partida_definida import (
    MOTIVO_PROPUESTA_NO_VALIDA, MOTIVO_PROPUESTA_PV_NO_VALIDA,
    MOTIVO_PV_SIN_DEFINIDA, motivo_sin_propuesta,
)
from application.services.partida_resolver import construir_catalogo
from application.services.posiciones import (
    Bloque,
    ancla_persona,
    clave_persona,
    colocar,
)
from application.services.propuesta_partida import (
    MOTIVO_PARTIDA_NO_HOJA, Propuesta, catalogo, mayor_inicial,
    proponer_partida, ventana,
)
from application.services.rachas import (
    MOTIVO_CIERRE_PENDIENTE, cierres_mes_anterior, decidir_peticion,
    lectura_de_peticion, mes_anterior, no_coincide, obras_de_m1,
    rachas_de_designados,
)
from application.services.reglas_incidencias import (
    CODIGO_FIN, MOTIVO_INC_CAMBIADA, MOTIVO_INC_SIN_CODIGO,
    decidir_incidencia, no_editar_el_par, sigue_editable, synckey_incidencia,
)
from application.services.reglas_porcentajes import (
    AVISO_LINEA_CERO, AVISO_QUEDAN_A_CERO, AVISO_SIN_PARTIDA,
    MOTIVO_EMPRESA_OBRA, MOTIVO_LINEA_CAMBIADA, MOTIVO_PARTIDA_PV_NO_HOJA,
    MOTIVO_SIN_PARTIDA, MOTIVO_SOBRECARGA, ReglasPorcentajes, clave_conflicto, clave_sin_partida,
    clave_sobrecarga, criterio_choque, emparejar_ceros, empresa_de_peticion,
    es_de_la_hora, es_linea_mensual, es_nuestra_de_otra, evaluar_capacidad,
    pisables_al_cero, repartir_choques, sin_partida, synckey_tras_editar,
)
from application.services.universo_postventa import (
    cargar_catalogo_postventa, casar_postventa, obra_de_postventa,
)
from application.services.universo_var import (
    MOTIVO_VAR_POSTVENTA, cargar_catalogo_var, partida_var_de,
)
from domain.models.registro_models import (
    AccionIncidencia, AccionLinea, AccionVinculado, Conflicto, ContextoRachas,
    IncidenciaEntrada, LineaEntrada,
    ObraEntrada, ParteDestino, ParteSigrid, Preflight, ResultadoRegistro,
    VinculadoEntrada,
)
from infrastructure.sigrid.sigrid_write_client import (
    medir_lecturas, synckey_de,
)

logger = logging.getLogger(__name__)

#: Reloj del resumen del preflight (aparte para poder fijarlo en los tests).
_ahora = time.perf_counter


def _norm(texto: Optional[str]) -> str:
    plano = unicodedata.normalize("NFD", texto or "")
    sin = "".join(c for c in plano if unicodedata.category(c) != "Mn")
    return " ".join(sin.lower().split())


def _sumar_aviso(a: AccionLinea, *textos: str | None) -> None:
    """Suma textos al `aviso` de la acción, que es lo que pinta el front
    (F-037 R6): nunca sustituye al que ya traía."""
    partes = [x for x in (a.aviso, *textos) if x]
    a.aviso = " · ".join(partes) if partes else None


def _fila(ls) -> dict:
    """F-051 (R18): todo lo que tiene una línea que se va a tocar."""
    return {"can": ls.can, "pre": ls.pre, "tot": ls.tot,
            "horide": ls.horide, "hora_codigo": ls.hora_codigo,
            "paride": ls.paride, "caaide": ls.caaide,
            "fecha_int": ls.fecha_int, "synckey": ls.synckey, "tex": ls.tex}


def _fila_incidencia(ls) -> dict:
    """Anexo R30 (R46; obs. 4 de la review 2): TODO lo leído en R45 de una
    línea de incidencia cuya `fec` se edita: lo de `_fila` (sin cambiar el
    log de F-051) más recurso, parte, su estado y si tiene enlaces."""
    return {**_fila(ls), "reside": ls.reside, "hmoide": ls.hmoide,
            "est": ls.parte_est, "enlazada": ls.enlazada}


def _traza(que: str, registro_id: int, ls, despues: dict) -> dict:
    """F-051 (R18): el log y la entrada de `editadas`/`a_cero` de una
    línea, con lo que tenía y lo que queda (para que F-033 la deshaga). Se
    escribe ANTES de enviar la sentencia: si la escritura falla a medias,
    el log ya dice qué se iba a tocar."""
    t = {"registro_id": registro_id, "ide": ls.ide, "hmoide": ls.hmoide,
         "parte_cod": ls.parte_cod, "antes": _fila(ls), "despues": despues}
    logger.info("[registro] %s ide=%s parte=%s registro=%s antes=%s "
                "despues=%s", que, ls.ide, ls.parte_cod, registro_id,
                t["antes"], despues)
    return t


def _nueva(a: AccionLinea) -> dict:
    """Lo que se escribiría, tal y como viaja dentro de un `Conflicto`.

    Los dos tipos de conflicto lo publican igual: si divergieran, el front
    tendría que saber de cuál viene para leerlo.
    """
    return {"registro_id": a.registro_id, "can": a.can, "tot": a.tot,
            "hora_codigo": a.hora_codigo, "fecha_int": a.fecha_int,
            "partida_cod": a.partida_cod}


def _partes_de_rachas(rachas: list, acciones_inc: list[AccionIncidencia]
                      ) -> None:
    """F-062 (R22): la racha que abre o cierra con una línea nueva lleva el
    parte donde se escribe, que se sabe tras el paso 5 (el parte que se
    crea en `ejecutar` lleva el código del preflight); `rachas.py` solo
    conoce el de las líneas ya en Sigrid."""
    por_rol = {(int(a.id), a.rol): a for a in acciones_inc
               if a.accion == "escribir"}
    for r in rachas:
        ini = por_rol.get((int(r.duena_id), "ini"))
        fin = por_rol.get((int(r.duena_id), "fin"))
        if ini is not None:
            r.inicio_parte = ini.parte_cod
        if fin is not None and r.cierre != "abierta":
            r.cierre_parte = fin.parte_cod


def _definida_pv(l: LineaEntrada, obra_pv: ObraEntrada | None,
                 motivo_pv: str | None) -> tuple[dict | None, str | None]:
    """F-074 (R1, R5; ARCHITECTURE.md#regla-p5): `(partida, motivo)` con
    los que P5 decide una línea de postventa: sin obra de postventa, su
    motivo; con ella, la elegida o la propuesta guardada (la de su obra, que
    manda la api), sin casar nada; sin ninguna, se omite. La entrada VAR no
    va a postventa: lleva destino sin partida y su rama la omite con su
    motivo (`MOTIVO_VAR_POSTVENTA`), como antes."""
    if obra_pv is None:
        return None, motivo_pv
    if l.var_paride is not None:
        return {"ide": 0, "cod": None}, None
    if l.paride:
        return {"ide": int(l.paride), "cod": l.partida_cod}, None
    if l.propuesta_paride:
        return {"ide": int(l.propuesta_paride), "cod": l.propuesta_cod}, None
    return None, MOTIVO_PV_SIN_DEFINIDA


def _vinculados_a_validar(a: AccionLinea,
                          linea: LineaEntrada) -> list[VinculadoEntrada]:
    """F-044 (R15) y F-074 (R3): los vinculados cuya partida entra en la
    lectura de `validar_partidas`: bajo una línea de obra, todos (la
    elegida o la guardada); bajo una de postventa, solo los que traen
    elegida (los demás van con la de su titular)."""
    if a.destino == "postventa":
        return [v for v in linea.vinculados if v.paride]
    return list(linea.vinculados)


def _no_valida(a: AccionLinea, motivo: str, cod) -> None:
    """F-074 (R4, D4): la acción se omite porque su partida definida no
    vale, con el motivo que la nombra y su código en `partida_no_valida`."""
    a.accion, a.motivo = "omitir", motivo
    a.partida_no_valida = str(cod)


def _omitir_sin_cuenta(a: AccionLinea | AccionVinculado, motivo: str
                       ) -> None:
    """Paso 5 (F-053 R8, R22): la acción (de un titular o de un vinculado)
    se omite por su parte, sin cuenta (como la omitida por un choque en un
    parte cerrado, paso 7)."""
    a.accion, a.motivo = "omitir", motivo
    a.caa_ide, a.caa_cod, a.caa_motivo = 0, None, None
    a.caa_aviso, a.caa_origen, a.caa_nota = None, None, None


def _obra_de_linea(obride: int | None, cenide: int | None) -> ObraEntrada:
    """F-062 (R5, R12): la obra y el centro de una línea leída de Sigrid,
    para el `INSERT` de un `CIZ` en el parte de esa línea."""
    o = ObraEntrada(ide=int(obride or 0))
    o.cenide = int(cenide or 0)         # como `obra_por_ide` (F-037)
    return o


class RegistroPipeline:
    def __init__(self, *, cliente, settings,
                 contexto: ContextoRachas | None = None) -> None:
        self._cli = cliente
        self._st = settings
        # F-062 (R24): el contexto del mes de la petición; None, la de F-030.
        self._contexto = contexto

    def con_contexto(self, contexto: ContextoRachas | None
                     ) -> RegistroPipeline:
        """F-062 (R24): el mismo pipeline para una petición con el contexto
        del mes. Viaja aquí y no como parámetro de `ejecutar`, que no gana
        ninguno (F-013 R3)."""
        return RegistroPipeline(cliente=self._cli, settings=self._st,
                                contexto=contexto)

    # ------------------------------------------------------------- #
    def _obra_origen(self, obra: ObraEntrada, empresa: int) -> ObraEntrada:
        """Paso 0. La obra de origen en Sigrid, en los DOS modos: por `ide`
        si viene y, si no, por código Y empresa
        (ARCHITECTURE.md#regla-empresa)."""
        if obra.ide:
            real = self._cli.obra_por_ide(int(obra.ide))
        elif obra.codigo:
            real = self._cli.obra_por_codigo(obra.codigo, empresa)
        else:
            real = None
        if real is None:
            raise RuntimeError(
                f"obra no encontrada en Sigrid (ide={obra.ide} "
                f"cod={obra.codigo} empresa={empresa})")
        return real

    # ------------------------------------------------------------- #
    def _obra_destino(self, origen: ObraEntrada,
                      empresa: int) -> tuple[ObraEntrada, bool]:
        """Paso 1a. En pruebas, TODO va a la obra de pruebas DE LA EMPRESA
        de la petición; si no existe en ella, no se escribe nada."""
        if self._st.obra_pruebas_forzar:
            destino = self._cli.obra_por_codigo(self._st.obra_pruebas_cod,
                                                empresa)
            if destino is None:
                raise RuntimeError(
                    f"obra de pruebas {self._st.obra_pruebas_cod} "
                    f"no encontrada en la empresa {empresa}")
            logger.warning(
                "[registro] MODO PRUEBAS: la obra %s se ignora; se escribe "
                "en %s (%s)", origen.codigo, destino.codigo, destino.nombre)
            return destino, True
        return origen, False

    # ------------------------------------------------------------- #
    def _todas_omitidas(self, obra: ObraEntrada, lineas: list[LineaEntrada],
                        motivo_empresa: Optional[str],
                        incidencias: list[IncidenciaEntrada]) -> Preflight:
        """Fin anticipado del paso 0: ninguna línea se puede escribir.

        Las acciones salen del MISMO `decidir` que el resto, que omite cada
        línea por su empresa antes de mirar horas o recursos; las de las
        incidencias, del mismo `decidir_incidencia` (F-030)."""
        reglas = ReglasPorcentajes({}, motivo_empresa=motivo_empresa)
        acciones = [reglas.decidir(l) for l in lineas]
        return Preflight(
            obra_destino=obra, obra_origen=obra,
            forzada_pruebas=self._st.obra_pruebas_forzar,
            acciones=acciones,
            incidencias=[a for i in incidencias for a in decidir_incidencia(
                i, {}, motivo_empresa=motivo_empresa)],
            # F-044 (R18): sus vinculados le siguen.
            vinculados=[av for a, l in zip(acciones, lineas, strict=True)
                        for av in decidir_vinculados(a, l, {})])

    # ------------------------------------------------------------- #
    def _validas(self, lineas: list[LineaEntrada],
                 incidencias: list[AccionIncidencia],
                 vinculados: list[VinculadoEntrada] | None = None) -> dict:
        """F-055 (R3): UNA lectura de `validar_partidas` con la elegida de
        cada línea o, sin ella, su propuesta guardada, y la partida de cada
        incidencia que se escribe (F-030 R25). Sin ninguna no se lee. Sin
        `try`: si falla, la petición falla. F-044 (R15): en la misma, la
        de cada vinculado (`_vinculados_a_validar`). F-074 (R3): también las
        de postventa (la elegida o la de su obra), que se validan contra la
        obra de postventa sin leer su presupuesto."""
        parides = ({int(l.paride or l.propuesta_paride or 0)
                    for l in lineas}
                   | {a.paride for a in incidencias}
                   | {int(v.paride or v.propuesta_paride or 0)
                      for v in vinculados or []}) - {0}
        return self._cli.validar_partidas(sorted(parides)) if parides else {}

    # ------------------------------------------------------------- #
    def _horas_de_lineas(self, lineas: list[LineaEntrada]) -> dict:
        """Pasos 2-3: horas de los recursos que traen las líneas, sin tocar
        las líneas ni leer `res` (F-026 R19)."""
        todos = {int(l.recurso_ide) for l in lineas if l.recurso_ide}
        # F-044 (R27): y las de sus vinculados, en la misma lectura.
        todos |= {int(v.recurso_ide) for l in lineas
                  for v in getattr(l, "vinculados", ())}
        return self._cli.horas_de_recursos(sorted(todos)) if todos else {}

    # ------------------------------------------------------------- #
    def _cuentas(self, escribir: list[AccionLinea], horas: dict,
                 obra_de) -> None:
        """Paso 4 bis (ARCHITECTURE.md#regla-analitica): `caa_*` de cada
        acción `escribir` en el centro de SU obra destino.

        Las partidas se leen UNA vez por petición y solo las de las líneas
        cuyo recurso no da subcuenta; las cuentas, una vez por centro con
        las subcuentas de los dos orígenes. Sin `try` (R7): escribir 0 en
        silencio porque una lectura falló es el defecto que se corrige."""
        def horas_de(a: AccionLinea) -> list:
            return horas.get(int(a.recurso_ide), [])

        parides = {int(a.paride) for a in escribir
                   if a.paride and not subcuenta_de_linea(horas_de(a),
                                                          a.hora_ide)}
        partidas = self._cli.partidas_de_lineas(parides) if parides else {}
        por_obra: dict[int, tuple[ObraEntrada, list[AccionLinea]]] = {}
        for a in escribir:
            d = obra_de(a)
            por_obra.setdefault(int(d.ide), (d, []))[1].append(a)
        for d, grupo in por_obra.values():
            origenes = {id(a): origen_subcuenta(
                            horas_de(a), a.hora_ide,
                            partidas.get(int(a.paride or 0)))
                        for a in grupo}
            cenide = int(getattr(d, "cenide", 0) or 0)
            pedidas = {o.sub for o in origenes.values() if o.sub}
            cuentas = (self._cli.cuentas_de_centro(cenide, int(d.empresa),
                                                   pedidas)
                       if pedidas and cenide else {})
            por_origen = {"recurso": 0, "partida": 0, None: 0}
            for a in grupo:
                o = origenes[id(a)]
                c = resolver_cuenta(o.sub, cuentas, d.codigo)
                a.caa_ide, a.caa_cod = c.caa_ide, c.caa_cod
                a.caa_motivo, a.caa_aviso = c.motivo, c.aviso
                a.caa_origen, a.caa_nota = o.origen, o.nota
                _sumar_aviso(a, c.aviso, o.nota)
                por_origen[o.origen] += 1
            logger.info(
                "[registro] cuenta analitica obra=%s recurso=%s partida=%s "
                "ninguna=%s", d.codigo, por_origen["recurso"],
                por_origen["partida"], por_origen[None])

    # ------------------------------------------------------------- #
    def _nombre_estado(self, est: int | None) -> str:
        return nombre_estado(est, est_cerrado=self._st.est_parte_cerrado,
                             est_imputado=self._st.est_parte_imputado)

    # ------------------------------------------------------------- #
    def _leer_periodo(self, d: ObraEntrada, ano: int, mes: int
                      ) -> tuple[list[ParteSigrid], str | None]:
        """Los partes del periodo de la obra `d` que puede elegir una línea
        que no es de delegado y, si el único En registro era el de
        delegación, el motivo para omitirla sin alta (F-053 R22, D11). Con
        F-053 apagada, todos y sin motivo (R2)."""
        leidos = self._cli.partes_del_periodo(int(d.ide), ano, mes)
        aj = ajustes_de(self._st)
        if aj is None:
            return leidos, None
        est = int(self._st.est_parte_activo)
        motivo = None
        if solo_delegacion_en_registro(leidos, aj.marca, est, ano=ano):
            motivo = MOTIVO_SIN_MENSUAL.format(
                obra=d.codigo, mes=int(mes), ano=int(ano),
                cod=", ".join(str(p.cod) for p in leidos if p.est == est))
        return sin_partes_de_delegacion(leidos, aj.marca, ano=ano), motivo

    # ------------------------------------------------------------- #
    def _parte_del_periodo(self, d: ObraEntrada, ano: int,
                           mes: int) -> ParteDestino:
        """El parte que recibe las líneas de la obra `d` en el periodo
        (`estado_parte.elegir_parte`, la regla de `partes`), sin los partes
        de delegación (F-053 R22: `elegir_parte` no cambia)."""
        return elegir_parte(ano, mes, self._leer_periodo(d, ano, mes)[0],
                            est_registro=self._st.est_parte_activo)

    # ------------------------------------------------------------- #
    def _parte_nuevo_o_del_periodo(self, d: ObraEntrada, ano: int,
                                   mes: int,
                                   leido: ParteDestino | None = None
                                   ) -> ParteDestino:
        """Paso 5 para un destino y periodo: el parte elegido o, si no
        hay ninguno En registro, el código del nuevo, con su aviso.
        `leido`: el de `_parte_del_periodo` si ya se leyó (anexo R30, R33
        en pruebas), para no leerlo dos veces."""
        p = leido if leido is not None else self._parte_del_periodo(d, ano,
                                                                    mes)
        p.obra_cod = d.codigo
        if not p.existe:
            p.cod = self._cli.siguiente_cod_pt(ano, int(d.empresa))
        p.aviso = aviso_de_parte(p, {
            ps.cod: self._nombre_estado(ps.est)
            for ps in p.del_periodo if ps.cod in p.cerrados})
        return p

    # ------------------------------------------------------------- #
    def _decidir_rachas(
        self, incidencias: list[IncidenciaEntrada],
        acciones_inc: list[AccionIncidencia], lineas: list[LineaEntrada],
        horas: dict, empresa: int, destino: ObraEntrada, forzada: bool,
    ) -> tuple[list[AccionIncidencia], list, list, list]:
        """F-062 (design §7; R1-R13, R17, R19, R30): UNA lectura de las
        `CI*`/`CIZ` de los recursos de la petición y de los designados, de
        M−`INCIDENCIAS_MESES_ATRAS` a M+1, más las de las trazas por `ide`
        (en pruebas, solo de la obra de pruebas); luego las cadenas, los
        cierres del mes anterior y «no coincide». Sin nada que escribir,
        cerrar ni devolver, no se lee (R26). Devuelve las acciones, las
        rachas, los cierres y «no coincide». Sin `try`: si la lectura falla
        o viene `truncated`, la petición falla sin escribir nada."""
        ctx = self._contexto or ContextoRachas()
        base: dict[int, list[AccionIncidencia]] = {}
        for a in acciones_inc:
            base.setdefault(int(a.id), []).append(a)
        escriben = any(a.accion == "escribir" for a in acciones_inc)
        if not (escriben or ctx.cierres_recursos or ctx.quitadas):
            return acciones_inc, [], [], []
        lec = lectura_de_peticion(incidencias, lineas, ctx,
                                  int(self._st.incidencias_meses_atras))
        inc_mes, ano, mes = lec.incidencias_mes, lec.ano, lec.mes
        obride_pruebas = int(destino.ide) if forzada else None
        leidas = self._cli.incidencias_en_ventana(
            lec.recursos, lec.desde, lec.hasta,
            obride_pruebas=obride_pruebas, ides=lec.ides)
        est = int(self._st.est_parte_activo)
        plan = decidir_peticion(incidencias, base, inc_mes, ctx.quitadas,
                                leidas, horas, est=est, empresa=empresa,
                                obride_pruebas=obride_pruebas)
        cierres = self._cierres_racha(lec.designados, leidas, inc_mes,
                                      horas, ano, mes, est, empresa,
                                      obride_pruebas)
        nc = []
        designados = set(lec.designados)
        for r in sorted(set(lec.recursos) | {int(q.recurso_ide)
                                             for q in ctx.quitadas
                                             if q.recurso_ide}):
            nc += no_coincide(leidas, r, ctx.quitadas, inc_mes, plan.previas,
                              ano, mes, designado=r in designados)
        logger.info(
            "[registro] rachas obra=%s lineas_leidas=%s rachas=%s "
            "cierres=%s no_coincide=%s", destino.codigo, len(leidas),
            len(plan.rachas), len(cierres), len(nc))
        return plan.acciones, plan.rachas, cierres, nc

    # ------------------------------------------------------------- #
    def _cierres_racha(self, designados: list[int], leidas: list,
                       inc_mes: list[IncidenciaEntrada], horas: dict,
                       ano: int, mes: int, est: int, empresa: int,
                       obride_pruebas: int | None) -> list:
        """R12-R13 (D14 = B): los cierres del mes anterior de los recursos
        designados; los partes de M−1 de las obras de los inicios anteriores
        a M−1, en UNA lectura y solo si hace falta (R20). Un cierre que se
        escribiría sin `CIZ` en el `reshor` del recurso, solo avisa."""
        if not designados:
            return []
        rachas = rachas_de_designados(designados, leidas)
        obras = obras_de_m1(rachas, inc_mes, ano, mes, est=est,
                            obride_pruebas=obride_pruebas)
        m1 = mes_anterior(int(ano) * 100 + int(mes))
        partes_m1 = (self._cli.partes_de_periodos(
            sorted(obras), [(m1 // 100, m1 % 100)]) if obras else {})
        aj = ajustes_de(self._st)
        if aj is not None:
            # F-053 R22: el parte de delegación no lo elige un cierre.
            partes_m1 = {k: sin_partes_de_delegacion(v, aj.marca, ano=k[1])
                         for k, v in partes_m1.items()}
        out = []
        for r, rs in rachas.items():
            ciz = next((h for h in horas.get(r, [])
                        if (h.cod or "").strip() == CODIGO_FIN), None)
            for c in cierres_mes_anterior(
                    rs, r, inc_mes, partes_m1, ano, mes, est=est,
                    empresa=empresa, obride_pruebas=obride_pruebas):
                if c.accion == "escribir" and ciz is None:
                    c.accion, c.hmoide = "aviso", None
                    c.motivo = MOTIVO_INC_SIN_CODIGO.format(cod=CODIGO_FIN)
                elif c.accion == "escribir":
                    c.hora_ide, c.pre = ciz.horide, float(ciz.pre or 0.0)
                out.append(c)
        return out

    # ------------------------------------------------------------- #
    def _crear_parte(self, p: ParteDestino, d: ObraEntrada,
                     desc: str) -> None:
        """Paso 9 (F-037 R11, D17): alta protegida y relectura del periodo.

        El alta no inserta si el código ya está ocupado en la empresa o si
        el periodo ya tiene un parte En registro (el que haya creado
        `partes` en ese instante). Tras el alta se relee: si hay uno En
        registro, se usa, sea el nuestro o no; si no, se pide otro código y
        se reintenta UNA vez. Si tampoco, falla antes de insertar líneas."""
        cod = p.cod
        for intento in range(2):
            self._cli.escribir(self._cli.stmts_crear_parte(
                obra=d, ano=p.ano, mes=p.mes, cod=cod, desc=desc))
            leido = self._parte_del_periodo(d, p.ano, p.mes)
            if leido.existe:
                p.existe, p.ide, p.cod = True, leido.ide, leido.cod
                p.estado, p.creado = leido.estado, leido.cod == cod
                logger.info(
                    "[registro] parte %s %s (ide=%s) obra=%s %s/%s",
                    "creado" if p.creado else "de otro servicio, se usa",
                    p.cod, p.ide, d.codigo, p.ano, p.mes)
                return
            if intento == 0:
                cod = self._cli.siguiente_cod_pt(p.ano, int(d.empresa))
        raise RuntimeError(
            f"no se pudo crear el parte {cod} de la obra {d.codigo} "
            f"{p.mes:02d}/{p.ano}: no hay ninguno En registro tras el alta")

    # ------------------------------------------------------------- #
    def _descripcion_delegacion(self, forzada: bool) -> str:
        """R5, R25: la descripción del parte de delegación que se crea; en
        pruebas, con la marca de pruebas (como `_crear_parte`)."""
        marca = f" ({self._st.marca_pruebas})" if forzada else ""
        return f"{ajustes_de(self._st).descripcion}{marca}"

    # ------------------------------------------------------------- #
    def _partes_de_delegacion(
        self, delegados: list[AccionLinea], destino_normal: ObraEntrada,
        forzada: bool, empresa: int,
    ) -> tuple[dict[int, ParteDestino | str], ObraEntrada | None]:
        """Paso 5, F-053 (R5, R8, R9, R25; design §7.3): por año de los
        delegados, su parte de delegación (`existe=False` con el código del
        alta y su aviso) o el motivo de omitirlos, y la obra de delegación
        (en pruebas, la de pruebas). UNA lectura de partes; sin delegados,
        ninguna."""
        if not delegados:
            return {}, None
        aj = ajustes_de(self._st)
        anos = sorted({int(a.ano) for a in delegados})
        od = (destino_normal if forzada
              else self._cli.obra_por_codigo(aj.obra_cod, empresa))
        if od is None:
            motivo = MOTIVO_SIN_OBRA_DELEG.format(cod=aj.obra_cod,
                                                  empresa=empresa)
            return {ano: motivo for ano in anos}, None
        leidos = self._cli.partes_de_delegacion(
            [(int(od.ide), ano) for ano in anos])
        out: dict[int, ParteDestino | str] = {}
        for ano in anos:
            r = parte_de_delegacion(
                leidos.get((int(od.ide), ano), []), ano, marca=aj.marca,
                est_registro=int(self._st.est_parte_activo),
                obra_cod=od.codigo, nombre_estado=self._nombre_estado)
            if isinstance(r, ParteDestino) and not r.existe:
                r.cod = self._cli.siguiente_cod_pt(ano, int(od.empresa))
                r.aviso = AVISO_ALTA_DELEGACION.format(
                    obra=od.codigo, ano=ano, cod=r.cod,
                    descripcion=self._descripcion_delegacion(forzada))
            out[ano] = r
        return out, od

    # ------------------------------------------------------------- #
    def _ambitos(self, partes: dict, partes_deleg: dict, pendientes: list,
                 vin_pendientes: list, obra_de) -> list[tuple]:
        """Paso 7: `(parte, acciones, vinculados, [(parte leído, filtro)])`
        de cada parte del periodo y, F-053 (R20, R21; design §7.4), de cada
        obra y mes de los delegados: los partes del periodo de esa obra
        (sin los de delegación) y, filtradas a esa `obride` y ese mes, las
        líneas de su parte de delegación. El parte de un ámbito de delegado
        es el de delegación, con el mes de la línea y los cerrados de la
        obra."""
        def clave(x) -> tuple[int, int, int]:
            return (int(obra_de(x).ide), x.ano, x.mes)

        out = [(parte,
                [a for a in pendientes
                 if not a.delegado and clave(a) == clave_p],
                [v for v in vin_pendientes
                 if not v.delegado and clave(v) == clave_p],
                [(ps, None) for ps in parte.del_periodo])
               for clave_p, parte in sorted(partes.items())]
        deleg = [x for x in [*pendientes, *vin_pendientes] if x.delegado]
        est = int(self._st.est_parte_activo)
        for clave_p in sorted({clave(x) for x in deleg}):
            obra_ide, ano, mes = clave_p
            pd = partes_deleg.get(ano)
            if not isinstance(pd, ParteDestino):
                # R8 (review B1): un año sin parte de delegación no tiene
                # ámbito; lo que quede de él lo omite `paso.cerrar`.
                continue
            normales = (partes[clave_p].del_periodo if clave_p in partes
                        else self._leer_periodo(
                            obra_de(next(x for x in deleg
                                         if clave(x) == clave_p)),
                            ano, mes)[0])

            def dentro(ls, o=obra_ide, a=ano, m=mes) -> bool:
                return ls.obride == o and (ls.ano, ls.mes) == (a, m)

            parte = ParteDestino(
                ano=ano, mes=mes, obra_cod=pd.obra_cod, existe=pd.existe,
                ide=pd.ide, cod=pd.cod, estado=pd.estado,
                cerrados=[p.cod for p in normales if p.est != est],
                del_periodo=[*normales, *pd.del_periodo], delegacion=True)
            out.append((
                parte,
                [a for a in pendientes if a.delegado and clave(a) == clave_p],
                [v for v in vin_pendientes
                 if v.delegado and clave(v) == clave_p],
                [*((ps, None) for ps in normales),
                 *((ps, dentro) for ps in pd.del_periodo)]))
        return out

    # ------------------------------------------------------------- #
    def _crear_parte_delegacion(self, p: ParteDestino, d: ObraEntrada,
                                desc: str) -> None:
        """Paso 9, F-053 (R5, R6, design §7.5): el alta del parte de
        delegación del año `p.ano` en la obra de delegación `d`, con su
        propio `stmts_crear_parte_delegacion` (la de `partes` no se toca).
        Tras el alta relee los partes del año: uno, se usa (el nuestro o
        el de otro); varios, ambiguo y no se escribe (R8); ninguno, UN
        reintento con otro código y, si tampoco, falla antes de las
        líneas."""
        aj = ajustes_de(self._st)
        synckey = SYNCKEY_PARTE_DELEGACION.format(ano=int(p.ano))
        cod = p.cod
        for intento in range(2):
            self._cli.escribir(self._cli.stmts_crear_parte_delegacion(
                obra=d, ano=p.ano, cod=cod, desc=desc, marca=aj.marca,
                synckey=synckey))
            leidos = self._cli.partes_de_delegacion(
                [(int(d.ide), int(p.ano))]).get((int(d.ide), int(p.ano)), [])
            r = parte_de_delegacion(
                leidos, p.ano, marca=aj.marca,
                est_registro=int(self._st.est_parte_activo),
                obra_cod=d.codigo, nombre_estado=self._nombre_estado)
            if isinstance(r, str):
                raise RuntimeError(
                    f"no se escribe en el parte de delegación de {p.ano}: {r}")
            if r.existe:
                p.existe, p.ide, p.cod = True, r.ide, r.cod
                p.estado, p.creado = r.estado, r.cod == cod
                p.del_periodo = r.del_periodo
                logger.info(
                    "[registro] parte de delegación %s %s (ide=%s) obra=%s "
                    "%s", "creado" if p.creado else "de otro, se usa", p.cod,
                    p.ide, d.codigo, p.ano)
                return
            if intento == 0:
                cod = self._cli.siguiente_cod_pt(p.ano, int(d.empresa))
        raise RuntimeError(
            f"no se pudo crear el parte de delegación {cod} de la obra "
            f"{d.codigo} de {p.ano}: no hay ninguno tras el alta")

    # ------------------------------------------------------------- #
    def _partida_delegado(self, a: AccionLinea, linea: LineaEntrada,
                          validas: dict, obra: ObraEntrada,
                          aj: AjustesDelegacion) -> None:
        """Paso 4, F-053 (R12, R13, R15; design §7.2): la partida de una
        línea de delegado es su definida (la elegida o, sin ella, la
        propuesta guardada; nunca `var_paride`) si es hoja activa de su
        obra de registro (`obra`: la de origen, la VAR o la de postventa) Y
        partida de delegación; si no, se omite nombrándola. Sin definida,
        la Regla C (paso 6 bis): confirmada, va sin partida."""
        definida = int(linea.paride or linea.propuesta_paride or 0)
        if not definida:
            a.paride, a.partida_cod = 0, None
            a.aviso = AVISO_SIN_PARTIDA_DELEG
            return
        v = validas.get(definida)
        cod = ((linea.partida_cod if linea.paride else linea.propuesta_cod)
               or (v.cod if v else None) or definida)
        if (v is None or not v.vale_en(obra.ide)
                or not es_partida_de_delegacion(v, aj.partidas,
                                                aj.subcuenta)):
            _no_valida(a, MOTIVO_PARTIDA_NO_DELEGACION.format(
                cod=cod, codigos="/".join(aj.partidas),
                subcuenta=aj.subcuenta, obra=obra.codigo), cod)
            return
        a.paride, a.partida_cod, a.partida_res = definida, cod, v.res
        if linea.paride:
            a.partida_metodo = "manual"
        else:
            a.partida_metodo = linea.propuesta_metodo or "delegacion"
            a.partida_origen = linea.propuesta_origen

    # ------------------------------------------------------------- #
    @staticmethod
    def _emparejar_ceros(libres: list[AccionLinea], existentes: list,
                         donde: dict, en_cerrado: set[int],
                         mias: set[str]) -> None:
        """Paso 7, F-051 (R2, R3): cada acción sin choque edita como mucho
        una línea al 0 % de su recurso (`linea_cero`), con su aviso y el
        de las que se quedan a 0. Sin confirmar (D2 = A)."""
        pares, sobran = emparejar_ceros(libres, existentes,
                                        en_cerrado=en_cerrado, mias=mias)
        for a in libres:
            ls = pares.get(a.registro_id)
            if ls is None:
                continue
            ps = donde[ls.ide]
            a.linea_cero = {
                "ide": ls.ide, "hmoide": int(ps.ide), "parte_cod": ps.cod,
                "horide": ls.horide, "hora_codigo": ls.hora_codigo,
                "paride": ls.paride, "can": ls.can,
                "fecha_int": ls.fecha_int, "synckey": ls.synckey}
            partida = (a.partida_cod if ls.paride == a.paride
                       else ls.paride)
            n = sobran[int(a.recurso_ide)]
            _sumar_aviso(a, AVISO_LINEA_CERO.format(
                ide=ls.ide, parte=ps.cod, hora=ls.hora_codigo,
                partida=partida),
                AVISO_QUEDAN_A_CERO.format(n=n) if n else None)

    # ------------------------------------------------------------- #
    def _decision_tex(self, forzada: bool, destino: ObraEntrada):
        """F-069 (D20, design §6.5): `(comentario, línea leída) -> (tex_nuevo,
        motivo)` de una ya registrada, con la marca y la obra de pruebas en
        modo pruebas (una obra sin `ide` no casa con ninguna línea)."""
        marca = self._st.marca_pruebas if forzada else None
        obride = int(destino.ide or 0) if forzada else None
        est = int(self._st.est_parte_activo)

        def decidir(comentario, hit):
            return tex_a_actualizar(comentario, marca, hit,
                                    en_registro=hit.parte_est == est,
                                    obride_pruebas=obride)
        return decidir

    # ------------------------------------------------------------- #
    def preflight(self, *, obra: ObraEntrada,
                  lineas: list[LineaEntrada],
                  incidencias: list[IncidenciaEntrada] | None = None,
                  ) -> Preflight:
        """Pasos 0-8, con el resumen de sus lecturas en el log (F-055 R1:
        obra, lecturas, segundos leyendo y totales), también si falla.
        `incidencias` (F-030): las de la obra; sin ellas, como siempre."""
        t0 = _ahora()
        with medir_lecturas() as m:
            try:
                return self._preflight(obra=obra, lineas=lineas,
                                       incidencias=list(incidencias or []))
            finally:
                logger.info(
                    "[registro] lecturas preflight obra=%s lecturas=%s "
                    "segundos_leyendo=%.2f segundos_totales=%.2f",
                    obra.codigo or obra.ide, m.n, m.segundos,
                    _ahora() - t0)

    # ------------------------------------------------------------- #
    def _preflight(self, *, obra: ObraEntrada, lineas: list[LineaEntrada],
                   incidencias: list[IncidenciaEntrada]) -> Preflight:
        # Paso 0: empresa y obra de origen (ARCHITECTURE.md#regla-empresa).
        # Las incidencias cuentan: una obra solo con ellas también va (R23).
        # F-062 (R17, R24): y las quitadas, con las que la api crea la
        # petición de una obra que solo tiene esas.
        quitadas = self._contexto.quitadas if self._contexto else []
        empresa = empresa_de_peticion([*lineas, *incidencias, *quitadas])
        if empresa is None:
            return self._todas_omitidas(obra, lineas, None, incidencias)
        origen = self._obra_origen(obra, empresa)
        if origen.empresa != empresa:
            motivo = MOTIVO_EMPRESA_OBRA.format(
                cod=origen.codigo, emp_obra=origen.empresa, emp_linea=empresa)
            # Se publica la obra de origen RESUELTA, con su empresa, no la
            # de entrada (F-024, R20). Sin empresa, arriba, no hay obra
            # resuelta y sigue saliendo la de entrada.
            return self._todas_omitidas(origen, lineas, motivo,
                                        incidencias)
        destino_normal, forzada = self._obra_destino(origen, empresa)

        # Paso 1b: destino de postventa (solo si hace falta). F-074 (R3,
        # R6): la obra de postventa por su código (`POSTVENTA_OBRA_COD`), SIN
        # leer su presupuesto: la partida de cada línea es la suya
        # (`_definida_pv`), no un casado.
        # Sin líneas de postventa no se lee ni se publica nada (R8 de F-025).
        destino_pv: Optional[ObraEntrada] = None
        obra_pv: Optional[ObraEntrada] = None
        motivo_pv: Optional[str] = None
        if any(l.es_postventa for l in lineas):
            obra_pv, motivo_pv = obra_de_postventa(self._cli, self._st,
                                                   empresa)
            if obra_pv is not None:
                destino_pv = destino_normal if forzada else obra_pv

        # Pasos 2-4: horas de los recursos dados + reglas.
        # Las horas, en UNA lectura con los recursos de las incidencias.
        # F-074 (R1, R5): la línea de postventa decide P5 con SU partida
        # definida (`ReglasPorcentajes` con la de esa línea, no una global).
        horas = self._horas_de_lineas([*lineas, *incidencias])
        reglas = ReglasPorcentajes(
            horas, postventa_registrar=self._st.postventa_registrar)
        # F-053 (R1, R2): el delegado, por el tipo de su recurso, que viene
        # en la lectura de horas. Con F-053 apagada, nadie lo es.
        aj = ajustes_de(self._st)

        def es_del(recurso) -> bool:
            return aj is not None and es_delegado(tipo_de(horas, recurso),
                                                  aj.tipos)

        def decidir(l: LineaEntrada) -> AccionLinea:
            if not l.es_postventa:
                return reglas.decidir(l)
            partida, motivo = _definida_pv(l, obra_pv, motivo_pv)
            if (partida is None and motivo == MOTIVO_PV_SIN_DEFINIDA
                    and es_del(l.recurso_ide)):
                # F-053 (R13, R15): el delegado de postventa sin definida no
                # se omite: va a la Regla C, como el de obra normal.
                partida, motivo = {"ide": 0, "cod": None}, None
            return ReglasPorcentajes(
                horas, postventa_registrar=self._st.postventa_registrar,
                partida_postventa=partida, motivo_postventa=motivo,
            ).decidir(l)

        acciones: list[AccionLinea] = [decidir(l) for l in lineas]
        for a in acciones:
            a.delegado = es_del(a.recurso_ide)
        # F-030 (R24, R26): las dos líneas de cada incidencia.
        acciones_inc: list[AccionIncidencia] = [
            a for i in incidencias for a in decidir_incidencia(i, horas)]
        inc_escribir = [a for a in acciones_inc if a.accion == "escribir"]

        # Partida de imputación por línea (ARCHITECTURE.md#regla-partida),
        # F-074: la DEFINIDA, sin proponer ni casar (R1). La elegida
        # (override) manda si es hoja activa del presupuesto de su obra (la
        # de origen o, en postventa, la de postventa); si no viene, la
        # propuesta guardada (en postventa, la de su obra) si vale. La que no
        # vale se omite nombrándola (R4); sin ninguna, la normal queda SIN
        # PARTIDA (Regla C, R5) y la de postventa ya salió omitida en P5.
        # F-055 (R3): todas se validan por `ide` en UNA lectura.
        catalogo_var = None
        por_id = {l.registro_id: l for l in lineas}
        escriben = [a for a in acciones if a.accion == "escribir"]
        validas = self._validas(
            [por_id[a.registro_id] for a in escriben
             if por_id[a.registro_id].var_paride is None or a.delegado],
            inc_escribir,
            [v for a in escriben
             for v in _vinculados_a_validar(a, por_id[a.registro_id])])

        def vale(paride) -> bool:
            v = validas.get(int(paride or 0))
            return v is not None and v.vale_en(origen.ide)

        def vale_pv(paride) -> bool:
            v = validas.get(int(paride or 0))
            return v is not None and v.vale_en(obra_pv.ide)

        for a in inc_escribir:
            # R25: la partida de la línea de % que vale por `ide` o 0, sin
            # aviso ni confirmación.
            if not vale(a.paride):
                a.paride = 0
        for a in acciones:
            if a.accion != "escribir":
                continue
            linea = por_id[a.registro_id]
            if a.delegado and not (linea.var_paride is not None
                                   and a.destino == "postventa"):
                # F-053 (R12, R13, R15): la partida de delegación de su obra
                # de registro. La entrada VAR de postventa, como siempre.
                self._partida_delegado(
                    a, linea, validas,
                    obra_pv if a.destino == "postventa" else origen, aj)
                continue
            if linea.var_paride is not None:
                # Entrada VAR (ARCHITECTURE.md#regla-var): su partida o nada,
                # sin casado ni override. El catálogo, una vez por petición.
                if a.destino == "postventa":
                    # F-054 T26 (R47): el código que manda la api, si lo hay.
                    a.accion = "omitir"
                    a.motivo = MOTIVO_VAR_POSTVENTA.format(
                        paride=linea.partida_cod or linea.var_paride)
                    continue
                if catalogo_var is None:
                    catalogo_var = cargar_catalogo_var(self._cli, self._st,
                                                       empresa)
                nodo, motivo = partida_var_de(
                    catalogo_var, origen.ide, int(linea.var_paride),
                    int(self._st.var_partida_desde),
                    partida_cod=linea.partida_cod, obra_cod=origen.codigo)
                if nodo is None:
                    a.accion, a.motivo = "omitir", motivo
                    continue
                a.paride, a.partida_cod = int(nodo.ide), nodo.cod
                a.partida_res, a.partida_metodo = nodo.res, "var"
                continue
            if a.destino == "postventa":
                # P5 (ARCHITECTURE.md#regla-p5): la definida de la línea,
                # validada contra la obra de postventa (R3). La que no vale
                # no se escribe (R4): un capítulo o una partida de baja.
                leida = validas.get(int(a.paride))
                cod = a.partida_cod or (leida.cod if leida else None) \
                    or int(a.paride)
                if not vale_pv(a.paride):
                    _no_valida(a, (
                        MOTIVO_PARTIDA_PV_NO_HOJA.format(paride=cod)
                        if linea.paride else
                        MOTIVO_PROPUESTA_PV_NO_VALIDA.format(cod=cod)), cod)
                    continue
                a.partida_res = validas[int(a.paride)].res
                a.partida_metodo = "manual" if linea.paride else "postventa"
                continue
            if linea.paride:
                if not vale(linea.paride):
                    # R20 de F-050 (D9) y F-055 R5: una elegida que ya no
                    # vale no se escribe: se omite y se elige otra.
                    cod = linea.partida_cod or int(linea.paride)
                    _no_valida(a, MOTIVO_PARTIDA_NO_HOJA.format(
                        cod=cod, obra=origen.codigo), cod)
                    continue
                a.paride = int(linea.paride)
                a.partida_cod = linea.partida_cod
                a.partida_res = validas[int(linea.paride)].res
                a.partida_metodo = "manual"
                continue
            if linea.propuesta_paride:
                if not vale(linea.propuesta_paride):
                    # F-074 (R4, D4): la guardada que ya no vale se omite
                    # nombrándola; no se propone otra.
                    cod = linea.propuesta_cod or int(linea.propuesta_paride)
                    _no_valida(a, MOTIVO_PROPUESTA_NO_VALIDA.format(
                        cod=cod, obra=origen.codigo), cod)
                    continue
                # F-055 R8: la propuesta guardada que vale se escribe con lo
                # que enseña el cuadrante (design §10).
                a.paride = int(linea.propuesta_paride)
                a.partida_cod, a.partida_res = (linea.propuesta_cod,
                                                linea.propuesta_res)
                a.partida_metodo = linea.propuesta_metodo
                a.partida_origen = linea.propuesta_origen
                continue
            # F-074 (R5, D7, D8): sin partida definida. No se propone: el
            # paso 6 bis lo convierte en el conflicto de
            # ARCHITECTURE.md#regla-sin-partida.
            a.paride = 0
            a.aviso = AVISO_SIN_PARTIDA

        escribir = [a for a in acciones if a.accion == "escribir"]

        # F-044 (R12-R18; ARCHITECTURE.md#regla-vinculado): la línea y la
        # partida de cada vinculado, con la de su titular ya decidida.
        # F-074 (R2, R6): la definida, validada en la lectura de arriba; sin
        # historial, cuentas ni presupuesto.
        paso = PasoVinculados(self._cli)
        vinculados = paso.decidir(
            acciones, lineas, horas, origen_ide=int(origen.ide),
            validas=validas,
            obra_pv_ide=int(obra_pv.ide) if obra_pv is not None else None,
            obra=origen.codigo)
        vin_escribir = [v for v in vinculados if v.accion == "escribir"]

        def obra_de(a: AccionLinea) -> ObraEntrada:
            return destino_pv if a.destino == "postventa" else destino_normal

        # Paso 4 bis: cuenta analítica (ARCHITECTURE.md#regla-analitica),
        # con las incidencias (van a la obra normal) y los vinculados (su
        # recurso y su hora, R12) en las mismas lecturas.
        if escribir or inc_escribir or vin_escribir:
            self._cuentas([*escribir, *inc_escribir, *vin_escribir], horas,
                          obra_de)

        # F-062 (design §7): las rachas, tras la cuenta y ANTES del paso 5:
        # solo piden parte las `escribir` sin parte del inicio (R5); las
        # que editan o mueven van en el de su línea.
        acciones_inc, rachas, cierres, no_coincide_ = self._decidir_rachas(
            incidencias, acciones_inc, lineas, horas, empresa,
            destino_normal, forzada)
        inc_escribir = [a for a in acciones_inc if a.accion == "escribir"
                        and a.hmoide_destino is None]

        # Paso 5: parte por DESTINO + periodo, entre TODOS los del periodo
        # (F-037 R9-R11, R15; ARCHITECTURE.md#regla-analitica), sin los de
        # delegación (F-053 R22): si el único En registro era ese, la línea
        # se omite sin alta (`sin_mensual`).
        partes: dict[tuple[int, int, int], ParteDestino] = {}
        sin_mensual: dict[tuple[int, int, int], str] = {}

        def parte_normal(d: ObraEntrada, ano: int, mes: int) -> str | None:
            clave = (int(d.ide), ano, mes)
            if clave not in partes and clave not in sin_mensual:
                leidos, motivo = self._leer_periodo(d, ano, mes)
                if motivo:
                    sin_mensual[clave] = motivo
                else:
                    partes[clave] = self._parte_nuevo_o_del_periodo(
                        d, ano, mes, elegir_parte(
                            ano, mes, leidos,
                            est_registro=self._st.est_parte_activo))
            return sin_mensual.get(clave)

        # F-053 (R4, R5, R8, R9): el delegado, al parte de delegación de
        # su año (una lectura por petición; ninguna sin delegados).
        partes_deleg, obra_deleg = self._partes_de_delegacion(
            [a for a in escribir if a.delegado], destino_normal, forzada,
            empresa)
        for a in escribir:
            if a.delegado:
                r = partes_deleg[a.ano]
                if isinstance(r, str):
                    _omitir_sin_cuenta(a, r)
                else:
                    _sumar_aviso(a, r.aviso)
                continue
            d = obra_de(a)
            motivo = parte_normal(d, a.ano, a.mes)
            if motivo:
                _omitir_sin_cuenta(a, motivo)
                continue
            _sumar_aviso(a, partes[(int(d.ide), a.ano, a.mes)].aviso)
        # F-044 (R12): el vinculado, en el parte de su titular (F-053 R17:
        # el de delegación si su titular es delegado). Si el de su titular
        # no vale, el titular ya salió omitido y `paso.cerrar` lo sigue.
        for v in vin_escribir:
            if v.delegado:
                r = partes_deleg.get(v.ano)
                if isinstance(r, ParteDestino):
                    v.parte_cod = r.cod
                elif isinstance(r, str):
                    # R8 (review B1): el año de su titular no tiene parte de
                    # delegación que valga; se omite con el mismo motivo,
                    # también si su titular sale luego `ya_registrado`.
                    _omitir_sin_cuenta(v, r)
                    v.linea_cero = None
                continue
            d = obra_de(v)
            if parte_normal(d, v.ano, v.mes) is None:
                v.parte_cod = partes[(int(d.ide), v.ano, v.mes)].cod
        for a in inc_escribir:
            motivo = parte_normal(destino_normal, a.ano, a.mes)
            if motivo:
                a.accion, a.motivo = "omitir", motivo
                continue
            a.parte_cod = partes[(int(destino_normal.ide), a.ano, a.mes)].cod

        def parte_de(a: AccionLinea) -> ParteDestino:
            if a.delegado:
                return partes_deleg[a.ano]
            return partes[(int(obra_de(a).ide), a.ano, a.mes)]

        # Paso 6: idempotencia (F-051 R15): la fila de su `hmores_ide` si es
        # de su recurso, es `M*` (T18: un `ide` reutilizado puede caer en
        # una `H*`/`C*` de `partes`) y no es nuestra de otra asignación; si
        # no, la de su `synckey`, como siempre. Las dos en UNA lectura.
        # F-044 (R13, R30): con los de los vinculados, en la misma lectura.
        # F-069 (D20, R24): si algo trae comentario, la misma lectura trae
        # también el `tex`, la `obride` y el `con.est` de lo registrado, y
        # cada ya registrada decide su `tex_nuevo`; si no, la de siempre.
        claves_vin, ides_vin = paso.registradas(vinculados)
        tex = (self._decision_tex(forzada, destino_normal)
               if hay_comentarios(lineas) else None)
        por_sk, por_ide = self._cli.lineas_registradas(
            [synckey_de(a.registro_id) for a in escribir] + claves_vin,
            [por_id[a.registro_id].hmores_ide for a in escribir] + ides_vin,
            **({"con_tex": True} if tex else {}))
        paso.idempotencia(vinculados, por_sk, por_ide,
                          **({"tex": tex} if tex else {}))
        for a in escribir:
            propia = synckey_de(a.registro_id)
            hit = por_ide.get(int(por_id[a.registro_id].hmores_ide or 0))
            if (hit is None or hit.reside != a.recurso_ide
                    or not es_linea_mensual(hit)
                    or es_nuestra_de_otra(hit.synckey, propia)):
                hit = por_sk.get(propia)
            if hit is not None:
                a.accion = "ya_registrado"
                a.hmores_ide = hit.ide
                a.motivo = (f"ya registrada en Sigrid (línea {hit.ide}); "
                            f"no se duplica")
                if tex:
                    anotar_tex(a, tex(por_id[a.registro_id].comentario, hit))

        # Paso 6 bis: líneas SIN PARTIDA (ver ARCHITECTURE
        # `#regla-sin-partida`). Se emiten ANTES que los pisados y las
        # sobrecargas por la misma razón por la que el pisado va antes que
        # la sobrecarga: el aviso de después DA POR HECHO el de antes. La
        # identidad del pisado usa el `paride` a 0 de esta línea y la suma
        # de la sobrecarga incluye su `can`, así que la decisión que los
        # sostiene se lee primero.
        #
        # Y NO va dentro del bucle de partes de abajo: ese se salta los
        # partes que aún no existen porque contra un parte nuevo no puede
        # haber pisado. Aquí eso no vale: este aviso no habla de lo que ya
        # hay en Sigrid, sino de dónde se imputa lo que vamos a escribir.
        conflictos: list[Conflicto] = []
        for a in acciones:
            if not sin_partida(a):
                continue
            # Sin `.get` a propósito: el paso 5 dejó una entrada por cada
            # acción `escribir`, y de aquí a allí ninguna acción PASA a
            # serlo (el paso 6 solo las saca). Un `.get` con rama de
            # respaldo sería una guarda que ningún test puede ejercitar, y
            # que por tanto nadie mantiene. Lo mismo con `recurso_ide`: P1
            # omite toda línea que no lo tenga.
            parte_a = parte_de(a)
            conflictos.append(Conflicto(
                clave=clave_sin_partida(a),
                recurso_ide=int(a.recurso_ide), nombre=a.nombre,
                ano=a.ano, mes=a.mes, parte_cod=parte_a.cod,
                horide=a.hora_ide, hora_codigo=a.hora_codigo,
                lineas=[],          # no sustituye a nadie: no borra nada
                nuevas=[_nueva(a)], registros=[a.registro_id],
                motivo="sin_partida"))
            logger.warning(
                "[registro] sin partida recurso=%s registro=%s %s/%s: "
                "no se escribe sin confirmar", a.recurso_ide, a.registro_id,
                a.ano, a.mes)

        # F-044 (R16): los vinculados sin partida, cada uno con su clave.
        conflictos.extend(paso.sin_partida(vinculados))

        # Paso 7: conflictos (ver ARCHITECTURE `#regla-conflicto`) contra
        # las líneas de TODOS los partes del periodo, aunque el elegido sea
        # nuevo (F-037 R13): un choque con un parte CERRADO omite la acción
        # (en un cerrado no se escribe ni se borra) y prevalece; con uno En
        # registro es el conflicto de siempre, con el parte donde vive.
        pendientes = [a for a in acciones if a.accion == "escribir"]
        vin_pendientes = [v for v in vinculados if v.accion == "escribir"]
        en_cerrado: set[int] = set()
        # F-044 (R20-R23): con cada parte, los vinculados de ese parte, con
        # sus líneas en la MISMA lectura (R27). F-053 (R20, R21): el ámbito
        # de un delegado es su obra y mes: los partes del periodo de la obra
        # más lo del parte de delegación con esa `obride` y ese mes.
        for parte, grupo, vin_grupo, fuentes in self._ambitos(
                partes, partes_deleg, pendientes, vin_pendientes, obra_de):
            if not (grupo or vin_grupo) or not fuentes:
                continue            # sin partes en el periodo: nada choca
            existentes = []
            donde = {}
            for ps, dentro in fuentes:
                for ls in self._cli.lineas_del_parte(
                        int(ps.ide), [a.recurso_ide for a in grupo]
                        + [v.recurso_ide for v in vin_grupo]):
                    if dentro is None or dentro(ls):
                        existentes.append(ls)
                        donde[ls.ide] = ps
            mias = {synckey_de(a.registro_id) for a in grupo}
            # F-051 (R1, R3): las líneas al 0 % que se pueden editar, por
            # recurso. No son choque, no salen en ningún contexto y no
            # cuentan en la capacidad (ARCHITECTURE.md#regla-cero).
            lineas_cerradas = {ls.ide for ls in existentes
                               if donde[ls.ide].cod in parte.cerrados}
            pisables: dict[int, set[int]] = {}
            for a in grupo:
                pisables.setdefault(int(a.recurso_ide), set()).update(
                    ls.ide for ls in pisables_al_cero(
                        existentes, a, en_cerrado=lineas_cerradas,
                        mias=mias))
            por_clave: dict[str, Conflicto] = {}
            for a in grupo:
                k = clave_conflicto(a)
                suyas = pisables[int(a.recurso_ide)]
                choques = [ls for ls in existentes
                           if criterio_choque(ls, a, mias=mias)
                           and ls.ide not in suyas]
                if not choques:
                    continue        # nada previo con esa identidad
                cerrado = next((donde[ls.ide] for ls in choques
                                if donde[ls.ide].cod in parte.cerrados),
                               None)
                if cerrado is not None:
                    a.accion = "omitir"
                    a.motivo = motivo_choque(
                        cerrado.cod, self._nombre_estado(cerrado.est))
                    a.caa_ide, a.caa_cod, a.caa_motivo = 0, None, None
                    a.caa_aviso, a.caa_origen, a.caa_nota = None, None, None
                    en_cerrado.add(a.registro_id)
                    continue
                c = por_clave.get(k)
                if c is None:
                    contexto = [
                        ls for ls in existentes
                        if ls.reside == a.recurso_ide and ls not in choques
                        and es_linea_mensual(ls) and ls.ide not in suyas
                    ]
                    c = Conflicto(
                        clave=k, recurso_ide=int(a.recurso_ide or 0),
                        ano=parte.ano, mes=parte.mes,
                        parte_cod=donde[choques[0].ide].cod,
                        nombre=a.nombre, horide=a.hora_ide,
                        hora_codigo=a.hora_codigo,
                        lineas=choques, contexto=contexto)
                    por_clave[k] = c
                c.registros.append(a.registro_id)
                c.nuevas.append(_nueva(a))
            for c in por_clave.values():
                # F-051 (R4, R5): confirmado, edita (por `registro_id`) los
                # de menor `ide` y pone a 0 los que sobran; nunca borra.
                edita, c.a_cero_ides = repartir_choques(c.registros, c.lineas)
                c.edita_ide = min(edita.values())
            conflictos.extend(por_clave.values())
            self._emparejar_ceros(
                [a for a in grupo if a.accion == "escribir"
                 and not any(a.registro_id in c.registros
                             for c in por_clave.values())],
                existentes, donde, lineas_cerradas, mias)

            # Paso 7 bis: capacidad (ver ARCHITECTURE `#regla-capacidad`).
            # Va DESPUÉS de los pisados del mismo parte, y no antes: su
            # cifra ya presupone que todos ellos se confirman. Suma las
            # líneas de todos los partes del periodo y solo las acciones que
            # siguen siendo `escribir`.
            grupo = [a for a in grupo if a.accion == "escribir"]
            pisadas: dict[int, set[int]] = {}
            for c in por_clave.values():
                pisadas.setdefault(c.recurso_ide, set()).update(
                    ls.ide for ls in c.lineas)
            for recurso, ides in pisables.items():
                pisadas.setdefault(recurso, set()).update(ides)
            # Sin `or 0` a propósito: `grupo` solo tiene acciones «escribir»,
            # y P1 omite toda línea sin recurso, así que aquí `recurso_ide`
            # no puede ser nulo. Normalizarlo otra vez sería una guarda que
            # ningún test puede ejercitar, y que por tanto nadie mantiene.
            for recurso in sorted({int(a.recurso_ide) for a in grupo}):
                suyas = [a for a in grupo if int(a.recurso_ide) == recurso]
                cap = evaluar_capacidad(
                    [ls for ls in existentes if int(ls.reside) == recurso],
                    suyas, mias=mias, pisadas=pisadas.get(recurso, set()))
                if not cap.sobrecarga:
                    continue
                cabeza = suyas[0]
                conflictos.append(Conflicto(
                    clave=clave_sobrecarga(cabeza), recurso_ide=recurso,
                    ano=parte.ano, mes=parte.mes, parte_cod=parte.cod,
                    nombre=cabeza.nombre, horide=cabeza.hora_ide,
                    hora_codigo=cabeza.hora_codigo,
                    lineas=[],          # una sobrecarga NO borra nada
                    contexto=list(cap.contadas),
                    nuevas=[_nueva(a) for a in suyas],
                    registros=[a.registro_id for a in suyas],
                    motivo="sobrecarga",
                    suma_existente=round(cap.existente, 4),
                    suma_total=round(cap.total, 4),
                    exceso=round(cap.exceso, 4)))
                logger.warning(
                    "[registro] sobrecarga recurso=%s parte=%s existente=%s "
                    "nueva=%s total=%s", recurso, parte.cod,
                    cap.existente, cap.nueva, cap.total)
            conflictos.extend(paso.conflictos_del_parte(
                vin_grupo, existentes, donde, parte, lineas_cerradas,
                self._nombre_estado))

        # Una línea omitida por un parte cerrado ya no se escribe: su aviso
        # de «sin partida» del paso 6 bis no tiene nada que confirmar.
        conflictos = [c for c in conflictos
                      if not (c.motivo == "sin_partida"
                              and set(c.registros) <= en_cerrado)]
        # F-044 (R18): titular omitido ⇒ sus vinculados también.
        conflictos = paso.cerrar(acciones, vinculados, conflictos)

        _partes_de_rachas(rachas, acciones_inc)
        pf = Preflight(
            obra_destino=destino_normal, obra_origen=obra,
            forzada_pruebas=forzada,
            partes=[*(partes[k] for k in sorted(partes)),
                    *(r for _, r in sorted(partes_deleg.items())
                      if isinstance(r, ParteDestino))],
            acciones=acciones,
            conflictos=conflictos, incidencias=acciones_inc,
            rachas=rachas, cierres_racha=cierres, no_coincide=no_coincide_,
            vinculados=vinculados)
        if acciones_inc:
            logger.info(
                "[registro] incidencias obra=%s lineas=%s escribir=%s",
                destino_normal.codigo, len(acciones_inc),
                sum(a.accion == "escribir" for a in acciones_inc))
        logger.info(
            "[registro] preflight obra=%s partes=%s escribir=%s omitir=%s "
            "ya=%s conflictos=%s", destino_normal.codigo, len(pf.partes),
            pf.n_escribir, pf.n_omitir, pf.n_ya, len(conflictos))
        # El destino de postventa se adjunta para trazabilidad de la API.
        setattr(pf, "obra_postventa", destino_pv)
        # F-053: la obra del parte de delegación, para su alta (paso 9).
        setattr(pf, "obra_delegacion", obra_deleg)
        # OJO con el nombre: lo que viaja es una PARTIDA, no un capítulo
        # (ARCHITECTURE.md#regla-p5). El atributo conserva el nombre viejo
        # porque es contrato HTTP de /api/registro/preflight. Renombrarlo
        # obliga a tocar los tres servicios a la vez: es una feature aparte.
        # F-074 (R1): ya no hay casado por petición; es la partida de
        # postventa de la primera línea de postventa que se escribe o ya está
        # registrada, `{ide, cod, res}`) o None.
        setattr(pf, "capitulo_postventa", next(
            ({"ide": a.paride, "cod": a.partida_cod, "res": a.partida_res}
             for a in acciones if a.destino == "postventa"
             and a.accion in ("escribir", "ya_registrado")), None))
        # F-074 (R6): el preflight no lee presupuestos: sin catálogos (el
        # selector los pide a `/api/partidas/propuesta`).
        setattr(pf, "partidas_obra", [])
        setattr(pf, "partidas_postventa", [])
        return pf

    # ------------------------------------------------------------- #
    def proponer(self, *, empresa: int, obra: ObraEntrada, ano: int,
                 mes: int, lineas: list[dict]) -> dict:
        """F-050 (R8, R11): catálogo y propuesta de cada línea, SOLO
        LECTURA. F-074 (R8): es el único sitio, con el universo de
        postventa, donde corre la regla (`proponer_partida`, el casado de
        postventa y la de los vinculados): el preflight ya no la usa. F-074
        (R9, D6 b): `motivos` (`{clave: texto}`) de las líneas sin
        propuesta y `motivos_vinculados` (`{clave: {recurso: texto}}`) de
        las subfilas sin ella, solo si hay alguno.

        `lineas`: `{clave, recurso_ide, nombre, categoria, es_postventa}`
        y, F-044 (R9), opcionales `paride` (la elegida del titular) y
        `vinculados` (`[{recurso_ide, tipo, categoria, cod}]`): con alguno,
        la salida gana `vinculados` (`PasoVinculados.proponer`); sin ellos,
        la de siempre. La obra de otra empresa devuelve `ok` falso con el
        motivo (422 en la API); un fallo de lectura sube tal cual (502)."""
        origen = self._obra_origen(obra, empresa)
        if origen.empresa != empresa:
            return {"ok": False, "error": MOTIVO_EMPRESA_OBRA.format(
                cod=origen.codigo, emp_obra=origen.empresa,
                emp_linea=empresa)}
        nodos = construir_catalogo(
            self._cli.capitulos_de_obra(int(origen.ide)))
        normales = [l for l in lineas if not l["es_postventa"]]
        historial = []
        desde, hasta = ventana(ano, mes, self._st.propuesta_meses_atras)
        if normales:
            historial = self._cli.historial_partidas(
                sorted({l["recurso_ide"] for l in normales
                        if l["recurso_ide"]}), desde, hasta)
        nodos_pv: dict = {}
        partida_pv = None
        motivo_pv = None
        catalogo_pv = None
        if len(normales) < len(lineas):
            # Postventa (R11): su propuesta es el casado de `#regla-p5`.
            catalogo_pv = cargar_catalogo_postventa(self._cli, self._st,
                                                    empresa)
            partida_pv, motivo_pv = casar_postventa(catalogo_pv,
                                                    origen.codigo,
                                                    origen.nombre)
            nodos_pv = catalogo_pv.nodos
        delegacion = self._propuesta_delegacion(lineas, origen, nodos,
                                                catalogo_pv)
        propuestas: dict = {}
        mayores: dict = {}
        objetos: dict = {}
        # F-074 (R9, D6 b): por qué no hay propuesta, de cada línea sin ella.
        motivos: dict = {}
        for l in lineas:
            if l["recurso_ide"] and int(l["recurso_ide"]) in delegacion:
                # F-053 (R10, R11, R15): el delegado, la partida de
                # delegación de su obra de registro, o el motivo.
                r = delegacion[int(l["recurso_ide"])](l["es_postventa"])
                p = r if isinstance(r, Propuesta) else None
                de = nodos_pv if l["es_postventa"] else nodos
                objetos[l["clave"]] = p
                propuestas[l["clave"]] = asdict(p) if p else None
                mayores[l["clave"]] = mayor_inicial(p, de, l["categoria"])
                if p is None:
                    motivos[l["clave"]] = r
                continue
            if l["es_postventa"]:
                p = (Propuesta(partida_pv["ide"], partida_pv["cod"],
                               partida_pv["res"], "postventa")
                     if partida_pv else None)
                de = nodos_pv
            else:
                p = proponer_partida(nodos, historial, l["recurso_ide"],
                                     int(origen.ide), l["categoria"],
                                     l["nombre"])
                de = nodos
            objetos[l["clave"]] = p
            propuestas[l["clave"]] = asdict(p) if p else None
            mayores[l["clave"]] = mayor_inicial(p, de, l["categoria"])
            if p is None:
                motivos[l["clave"]] = (motivo_pv if l["es_postventa"]
                                       else motivo_sin_propuesta(nodos))
        salida = {"ok": True, "partidas_obra": catalogo(nodos),
                  "partidas_postventa": catalogo(nodos_pv),
                  "propuestas": propuestas, "mayor_inicial": mayores}
        if motivos:
            salida["motivos"] = motivos
        # F-068 (R15): la ventana del historial de los vinculados, la misma.
        motivos_vin: dict = {}
        vinculados = PasoVinculados(self._cli).proponer(
            origen_ide=int(origen.ide), nodos=nodos, nodos_pv=nodos_pv,
            lineas=lineas, propuestas=objetos, desde=desde, hasta=hasta,
            motivos=motivos_vin)
        if vinculados:
            salida["vinculados"] = vinculados
        if motivos_vin:
            salida["motivos_vinculados"] = motivos_vin
        return salida

    # ------------------------------------------------------------- #
    def _propuesta_delegacion(self, lineas: list[dict], origen: ObraEntrada,
                              nodos: dict, catalogo_pv) -> dict:
        """F-053 (R10, R11, R15; design §7.6): `{recurso: f(es_postventa) ->
        Propuesta | motivo}` de los delegados de `lineas`. Con F-053
        encendida, UNA lectura de horas (el tipo del recurso); las cuentas
        del presupuesto, una por obra y solo si algún delegado las pide (la
        de origen o, en postventa, la de postventa)."""
        aj = ajustes_de(self._st)
        recursos = sorted({int(l["recurso_ide"]) for l in lineas
                           if l["recurso_ide"]})
        if aj is None or not recursos:
            return {}
        horas = self._cli.horas_de_recursos(recursos)
        cuentas: dict[int, dict] = {}

        def de_obra(obra: ObraEntrada | None, de: dict, motivo: str | None):
            if obra is None:
                return motivo
            if int(obra.ide) not in cuentas:
                cuentas[int(obra.ide)] = self._cli.cuentas_del_presupuesto(
                    int(obra.ide))
            return partida_de_delegacion(
                de, cuentas[int(obra.ide)], aj.partidas, aj.subcuenta,
                obra=obra.codigo)

        def propuesta(es_postventa: bool):
            if es_postventa:
                return de_obra(catalogo_pv.obra, catalogo_pv.nodos,
                               catalogo_pv.motivo)
            return de_obra(origen, nodos, None)

        return {r: propuesta for r in recursos
                if es_delegado(tipo_de(horas, r), aj.tipos)}

    # ------------------------------------------------------------- #
    def ejecutar(self, *, obra: ObraEntrada, lineas: list[LineaEntrada],
                 pisar_claves: set[str] | None = None,
                 usuario: str | None = None,
                 incidencias: list[IncidenciaEntrada] | None = None,
                 ) -> ResultadoRegistro:
        """Pasos 0-10. Las incidencias (F-030) se escriben tras las líneas,
        en el mismo lote de sentencias; ningún conflicto las retiene (R28)
        y no salen en `escritas` (que es de las asignaciones), sino en
        `incidencias`, con el `hmores_ide` de cada línea escrita. Las que
        cambian de días (anexo R30, R45) editan la `fec` de su línea, en su
        sitio y sin parte nuevo.

        F-062 (design §7): primero los `UPDATE` de la `fec` (`editar` y
        `devolver`, releídos; un `CIZ` ajeno con su `can`, R14), luego los
        `INSERT` de la petición (un `CIZ` que va al parte del inicio, en
        ese parte y con su obra y centro, R5) y los de `cierres_racha`
        (R12). Ninguna sentencia `DELETE`."""
        pisar = {str(k) for k in (pisar_claves or set())}
        # Sin incidencias, la llamada de siempre (R2): ni un argumento más.
        pf = self.preflight(obra=obra, lineas=lineas, **(
            {"incidencias": incidencias} if incidencias else {}))
        destino_normal = pf.obra_destino
        destino_pv = getattr(pf, "obra_postventa", None)

        def obra_de(a: AccionLinea) -> ObraEntrada:
            return destino_pv if a.destino == "postventa" else destino_normal

        res = ResultadoRegistro(
            ok=True, obra_destino=destino_normal,
            forzada_pruebas=pf.forzada_pruebas, partes=pf.partes,
            omitidas=[{"registro_id": a.registro_id, "motivo": a.motivo}
                      for a in pf.acciones if a.accion == "omitir"],
            ya_registradas=[a.registro_id for a in pf.acciones
                            if a.accion == "ya_registrado"],
            ya_registradas_ide={a.registro_id: a.hmores_ide
                                for a in pf.acciones
                                if a.accion == "ya_registrado"},
            incidencias=pf.incidencias,
            rachas=pf.rachas, cierres_racha=pf.cierres_racha,
            no_coincide=pf.no_coincide,
        )
        inc_escribir = [a for a in pf.incidencias if a.accion == "escribir"]
        inc_editar = [a for a in pf.incidencias if a.accion == "editar"]
        cierres = self._cierres_a_escribir(pf, pisar)

        bloqueadas: set[int] = set()
        # Registros ya listados en `omitidas` por un aviso anterior. Empieza
        # vacío y no sembrado con las omisiones de las reglas: una acción
        # `omitir` no llega a ser conflicto (los conflictos solo agrupan
        # acciones `escribir`), así que los dos conjuntos son disjuntos por
        # construcción y sembrarlo sería una guarda que ningún test podría
        # ejercitar.
        omitidas_ya: set[int] = set()
        # F-044 (R26, R28): el aviso de un vinculado retiene SOLO a ese
        # vinculado (por titular y recurso), nunca al titular.
        vin_bloqueados: dict[tuple[int, int], tuple[str, bool]] = {}
        for c in pf.conflictos:
            if c.clave in pisar:
                res.pisadas.append(c.clave)
                continue
            res.pendientes_confirmacion.append(c)
            if c.vinculado:
                for r in c.registros:
                    vin_bloqueados.setdefault((r, c.recurso_ide),
                                              motivo_de_conflicto(c))
                continue
            bloqueadas.update(c.registros)
            # Un conflicto sin confirmar deja rastro en `omitidas`, salvo el
            # pisado: un pisado sin confirmar es un paso normal del flujo
            # («repite y marca pisar»), mientras que una sobrecarga (R28) o
            # una línea sin partida (F-013) son anomalías que tienen que
            # verse aunque nadie vuelva a ejecutar. `dedicacion-api` solo
            # mira este campo para escribir `asignacion.sigrid_estado`.
            #
            # La condición se escribe por lo que se EXCLUYE y no por lo que
            # se incluye: así un motivo nuevo deja rastro por defecto, que
            # es el lado seguro del error.
            if c.motivo == "pisado":
                continue
            motivo = (
                MOTIVO_SOBRECARGA.format(
                    total=c.suma_total, existente=c.suma_existente,
                    n=len(c.contexto), nueva=c.nueva_can)
                if c.motivo == "sobrecarga" else MOTIVO_SIN_PARTIDA)
            # Una misma línea puede estar retenida por MÁS DE UN aviso (sin
            # partida y sobrecarga a la vez). En `omitidas` sale UNA vez,
            # con el motivo del primero que la retuvo, que por el orden en
            # que se emiten es el que los demás presuponen. `dedicacion-api`
            # hace un UPDATE por entrada sobre la MISMA asignación: dos
            # entradas serían dos escrituras de las que solo sobrevive la
            # última, y un recuento de omitidas inflado en el front. Los
            # avisos completos siguen viéndose donde se decide, que es
            # `pendientes_confirmacion`.
            for r in c.registros:
                if r in omitidas_ya:
                    continue
                omitidas_ya.add(r)
                res.omitidas.append({"registro_id": r, "motivo": motivo})

        a_escribir = [a for a in pf.acciones
                      if a.accion == "escribir"
                      and a.registro_id not in bloqueadas]
        if not (a_escribir or inc_escribir or inc_editar or cierres):
            logger.info("[registro] nada que escribir (bloqueadas=%s)",
                        len(bloqueadas))
            return self._ejecutar_vinculados(res, pf, pisar, vin_bloqueados,
                                         lineas)

        # Paso 9 bis (F-051 R4, R5, R12): qué edita cada acción y qué se
        # pone a 0, comprobado contra Sigrid justo antes de escribir. Va
        # ANTES del alta de partes: la acción que edita no necesita parte
        # nuevo, y la que cae no tiene que dejar uno vacío.
        edita, ceros, cambiadas, leidas_inc = self._planear_ediciones(
            pf, a_escribir, pisar, [a.hmores_ide for a in inc_editar])
        # Anexo R30 (R45): la `fec` de una incidencia se edita con lo que
        # hay AHORA en Sigrid (la misma lectura); si una del par ya no se
        # puede editar, ninguna.
        no_editar_el_par(inc_editar, {
            a.hmores_ide for a in inc_editar
            if not sigue_editable(leidas_inc.get(a.hmores_ide), a,
                                  int(self._st.est_parte_activo))})
        inc_editar = [a for a in inc_editar if a.accion == "editar"]
        for a in a_escribir:
            if a.registro_id in cambiadas:
                res.omitidas.append({
                    "registro_id": a.registro_id,
                    "motivo": MOTIVO_LINEA_CAMBIADA.format(
                        ide=cambiadas[a.registro_id])})
        a_escribir = [a for a in a_escribir
                      if a.registro_id not in cambiadas]
        if not (a_escribir or inc_escribir or inc_editar or cierres):
            logger.info("[registro] nada que escribir (cambiadas=%s)",
                        len(cambiadas))
            return self._ejecutar_vinculados(res, pf, pisar, vin_bloqueados,
                                             lineas)
        a_insertar = [a for a in a_escribir if a.registro_id not in edita]

        # Paso 9: crear los partes que falten (por destino), solo para lo
        # que se inserta.
        por_parte = {(int(o.ide), p.ano, p.mes): p
                     for p in pf.partes if not p.delegacion
                     for o in [destino_normal, destino_pv] if o
                     and p.obra_cod == o.codigo}
        # (clave robusta: si ambos destinos coinciden —modo pruebas— es la
        #  misma entrada)
        # F-053 (R4, R5): el parte de delegación, por año; se crea si falta.
        por_ano = {p.ano: p for p in pf.partes if p.delegacion}
        # F-062 (R5): el `CIZ` que va al parte del inicio no pide parte.
        for a in sorted([*a_insertar, *(x for x in inc_escribir
                                        if x.hmoide_destino is None)],
                        key=lambda x: (x.ano, x.mes)):
            if getattr(a, "delegado", False):
                p = por_ano[a.ano]
                if not (p.existe and p.ide):
                    self._crear_parte_delegacion(
                        p, pf.obra_delegacion,
                        self._descripcion_delegacion(pf.forzada_pruebas))
                continue
            d = obra_de(a)
            clave = (int(d.ide), a.ano, a.mes)
            p = por_parte.get(clave)
            if p is None or (p.existe and p.ide):
                continue
            marca = (f" ({self._st.marca_pruebas})" if pf.forzada_pruebas
                     else "")
            # D13: `Parte <obra>`, como `partes` y Administración: el
            # complementario es «un parte más» del periodo.
            self._crear_parte(p, d, f"Parte {d.nombre or d.codigo}{marca}")

        # Paso 10: editar en su sitio, poner a 0 y, lo que no edita nada,
        # insertar. Ningún DELETE (F-051 R6, ARCHITECTURE.md#regla-cero).
        statements: list[dict] = []
        tex = self._st.marca_pruebas if pf.forzada_pruebas else None
        # F-069 (R23, D14): el `tex` de cada línea del titular, su
        # comentario (en pruebas, tras la marca); sin él, el de siempre.
        comentarios = {l.registro_id: l.comentario for l in lineas}

        def tex_linea(registro_id: int) -> str | None:
            return tex_de(comentarios.get(registro_id), tex)

        orden = sorted(a_escribir, key=lambda x: (x.ano, x.mes,
                                                  x.registro_id))
        for a in orden:
            ls = edita.get(a.registro_id)
            if ls is None:
                continue
            tex_a = tex_linea(a.registro_id)
            synckey = synckey_tras_editar(ls.synckey,
                                          synckey_de(a.registro_id))
            despues = {
                # `can` y `tot` ya vienen redondeados de las reglas, como
                # los de una inserción (`stmt_editar_linea` los recalcula
                # igual).
                "can": float(a.can), "pre": float(a.pre),
                "tot": float(a.tot),
                "horide": int(a.hora_ide), "hora_codigo": a.hora_codigo,
                "paride": int(a.paride or 0), "caaide": int(a.caa_ide or 0),
                "fecha_int": a.fecha_int, "synckey": synckey,
                "tex": ls.tex if tex_a is None else tex_a}
            statements.append(self._cli.stmt_editar_linea(
                ide=ls.ide, reside=int(ls.reside), can_leido=ls.can,
                synckey_leida=ls.synckey, horide=int(a.hora_ide),
                can=float(a.can), pre=float(a.pre),
                paride=int(a.paride or 0), caaide=int(a.caa_ide or 0),
                fecha_int=a.fecha_int, synckey=synckey, tex=tex_a))
            res.editadas.append(_traza("edita", a.registro_id, ls, despues))
            res.escritas.append(self._escrita(
                a, obra_de(a), ls.hmoide, ls.parte_cod, editada=True,
                hmores_ide=ls.ide))
        for registro_id, ls in ceros:
            statements.append(self._cli.stmt_poner_a_cero(
                ide=ls.ide, reside=int(ls.reside), can_leido=ls.can,
                synckey_leida=ls.synckey))
            res.a_cero.append(_traza("pone a 0", registro_id, ls, {
                **_fila(ls), "can": 0.0, "tot": 0.0}))

        # F-079 (ARCHITECTURE.md#regla-orden): el parte de cada inserción
        # (titulares, incidencias y cierres) y su `pos`, en bloques por
        # persona; UNA lectura de posiciones, solo si se inserta algo.
        titulares = []
        for a in orden:
            if a.registro_id in edita:
                continue
            d = obra_de(a)
            # F-053 (R4, R16): el delegado, en el parte de delegación, con
            # la obra de registro y el mes de su línea.
            titulares.append((a, d, por_ano[a.ano] if a.delegado
                              else por_parte[(int(d.ide), a.ano, a.mes)]))
        # F-062 (R5): el `CIZ` que va al parte del inicio, en ese parte y
        # con su obra y centro (la partida y la cuenta ya son las suyas).
        incidencias = []
        for a in sorted(inc_escribir, key=lambda x: (x.ano, x.mes, x.id)):
            if a.hmoide_destino is not None:
                d, hmoide = (_obra_de_linea(a.obride, a.cenide),
                             int(a.hmoide_destino))
            else:
                d = destino_normal
                p = por_parte[(int(d.ide), a.ano, a.mes)]
                hmoide = int(p.ide)
                a.parte_cod = p.cod
            incidencias.append((a, d, hmoide))
        pos = self._posiciones_fase_t(pf, [
            *((int(p.ide), int(a.recurso_ide), (0, a.registro_id),
               synckey_de(a.registro_id)) for a, _, p in titulares),
            *((hmoide, int(a.recurso_ide),
               (1, a.fecha_int, a.rol != "ini", a.id),
               synckey_incidencia(a.id, a.rol))
              for a, _, hmoide in incidencias),
            *((int(c.hmoide), int(c.recurso_ide), (2, c.fecha_int, c.synckey),
               c.synckey) for c in cierres)])

        for a, d, p in titulares:
            hmoide = int(p.ide)
            statements.append(self._cli.stmt_insert_linea(
                hmoide=hmoide, obra=d, reside=int(a.recurso_ide),
                pos=pos[(hmoide, synckey_de(a.registro_id))],
                fecha_int=a.fecha_int, horide=int(a.hora_ide),
                can=float(a.can), pre=float(a.pre),
                ano=a.ano, mes=a.mes, synckey=synckey_de(a.registro_id),
                tex=tex_linea(a.registro_id), paride=int(a.paride or 0),
                caaide=int(a.caa_ide or 0)))
            res.escritas.append(self._escrita(a, d, hmoide, p.cod,
                                              editada=False))

        # Anexo R30 (R41, R46): la `fec` de cada línea de incidencia que
        # cambia de día, con la guarda de F-051 y su código; las dos de un
        # par, juntas. El log, antes de enviar, con todo lo releído. D16: la
        # guarda exige además la `fec` releída (la `fec_antes`, que
        # `sigue_editable` ya comprobó): si cambia antes del `UPDATE`, no se
        # pisa y `_comprobar_escrito` la saca a `omitir`.
        for a in sorted(inc_editar, key=lambda x: (x.ano, x.mes, x.id)):
            ls = leidas_inc[a.hmores_ide]
            logger.info("[registro] edita fec incidencia ide=%s parte=%s "
                        "incidencia=%s rol=%s antes=%s fec=%s", ls.ide,
                        ls.parte_cod, a.id, a.rol, _fila_incidencia(ls),
                        a.fecha_int)
            # F-062 (R14, D12): un `CIZ` ajeno, con SU `can` leído.
            statements.append(self._cli.stmt_editar_fecha_incidencia(
                ide=ls.ide, reside=int(ls.reside), hora_codigo=a.hora_codigo,
                synckey_leida=ls.synckey, fecha_int=a.fecha_int,
                fec_leida=ls.fecha_int,
                can_leido=float(a.can_leido or 0.0) if a.ajena else 0.0))

        # F-030 (R24): las dos líneas de cada incidencia, `can = 0` (así
        # `tot = 0`) y su propia `synckey`.
        for a, d, hmoide in incidencias:
            statements.append(self._cli.stmt_insert_linea(
                hmoide=hmoide, obra=d, reside=int(a.recurso_ide),
                pos=pos[(hmoide, synckey_incidencia(a.id, a.rol))],
                fecha_int=a.fecha_int, horide=int(a.hora_ide), can=0.0,
                pre=float(a.pre),
                ano=a.ano, mes=a.mes, synckey=synckey_incidencia(a.id, a.rol),
                tex=tex, paride=int(a.paride or 0),
                caaide=int(a.caa_ide or 0)))

        # F-062 (R12): los cierres del mes anterior, `can = tot = 0`, en
        # el parte que eligió el preflight, con la obra, el centro, la
        # partida y la cuenta del inicio y la hora `CIZ` del recurso.
        for c in cierres:
            hmoide = int(c.hmoide)
            logger.info("[registro] cierre de racha recurso=%s inicio=%s "
                        "fec=%s parte=%s", c.recurso_ide, c.inicio_ide,
                        c.fecha_int, c.parte_cod)
            statements.append(self._cli.stmt_insert_linea(
                hmoide=hmoide, obra=_obra_de_linea(c.obride, c.cenide),
                reside=int(c.recurso_ide), pos=pos[(hmoide, c.synckey)],
                fecha_int=c.fecha_int, horide=int(c.hora_ide), can=0.0,
                pre=float(c.pre), ano=c.fecha_int // 10000,
                mes=c.fecha_int // 100 % 100, synckey=c.synckey, tex=tex,
                paride=int(c.paride or 0), caaide=int(c.caaide or 0)))

        afectadas = self._cli.escribir(statements)
        logger.info("[registro] escritas=%s editadas=%s a_cero=%s "
                    "borradas=%s filas=%s usuario=%s ts=%s",
                    len(res.escritas), len(res.editadas), len(res.a_cero),
                    res.borradas, afectadas, usuario,
                    datetime.now(timezone.utc).isoformat())
        self._comprobar_escrito(res, inc_escribir, inc_editar, cierres)
        return self._ejecutar_vinculados(res, pf, pisar, vin_bloqueados,
                                             lineas)

    # ------------------------------------------------------------- #
    def _ejecutar_vinculados(self, res: ResultadoRegistro, pf: Preflight,
                             pisar: set[str], bloqueados: dict,
                             lineas: list[LineaEntrada] = ()
                             ) -> ResultadoRegistro:
        """F-044 (R24, R28): los vinculados, DESPUÉS de los titulares y de
        su relectura (`EscrituraVinculados`). Sin vinculados, nada. F-069
        (R23): con el comentario de cada vinculado de `lineas`, para su
        `tex`."""
        if not pf.vinculados:
            return self._actualizar_tex(res, pf)
        destino_normal = pf.obra_destino
        destino_pv = getattr(pf, "obra_postventa", None)
        marca = (f" ({self._st.marca_pruebas})" if pf.forzada_pruebas
                 else "")

        def obra_de(a) -> ObraEntrada:
            return destino_pv if a.destino == "postventa" else destino_normal

        # F-053 (R17): el vinculado de un delegado, al parte de delegación
        # de su año (lo crea si falta, como su titular).
        por_ano = {p.ano: p for p in pf.partes if p.delegacion}
        EscrituraVinculados(
            self._cli, est=int(self._st.est_parte_activo),
            paso_pos=int(self._st.paso_pos),
            tex=self._st.marca_pruebas if pf.forzada_pruebas else None,
            obra_de=obra_de,
            crear_parte=lambda p, d: self._crear_parte(
                p, d, f"Parte {d.nombre or d.codigo}{marca}"),
            parte_delegacion=lambda av: por_ano[av.ano],
            crear_parte_delegacion=lambda p: self._crear_parte_delegacion(
                p, pf.obra_delegacion,
                self._descripcion_delegacion(pf.forzada_pruebas)),
            traza=_traza,
            comentarios={(l.registro_id, int(v.recurso_ide)): v.comentario
                         for l in lineas for v in l.vinculados},
            # F-079 (R3, R7): la persona de cada titular y su línea en
            # Sigrid (la editada o la ya registrada), para el ancla.
            orden_persona={a.registro_id: clave_persona(
                a.nombre, int(a.recurso_ide or 0)) for a in pf.acciones},
            titular_ide={
                **{a.registro_id: int(a.hmores_ide) for a in pf.acciones
                   if a.accion == "ya_registrado" and a.hmores_ide},
                **{e["registro_id"]: int(e["hmores_ide"])
                   for e in res.escritas if e.get("hmores_ide")}},
        ).ejecutar(res, pf.partes, pf.vinculados, pf.conflictos, pisar,
                   bloqueados)
        return self._actualizar_tex(res, pf)

    # ------------------------------------------------------------- #
    def _actualizar_tex(self, res: ResultadoRegistro,
                        pf: Preflight) -> ResultadoRegistro:
        """F-069 (D20, R26; design §6.5): el último paso de `ejecutar`, tras
        titulares y vinculados. Las ya registradas con `tex_nuevo` se releen
        (`lineas_para_editar`, una lectura, solo si hay alguna) y, si siguen
        valiendo (nuestras, de su recurso y hora, sin enlaces y En
        registro), `stmt_editar_tex` en un lote: solo el `tex`, con la
        guarda de F-051 y, en pruebas, `AND obride = ?`. Se comprueba al
        releer: la que no quedó con su `tex`, al log y fuera de
        `tex_actualizadas`. Nunca `DELETE`."""
        piezas = [(a, None) for a in pf.acciones
                  if a.accion == "ya_registrado" and a.tex_nuevo
                  and a.hmores_ide]
        piezas += [(v, v.recurso_ide) for v in pf.vinculados
                   if v.accion == "ya_registrado" and v.tex_nuevo
                   and v.hmores_ide]
        if not piezas:
            return res
        leidas = self._cli.lineas_para_editar([p.hmores_ide
                                               for p, _ in piezas])
        obride = (int(pf.obra_destino.ide or 0) if pf.forzada_pruebas
                  else None)
        statements, enviadas = [], []
        for p, vinculado in piezas:
            ls = leidas.get(int(p.hmores_ide))
            if not self._tex_sigue_valiendo(ls, p, vinculado is not None):
                logger.warning("[registro] no se cambia el tex de la linea "
                               "%s (registro %s): ya no vale", p.hmores_ide,
                               p.registro_id)
                continue
            statements.append(self._cli.stmt_editar_tex(
                ide=ls.ide, reside=int(ls.reside), can_leido=ls.can,
                synckey_leida=ls.synckey, tex=p.tex_nuevo,
                hora=p.hora_codigo if vinculado is not None else None,
                obride=obride))
            enviadas.append((p, vinculado, ls))
        if not statements:
            return res
        afectadas = self._cli.escribir(statements)
        _, por_ide = self._cli.lineas_registradas(
            [], [ls.ide for *_, ls in enviadas], con_tex=True)
        for p, vinculado, ls in enviadas:
            hit = por_ide.get(ls.ide)
            if hit is None or (hit.tex or "").strip() != p.tex_nuevo.strip():
                logger.warning("[registro] la guarda no dejo cambiar el tex "
                               "de la linea %s (registro %s)", ls.ide,
                               p.registro_id)
                continue
            res.tex_actualizadas.append(
                {"registro_id": p.registro_id,
                 **({"vinculado_ide": vinculado}
                    if vinculado is not None else {}),
                 "hmores_ide": ls.ide, "tex": p.tex_nuevo})
        logger.info("[registro] tex actualizados=%s filas=%s",
                    len(res.tex_actualizadas), afectadas)
        return res

    def _tex_sigue_valiendo(self, ls, p, vinculado: bool) -> bool:
        """F-069 (D20): la línea releída sigue siendo nuestra, del recurso,
        de su hora (`M*` el titular; la suya el vinculado), sin enlaces y
        en un parte En registro."""
        return (ls is not None and not ls.enlazada
                and ls.reside == p.recurso_ide
                and (ls.synckey or "").strip().startswith(PREFIJO_NUESTRAS)
                and ls.parte_est == int(self._st.est_parte_activo)
                and (es_de_la_hora(ls, p.hora_codigo) if vinculado
                     else es_linea_mensual(ls)))

    # ------------------------------------------------------------- #
    @staticmethod
    def _cierres_a_escribir(pf: Preflight, pisar: set[str]) -> list:
        """F-062 (R12): los `cierres_racha` que se escriben: los
        `escribir` del preflight. R31 (D17): el que `requiere_confirmar` y
        no trae su `clave` en `pisar_claves` pasa a `pendiente` y no se
        escribe (no es un conflicto ni va a `pendientes_confirmacion`)."""
        for c in pf.cierres_racha:
            if (c.accion == "escribir" and c.requiere_confirmar
                    and c.clave not in pisar):
                c.accion = "pendiente"
                c.motivo = MOTIVO_CIERRE_PENDIENTE.format(
                    motivo=c.motivo, clave=c.clave)
        return [c for c in pf.cierres_racha if c.accion == "escribir"]

    # ------------------------------------------------------------- #
    def _posiciones_fase_t(self, pf: Preflight, elementos: list[tuple]
                           ) -> dict[tuple[int, str], int]:
        """F-079 (R1-R6, R9, R14, R15; design §2): la `pos` de cada
        inserción de la fase T, `{(hmoide, synckey): pos}`. `elementos`:
        `(hmoide, recurso, suborden, synckey)` de los titulares, las
        incidencias y los cierres que se insertan. Por parte, un bloque por
        persona (sus líneas por `suborden`: titulares por `registro_id`,
        incidencias por fecha y cierres), con su ancla y la reserva de los
        vinculados que irán detrás de cada titular; los que van al final,
        por su nombre (el de una línea suya de la petición). UNA lectura de
        posiciones de todos los partes; sin inserciones, ninguna.

        F-090 (R1-R6, R12): en el parte de delegación, que junta todas las
        obras y los meses del año, no se busca ancla: lo nuevo va entero al
        final, para que cada obra quede seguida."""
        if not elementos:
            return {}
        nombres: dict[int, str] = {}
        registros: dict[int, set[int]] = {}
        for a in pf.acciones:
            if a.recurso_ide is None:
                continue
            registros.setdefault(int(a.recurso_ide), set()).add(a.registro_id)
            if (a.nombre or "").strip():
                nombres.setdefault(int(a.recurso_ide), a.nombre)
        # R6: los vinculados que se insertarán detrás de cada titular.
        reserva: dict[str, int] = {}
        for v in pf.vinculados:
            if v.accion == "escribir" and not v.linea_cero:
                k = synckey_de(v.registro_id)
                reserva[k] = reserva.get(k, 0) + 1
        por_parte: dict[int, dict[int, list[tuple]]] = {}
        for hmoide, recurso, suborden, sk in elementos:
            por_parte.setdefault(hmoide, {}).setdefault(recurso, []).append(
                (suborden, sk))
        leidas = self._cli.posiciones_de_partes(sorted(por_parte))
        # Con el `ide` que dejó su alta, si se ha creado en esta petición.
        delegacion = {p.ide for p in pf.partes if p.delegacion}
        pos: dict[tuple[int, str], int] = {}
        for hmoide, personas in por_parte.items():
            lineas = leidas.get(hmoide, [])
            bloques = [
                Bloque(orden=clave_persona(nombres.get(recurso), recurso),
                       ancla=(None if hmoide in delegacion
                              else ancla_persona(
                                  lineas, recurso_ide=recurso,
                                  registros=registros.get(recurso, set()))),
                       claves=tuple(sk for _, sk in sorted(suyas)),
                       reserva={sk: reserva[sk] for _, sk in suyas
                                if sk in reserva})
                for recurso, suyas in personas.items()]
            pos.update({(hmoide, sk): p for sk, p in colocar(
                lineas, bloques, int(self._st.paso_pos)).items()})
        return pos

    # ------------------------------------------------------------- #
    def _planear_ediciones(self, pf: Preflight, a_escribir: list,
                           pisar: set[str], inc_ides: list[int]
                           ) -> tuple[dict, list, dict, dict]:
        """Paso 9 bis, F-051 (design §6.4, 1-2): `({registro_id: línea a
        editar}, [(registro_id, línea a poner a 0)], {registro_id: ide que
        ha cambiado}, {ide: línea de incidencia releída})`, con las líneas
        tal y como están AHORA en Sigrid (una lectura, R12; con las de las
        incidencias que cambian de días, anexo R30 R45). Si la línea al
        0 % ya no es pisable, cae su acción; si un choque ya no lo es, cae
        el pisado entero."""
        escribibles = {a.registro_id: a for a in a_escribir}
        mias = {synckey_de(a.registro_id) for a in pf.acciones}
        # (qué, ide, registro_id, acción de referencia, criterio, caen)
        piezas: list[tuple] = [
            ("edita", int(a.linea_cero["ide"]), a.registro_id, a, "cero",
             (a.registro_id,))
            for a in a_escribir if a.linea_cero]
        # Las líneas al 0 % nunca son choque (paso 7), así que solo los
        # pisados pueden compartir línea: se reparte una vez.
        usadas: set[int] = set()
        for c in pf.conflictos:
            regs = sorted(r for r in c.registros if r in escribibles)
            # R32 de hoy: un pisado confirmado solo toca algo si al menos
            # uno de sus registros llega a escribirse.
            # F-044 (R26): el pisado de un vinculado lo edita su paso
            # (`EscrituraVinculados`), nunca el titular.
            if c.clave not in pisar or not regs or c.vinculado:
                continue
            libres = [ls for ls in c.lineas if ls.ide not in usadas]
            usadas.update(ls.ide for ls in libres)
            por_reg, a_cero = repartir_choques(regs, libres)
            piezas += [("edita", ide, r, escribibles[r], "choque",
                        tuple(regs)) for r, ide in por_reg.items()]
            piezas += [("a_cero", ide, regs[0], escribibles[regs[0]],
                        "choque", tuple(regs)) for ide in a_cero]
        if not piezas and not inc_ides:
            return {}, [], {}, {}
        leidas = self._cli.lineas_para_editar(
            [pz[1] for pz in piezas] + list(inc_ides))
        cambiadas: dict[int, int] = {}
        for _, ide, _, a, criterio, caen in piezas:
            if not self._sigue_valiendo(leidas.get(ide), a, criterio, mias):
                for r in caen:
                    cambiadas.setdefault(r, ide)
        edita = {r: leidas[ide] for que, ide, r, *_ in piezas
                 if que == "edita" and r not in cambiadas}
        ceros = [(r, leidas[ide]) for que, ide, r, *_ in piezas
                 if que == "a_cero" and r not in cambiadas]
        return edita, ceros, cambiadas, {i: leidas.get(i) for i in inc_ides}

    def _sigue_valiendo(self, ls, a: AccionLinea, criterio: str,
                        mias: set[str]) -> bool:
        """R12: la línea sigue existiendo, es `M*`, sin enlaces, en un
        parte En registro y, según a qué iba, al 0 % y pisable por la
        acción (R1) o con la misma identidad que ella (choque)."""
        if (ls is None or ls.enlazada or not es_linea_mensual(ls)
                or ls.parte_est != int(self._st.est_parte_activo)):
            return False
        if criterio == "cero":
            return bool(pisables_al_cero([ls], a, en_cerrado=set(),
                                         mias=mias))
        return criterio_choque(ls, a, mias=mias)

    @staticmethod
    def _escrita(a: AccionLinea, d: ObraEntrada, hmoide, parte_cod,
                 *, editada: bool, hmores_ide: int | None = None) -> dict:
        e = {"registro_id": a.registro_id, "hmoide": hmoide,
             "parte_cod": parte_cod, "obra_cod": d.codigo,
             "destino": a.destino, "hora_codigo": a.hora_codigo,
             "partida_cod": a.partida_cod, "caa_cod": a.caa_cod,
             "can": a.can, "pre": a.pre, "tot": a.tot, "editada": editada}
        if hmores_ide is not None:
            e["hmores_ide"] = hmores_ide
        return e

    def _comprobar_escrito(self, res: ResultadoRegistro,
                           inc_escritas: list[AccionIncidencia],
                           inc_editadas: list[AccionIncidencia],
                           cierres: list | None = None) -> None:
        """Paso 10, relectura (R13, R16): el `hmores_ide` de cada insertada
        por su `synckey`; una editada que no tiene lo escrito (la guarda no
        la cambió) sale de `escritas` y va a `omitidas`; una puesta a 0 que
        no quedó a 0, al log. UNA lectura, la de siempre, que también trae
        el `hmores_ide` de las líneas de incidencia escritas (F-030) y las
        de `fec` editada (anexo R30, R45: sin la `fec` nueva, `omitir`;
        nunca se inserta en su lugar). F-062 (R12): también el de cada
        cierre de racha escrito, por su `synckey`."""
        cierres = list(cierres or [])
        por_sk, por_ide = self._cli.lineas_registradas(
            [synckey_de(e["registro_id"]) for e in res.escritas]
            + [synckey_incidencia(a.id, a.rol) for a in inc_escritas]
            + [c.synckey for c in cierres],
            [t["ide"] for t in res.editadas + res.a_cero]
            + [a.hmores_ide for a in inc_editadas])
        for a in inc_escritas:
            hit = por_sk.get(synckey_incidencia(a.id, a.rol))
            if hit is not None:
                a.hmores_ide = hit.ide
        for c in cierres:
            hit = por_sk.get(c.synckey)
            if hit is not None:
                c.hmores_ide = hit.ide
        for a in inc_editadas:
            hit = por_ide.get(a.hmores_ide)
            if hit is None or hit.fecha_int != a.fecha_int:
                logger.warning("[registro] la guarda no dejo editar la fec "
                               "de la linea %s (incidencia %s %s)",
                               a.hmores_ide, a.id, a.rol)
                a.accion, a.fec_antes = "omitir", None
                a.motivo = MOTIVO_INC_CAMBIADA.format(ide=a.hmores_ide)
        trazas = {t["registro_id"]: t for t in res.editadas}
        for e in list(res.escritas):
            if not e["editada"]:
                hit = por_sk.get(synckey_de(e["registro_id"]))
                if hit is not None:
                    e["hmores_ide"] = hit.ide
                continue
            t = trazas[e["registro_id"]]
            hit = por_ide.get(t["ide"])
            if hit is None or abs(float(hit.can or 0.0)
                                  - t["despues"]["can"]) >= 0.000001 \
                    or (hit.synckey or "").strip() != t["despues"]["synckey"]:
                logger.warning("[registro] la guarda no dejo editar la "
                               "linea %s (registro %s)", t["ide"],
                               e["registro_id"])
                res.escritas.remove(e)
                res.editadas.remove(t)
                res.omitidas.append({
                    "registro_id": e["registro_id"],
                    "motivo": MOTIVO_LINEA_CAMBIADA.format(ide=t["ide"])})
        for t in list(res.a_cero):
            hit = por_ide.get(t["ide"])
            if hit is None or float(hit.can or 0.0) != 0.0:
                logger.warning("[registro] no quedo a 0 la linea %s "
                               "(parte %s, registro %s)", t["ide"],
                               t["parte_cod"], t["registro_id"])
                res.a_cero.remove(t)
