# infrastructure/db/repositories.py
"""Implementación PostgreSQL de los puertos de persistencia.

Todos los repositorios comparten la misma Session; la frontera
transaccional la marca SqlAlchemyUnitOfWork (commit/rollback único).
"""
from __future__ import annotations

import dataclasses
import logging
from decimal import Decimal
from typing import Any

from sqlalchemy import Select, delete, distinct, func, literal, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session, sessionmaker

from domain.empresas import empresa_de_baja
from domain.incidencias import letra_y_nombre
from domain.normalizacion import texto_o_none as _texto
from domain.vigencia import vigente_en
from domain.vinculados import ESTADO_VINCULADO, ResultadoVinculos
from domain.models import (
    Empresa,
    EstadoPeriodo,
    EventoPendiente,
    ImporteMes,
    Incidencia,
    Linea,
    Obra,
    Periodo,
    RecursoVinculado,
    ResultadoSyncMaestro,
    SubfilaVinculado,
    TipoEvento,
    TipoIncidencia,
    Trabajador,
)
from infrastructure.db.orm_models import (
    AsignacionORM,
    AsignacionVinculadoORM,
    EmpresaORM,
    EventoORM,
    ImporteVinculadoORM,
    IncidenciaORM,
    ObraORM,
    PeriodoORM,
    RecursoVinculadoORM,
    TipoIncidenciaORM,
    TrabajadorORM,
)

logger = logging.getLogger(__name__)

#: F-054 (R23): el motivo de la traza de una entrada aceptada de Sigrid.
MOTIVO_TRAIDA_DE_SIGRID = "traída de Sigrid"
#: Longitud de `asignacion.sigrid_parte_cod` (`String(24)`, `orm_models.py`).
_PARTE_COD_MAX = 24


# ----------------------------------------------------------------------
# Trabajadores
# ----------------------------------------------------------------------
class PgTrabajadorRepository:
    def __init__(self, session: Session) -> None:
        self._s = session

    def sincronizar(self, filas: list[dict[str, Any]]) -> ResultadoSyncMaestro:
        actuales = {t.ide: t for t in self._s.scalars(select(TrabajadorORM)).all()}
        recibidos: set[int] = set()
        altas = actualizados = 0
        for fila in filas:
            ide = int(fila["ide"])
            recibidos.add(ide)
            existente = actuales.get(ide)
            if existente is None:
                self._s.add(
                    TrabajadorORM(
                        ide=ide,
                        cod=_texto(fila.get("cod")),
                        nombre=_texto(fila.get("nombre")) or f"(sin nombre {ide})",
                        dni=_texto(fila.get("dni")),
                        categoria=_texto(fila.get("categoria")),
                        activo=True,
                        empresa=_entero(fila.get("empresa")),
                        fecha_baja=_fecha(fila.get("fecha_baja")),
                    )
                )
                altas += 1
            else:
                cambio = (
                    existente.nombre != (_texto(fila.get("nombre")) or existente.nombre)
                    or existente.dni != _texto(fila.get("dni"))
                    or existente.categoria != _texto(fila.get("categoria"))
                    or existente.cod != _texto(fila.get("cod"))
                    or existente.empresa != _entero(fila.get("empresa"))
                    or existente.fecha_baja != _fecha(fila.get("fecha_baja"))
                    or not existente.activo
                )
                existente.cod = _texto(fila.get("cod"))
                existente.nombre = _texto(fila.get("nombre")) or existente.nombre
                existente.dni = _texto(fila.get("dni"))
                existente.categoria = _texto(fila.get("categoria"))
                existente.empresa = _entero(fila.get("empresa"))
                existente.fecha_baja = _fecha(fila.get("fecha_baja"))
                existente.activo = True
                if cambio:
                    actualizados += 1
        desactivados = 0
        for ide, orm in actuales.items():
            if ide not in recibidos and orm.activo:
                orm.activo = False
                desactivados += 1
        return ResultadoSyncMaestro(
            recibidos=len(recibidos),
            altas=altas,
            actualizados=actualizados,
            desactivados=desactivados,
        )

    def listar_para_periodo(self, periodo_id: int) -> list[Trabajador]:
        """Vigentes en el mes del periodo más los que tienen líneas en él,
        con `activo` = «vigente en ese mes» (F-026 R15,
        `domain.vigencia.vigente_en`). Cuadrante, resumen, copia y export
        del mes salen de aquí, así que todos pasan a ser por mes."""
        periodo = self._s.get(PeriodoORM, periodo_id)
        con_lineas = select(AsignacionORM.trabajador_ide).where(
            AsignacionORM.periodo_id == periodo_id
        )
        ides_con_lineas = set(self._s.scalars(con_lineas).all())
        stmt = (
            select(TrabajadorORM)
            .where(TrabajadorORM.activo.is_(True) | TrabajadorORM.ide.in_(con_lineas))
            .order_by(TrabajadorORM.nombre)
        )
        listados = []
        for orm in self._s.scalars(stmt).all():
            vigente = vigente_en(orm.activo, orm.fecha_baja, periodo.anio, periodo.mes)
            if vigente or orm.ide in ides_con_lineas:
                listados.append(
                    dataclasses.replace(_a_trabajador(orm), activo=vigente)
                )
        return listados

    def obtener(self, ide: int) -> Trabajador | None:
        orm = self._s.get(TrabajadorORM, ide)
        return _a_trabajador(orm) if orm else None

    def empresas_activas(self) -> set[int]:
        """Empresas con al menos un trabajador activo (F-024, R1)."""
        stmt = select(distinct(TrabajadorORM.empresa)).where(
            TrabajadorORM.activo.is_(True), TrabajadorORM.empresa.is_not(None)
        )
        return set(self._s.scalars(stmt).all())


# ----------------------------------------------------------------------
# Obras
# ----------------------------------------------------------------------
#: Columnas de la entrada VAR que `sincronizar` copia tal cual de la fila
#: (F-039, R13, docs/ARCHITECTURE.md#regla-var).
_REGISTRO_VAR = ("registro_obra_ide", "registro_obra_cod", "registro_paride")
#: F-074 (R11): la partida de postventa de la obra en el universo (o su
#: motivo), que `sincronizar` copia tal cual de la fila; `None` si la fila no
#: la trae (las entradas VAR).
_POSTVENTA = ("postventa_partida_ide", "postventa_partida_cod",
              "postventa_partida_res", "postventa_motivo")


class PgObraRepository:
    def __init__(self, session: Session) -> None:
        self._s = session

    def sincronizar(self, filas: list[dict[str, Any]]) -> ResultadoSyncMaestro:
        actuales = {o.ide: o for o in self._s.scalars(select(ObraORM)).all()}
        recibidos: set[int] = set()
        altas = actualizados = 0
        for fila in filas:
            ide = int(fila["ide"])
            cod = _texto(fila.get("cod"))
            if not cod:
                logger.warning("Obra %s sin código; omitida", ide)
                continue
            recibidos.add(ide)
            # Las dos marcas las decide `depurar_obras` (F-025, R13):
            # `activa` por estado y `admite_postventa` por el universo.
            activa = fila["activa"]
            admite = fila["admite_postventa"]
            # Obra y partida de registro de una entrada VAR (F-039, R13);
            # `None` en las obras normales, que no traen las claves. F-074
            # (R11): y la partida de postventa del universo o su motivo.
            registro = {campo: fila.get(campo)
                        for campo in (*_REGISTRO_VAR, *_POSTVENTA)}
            existente = actuales.get(ide)
            if existente is None:
                self._s.add(
                    ObraORM(
                        ide=ide,
                        cod=cod,
                        descripcion=_texto(fila.get("descripcion")) or "",
                        estado_sigrid=_texto(fila.get("estado_sigrid")),
                        activa=activa,
                        empresa=_entero(fila.get("empresa")),
                        admite_postventa=admite,
                        **registro,
                    )
                )
                altas += 1
            else:
                cambio = (
                    existente.cod != cod
                    or existente.descripcion != (_texto(fila.get("descripcion")) or "")
                    or existente.estado_sigrid != _texto(fila.get("estado_sigrid"))
                    or existente.empresa != _entero(fila.get("empresa"))
                    or existente.activa != activa
                    or existente.admite_postventa != admite
                    or any(getattr(existente, campo) != valor
                           for campo, valor in registro.items())
                )
                existente.cod = cod
                existente.descripcion = _texto(fila.get("descripcion")) or ""
                existente.estado_sigrid = _texto(fila.get("estado_sigrid"))
                existente.empresa = _entero(fila.get("empresa"))
                existente.activa = activa
                existente.admite_postventa = admite
                for campo, valor in registro.items():
                    setattr(existente, campo, valor)
                if cambio:
                    actualizados += 1
        # La que no llega (excluida por estado y fuera del universo) se queda
        # sin ninguna marca, como antes de F-025 (R14).
        desactivadas = 0
        for ide, orm in actuales.items():
            if ide not in recibidos and (orm.activa or orm.admite_postventa):
                orm.activa = False
                orm.admite_postventa = False
                desactivadas += 1
            if ide not in recibidos:
                # F-074 (R11): fuera del universo pedido, sin partida de
                # postventa ni motivo (como una obra aún sin sincronizar).
                for campo in _POSTVENTA:
                    setattr(orm, campo, None)
        return ResultadoSyncMaestro(
            recibidos=len(recibidos),
            altas=altas,
            actualizados=actualizados,
            desactivados=desactivadas,
        )

    def listar_para_periodo(self, periodo_id: int) -> list[Obra]:
        usadas = select(AsignacionORM.obra_ide).where(
            AsignacionORM.periodo_id == periodo_id
        )
        # Ofrecidas: activas (normal), las que admiten postventa (`Postv-`,
        # también cerradas) y las usadas en el periodo (F-025, R17).
        stmt = (
            select(ObraORM)
            .where(
                ObraORM.activa.is_(True)
                | ObraORM.admite_postventa.is_(True)
                | ObraORM.ide.in_(usadas)
            )
            .order_by(ObraORM.cod)
        )
        return [_a_obra(o) for o in self._s.scalars(stmt).all()]

    def existen(self, ides: set[int]) -> set[int]:
        if not ides:
            return set()
        stmt = select(ObraORM.ide).where(ObraORM.ide.in_(ides))
        return set(self._s.scalars(stmt).all())

    def codigos(self, ides: set[int]) -> dict[int, str]:
        """`{ide: cod}` de las de `ides` que existen (F-054 T25, R46)."""
        if not ides:
            return {}
        stmt = select(ObraORM.ide, ObraORM.cod).where(ObraORM.ide.in_(ides))
        return {int(ide): cod for ide, cod in self._s.execute(stmt).all()}

    def modos_ofrecibles(self, ides: set[int]) -> dict[int, tuple[bool, bool]]:
        """(activa, admite_postventa) de cada obra de `ides` (F-025, R20)."""
        if not ides:
            return {}
        stmt = select(
            ObraORM.ide, ObraORM.activa, ObraORM.admite_postventa
        ).where(ObraORM.ide.in_(ides))
        return {ide: (activa, admite)
                for ide, activa, admite in self._s.execute(stmt).all()}

    def entradas_var(self, ides: set[int]) -> set[int]:
        """Las de `ides` que son entradas VAR (`registro_obra_ide` no nulo,
        F-039): no admiten incidencias (F-030, D7)."""
        if not ides:
            return set()
        stmt = select(ObraORM.ide).where(ObraORM.ide.in_(ides),
                                         ObraORM.registro_obra_ide.is_not(None))
        return set(self._s.scalars(stmt).all())


# ----------------------------------------------------------------------
# Empresas (catálogo `auxemp` de Sigrid, F-032)
# ----------------------------------------------------------------------
class PgEmpresaRepository:
    def __init__(self, session: Session) -> None:
        self._s = session

    def sincronizar(self, filas: list[dict[str, Any]]) -> ResultadoSyncMaestro:
        """Upsert por `numemp`. Idempotente: las mismas filas dos veces no
        cambian nada. Una empresa que deja de llegar NO se borra: su nombre
        sigue sirviendo para las fichas que la referencian."""
        actuales = {e.numemp: e for e in self._s.scalars(select(EmpresaORM)).all()}
        recibidos: set[int] = set()
        altas = actualizados = 0
        for fila in filas:
            numemp = _entero(fila.get("numemp"))
            if numemp is None:
                logger.warning("Empresa sin numemp en auxemp; omitida: %s", fila)
                continue
            recibidos.add(numemp)
            valores = {
                "cod": _texto(fila.get("cod")),
                "nombre": _texto(fila.get("nombre")),
                "fecbaj": _entero(fila.get("fecbaj")),
                "desact": _entero(fila.get("desact")),
            }
            existente = actuales.get(numemp)
            if existente is None:
                nueva = EmpresaORM(numemp=numemp, **valores)
                self._s.add(nueva)
                # Si `numemp` llegara repetido, la segunda fila actualiza la
                # misma alta en vez de crear otra con la misma clave.
                actuales[numemp] = nueva
                altas += 1
                continue
            cambio = any(getattr(existente, k) != v for k, v in valores.items())
            for campo, valor in valores.items():
                setattr(existente, campo, valor)
            if cambio:
                actualizados += 1
        return ResultadoSyncMaestro(
            recibidos=len(recibidos),
            altas=altas,
            actualizados=actualizados,
            desactivados=0,
        )

    def listar(self) -> list[Empresa]:
        stmt = select(EmpresaORM).order_by(EmpresaORM.numemp)
        return [_a_empresa(e) for e in self._s.scalars(stmt).all()]


# ----------------------------------------------------------------------
# Tipos de incidencia (catálogo `auxhor` de Sigrid, F-030)
# ----------------------------------------------------------------------
class PgTipoIncidenciaRepository:
    def __init__(self, session: Session) -> None:
        self._s = session

    def sincronizar(self, filas: list[dict[str, Any]]) -> ResultadoSyncMaestro:
        """Upsert por `ide` de `auxhor` (R3). Letra y nombre, de
        `letra_y_nombre` (R4); `activa` = sin fecha de baja (R5). El que deja
        de llegar queda `activa = false`: no se borra, sus incidencias ya
        guardadas lo siguen nombrando."""
        actuales = {t.ide: t for t in self._s.scalars(select(TipoIncidenciaORM)).all()}
        recibidos: set[int] = set()
        nuevas: set[int] = set()
        altas = actualizados = 0
        for fila in filas:
            ide = _entero(fila.get("ide"))
            codigo = _texto(fila.get("cod"))
            if ide is None or codigo is None:
                logger.warning("Incidencia de auxhor sin ide o código; omitida: %s",
                               fila)
                continue
            recibidos.add(ide)
            letra, nombre = letra_y_nombre(fila.get("res"), codigo)
            valores = {"codigo": codigo, "letra": letra, "nombre": nombre,
                       "activa": _fecha(fila.get("fecbaj")) is None}
            existente = actuales.get(ide)
            if existente is None:
                nueva = TipoIncidenciaORM(ide=ide, **valores)
                self._s.add(nueva)
                # Un `ide` repetido actualiza la misma alta (la última manda).
                actuales[ide] = nueva
                nuevas.add(ide)
                altas += 1
                continue
            cambio = any(getattr(existente, k) != v for k, v in valores.items())
            for campo, valor in valores.items():
                setattr(existente, campo, valor)
            if cambio and ide not in nuevas:
                actualizados += 1
        desactivados = 0
        for ide, orm in actuales.items():
            if ide not in recibidos and orm.activa:
                orm.activa = False
                desactivados += 1
        return ResultadoSyncMaestro(
            recibidos=len(recibidos),
            altas=altas,
            actualizados=actualizados,
            desactivados=desactivados,
        )

    def activos(self) -> list[TipoIncidencia]:
        """Los activos, por letra y código (R6)."""
        stmt = (
            select(TipoIncidenciaORM)
            .where(TipoIncidenciaORM.activa.is_(True))
            .order_by(TipoIncidenciaORM.letra, TipoIncidenciaORM.codigo)
        )
        return [_a_tipo_incidencia(t) for t in self._s.scalars(stmt).all()]


# ----------------------------------------------------------------------
# Periodos
# ----------------------------------------------------------------------
class PgPeriodoRepository:
    def __init__(self, session: Session) -> None:
        self._s = session

    def listar(self) -> list[Periodo]:
        stmt = select(PeriodoORM).order_by(
            PeriodoORM.anio.desc(), PeriodoORM.mes.desc()
        )
        return [_a_periodo(p) for p in self._s.scalars(stmt).all()]

    def obtener(self, anio: int, mes: int) -> tuple[int, Periodo] | None:
        # F-054 (R22): siempre de la base, no del mapa de identidad de la
        # sesión, para que releerlo vea el cierre hecho entre medias.
        stmt = select(PeriodoORM).where(
            PeriodoORM.anio == anio, PeriodoORM.mes == mes
        ).execution_options(populate_existing=True)
        orm = self._s.scalars(stmt).first()
        return (orm.id, _a_periodo(orm)) if orm else None

    def crear(self, anio: int, mes: int) -> tuple[int, Periodo]:
        orm = PeriodoORM(anio=anio, mes=mes, estado=EstadoPeriodo.ABIERTO.value)
        self._s.add(orm)
        self._s.flush()
        return orm.id, _a_periodo(orm)

    def cambiar_estado(self, anio: int, mes: int, estado: str,
                       usuario: str) -> Periodo:
        """F-046 (R11, R12): al cerrar, `cerrado_en` y `cerrado_por`; al
        reabrir, `reabierto_en` y `reabierto_por`, y el cierre a nulo. Un
        cierre posterior no borra `reabierto_*`. El usuario, tal cual."""
        stmt = select(PeriodoORM).where(
            PeriodoORM.anio == anio, PeriodoORM.mes == mes
        )
        orm = self._s.scalars(stmt).one()
        orm.estado = estado
        from datetime import datetime, timezone

        ahora = datetime.now(timezone.utc)
        if estado == EstadoPeriodo.CERRADO.value:
            orm.cerrado_en, orm.cerrado_por = ahora, usuario
        else:
            orm.cerrado_en, orm.cerrado_por = None, None
            orm.reabierto_en, orm.reabierto_por = ahora, usuario
        return _a_periodo(orm)

    def anterior_con_datos(self, anio: int, mes: int) -> tuple[int, Periodo] | None:
        clave = anio * 100 + mes
        stmt = (
            select(PeriodoORM)
            .join(AsignacionORM, AsignacionORM.periodo_id == PeriodoORM.id)
            .where((PeriodoORM.anio * 100 + PeriodoORM.mes) < clave)
            .order_by(PeriodoORM.anio.desc(), PeriodoORM.mes.desc())
            .limit(1)
        )
        orm = self._s.scalars(stmt).first()
        return (orm.id, _a_periodo(orm)) if orm else None


# ----------------------------------------------------------------------
# Asignaciones
# ----------------------------------------------------------------------
class PgAsignacionRepository:
    def __init__(self, session: Session) -> None:
        self._s = session

    def lineas_de_trabajador(
        self, periodo_id: int, trabajador_ide: int
    ) -> list[Linea]:
        stmt = (
            select(AsignacionORM, ObraORM)
            .join(ObraORM, ObraORM.ide == AsignacionORM.obra_ide)
            .where(
                AsignacionORM.periodo_id == periodo_id,
                AsignacionORM.trabajador_ide == trabajador_ide,
            )
            .order_by(ObraORM.cod, AsignacionORM.es_postventa)
        )
        filas = self._s.execute(stmt).all()
        subfilas = self._subfilas(periodo_id, [a for a, _ in filas])
        return [_a_linea_con_partida(a, o, subfilas(a)) for a, o in filas]

    def lineas_del_periodo(self, periodo_id: int) -> dict[int, list[Linea]]:
        stmt = (
            select(AsignacionORM, ObraORM)
            .join(ObraORM, ObraORM.ide == AsignacionORM.obra_ide)
            .where(AsignacionORM.periodo_id == periodo_id)
            .order_by(
                AsignacionORM.trabajador_ide, ObraORM.cod, AsignacionORM.es_postventa
            )
        )
        resultado: dict[int, list[Linea]] = {}
        filas = self._s.execute(stmt).all()
        subfilas = self._subfilas(periodo_id, [a for a, _ in filas])
        for asignacion, obra in filas:
            resultado.setdefault(asignacion.trabajador_ide, []).append(
                _a_linea_con_partida(asignacion, obra, subfilas(asignacion))
            )
        return resultado

    def _subfilas(self, periodo_id: int, asignaciones: list[AsignacionORM]):
        """F-044 (R6): `subfilas_de` con el mes del periodo."""
        if not any(getattr(a, "id", None) is not None for a in asignaciones):
            return lambda a: ()
        periodo = self._s.get(PeriodoORM, periodo_id)
        return subfilas_de(self._s, asignaciones,
                           (periodo.anio, periodo.mes) if periodo else None)

    def reemplazar(
        self,
        periodo_id: int,
        trabajador_ide: int,
        lineas: list[Linea],
        usuario: str,
    ) -> None:
        self._s.execute(
            delete(AsignacionORM).where(
                AsignacionORM.periodo_id == periodo_id,
                AsignacionORM.trabajador_ide == trabajador_ide,
            )
        )
        creadas: list[AsignacionORM] = []
        for linea in lineas:
            creadas.append(
                AsignacionORM(
                    periodo_id=periodo_id,
                    trabajador_ide=trabajador_ide,
                    obra_ide=linea.obra_ide,
                    es_postventa=linea.es_postventa,
                    porcentaje=linea.porcentaje,
                    actualizado_por=usuario,
                    partida_ide=linea.partida_ide,
                    partida_cod=linea.partida_cod,
                    partida_res=linea.partida_res,
                    propuesta_ide=linea.propuesta_ide,
                    propuesta_cod=linea.propuesta_cod,
                    propuesta_res=linea.propuesta_res,
                    propuesta_metodo=linea.propuesta_metodo,
                    propuesta_origen=linea.propuesta_origen,
                    comentario=linea.comentario,   # F-069 (R9)
                )
            )
            self._s.add(creadas[-1])
        self._s.flush()
        # F-044 (R8, R9): las subfilas con elegida o propuesta, tras el
        # flush (ya hay `id`); el borrado de arriba se llevó las de antes
        # (`ON DELETE CASCADE`). Sin nada que guardar, ni una sentencia más.
        subfilas = [
            AsignacionVinculadoORM(asignacion_id=orm.id,
                                   vinculado_ide=v.vinculado_ide, **valores)
            for linea, orm in zip(lineas, creadas, strict=True)
            for v in linea.vinculados
            if (valores := _valores_subfila(v))]
        if subfilas:
            for o in subfilas:
                self._s.add(o)
            self._s.flush()

    def guardar_subfila_importe(self, periodo_id: int, trabajador_ide: int,
                                clave: tuple[int, bool], vinculado_ide: int,
                                valores: dict[str, Any]) -> None:
        """F-069 (R4, R7, R32): `upsert_asignacion_vinculado` de la subfila
        bajo la línea `clave`, en UNA sentencia (sin línea, nada)."""
        self._s.execute(upsert_asignacion_vinculado(
            id_de_asignacion(periodo_id, trabajador_ide, clave),
            vinculado_ide, valores))

    def poner_comentario(self, periodo_id: int, trabajador_ide: int,
                         clave: tuple[int, bool], comentario: str | None
                         ) -> None:
        """F-069 (R32): `UPDATE asignacion SET comentario` de esa línea."""
        obra_ide, es_postventa = clave
        self._s.execute(update(AsignacionORM).where(
            AsignacionORM.periodo_id == periodo_id,
            AsignacionORM.trabajador_ide == trabajador_ide,
            AsignacionORM.obra_ide == obra_ide,
            AsignacionORM.es_postventa == bool(es_postventa),
        ).values(comentario=comentario))

    def registradas(self, periodo_id: int
                    ) -> list[tuple[int, tuple[int, bool], int, int | None]]:
        """F-069 (R32): de cada línea del periodo, su trabajador, clave,
        `id` (el `registro_id` de su `synckey`) y `sigrid_hmores_ide`."""
        filas = self._s.execute(select(
            AsignacionORM.trabajador_ide, AsignacionORM.obra_ide,
            AsignacionORM.es_postventa, AsignacionORM.id,
            AsignacionORM.sigrid_hmores_ide,
        ).where(AsignacionORM.periodo_id == periodo_id)).all()
        return [(t, (o, bool(pv)), i, h) for t, o, pv, i, h in filas]

    def aceptar_entrada(
        self,
        periodo_id: int,
        trabajador_ide: int,
        linea: Linea,
        *,
        hmores_ide: int,
        parte_cod: str | None,
        usuario: str,
    ) -> None:
        """F-054 (R19, R23; design §5.3): la entrada aceptada de Sigrid en
        la línea de su clave (obra, postventa), en UNA sentencia `INSERT …
        ON CONFLICT (uq_asignacion_linea) DO UPDATE`: si la línea existe se
        actualiza en su sitio (mismo `id`; sus filas de
        `asignacion_vinculado` no se tocan) y, si no, se crea (sus subfilas,
        automáticas). Porcentaje y partida elegida de `linea`, propuesta a
        nulo y la traza de «ya registrada» (`#regla-cero`): su
        `hmores.ide`, su parte, `registrado` y el motivo, sin fecha ni autor
        de registro. Las demás líneas del trabajador no se tocan
        (`reemplazar` las borraría y recrearía sin traza)."""
        valores = {
            "porcentaje": linea.porcentaje,
            "partida_ide": linea.partida_ide,
            "partida_cod": linea.partida_cod,
            "partida_res": linea.partida_res,
            "propuesta_ide": None, "propuesta_cod": None,
            "propuesta_res": None, "propuesta_metodo": None,
            "propuesta_origen": None,
            "actualizado_por": usuario,
            "sigrid_estado": "registrado",
            "sigrid_parte_cod": (parte_cod or None) and parte_cod[
                :_PARTE_COD_MAX],
            "sigrid_hmores_ide": int(hmores_ide),
            "sigrid_motivo": MOTIVO_TRAIDA_DE_SIGRID,
            "sigrid_registrado_at_utc": None,
            "sigrid_registrado_by": None,
        }
        stmt = pg_insert(AsignacionORM).values(
            periodo_id=periodo_id, trabajador_ide=trabajador_ide,
            obra_ide=linea.obra_ide, es_postventa=bool(linea.es_postventa),
            **valores)
        self._s.execute(stmt.on_conflict_do_update(
            constraint="uq_asignacion_linea",
            set_={**{k: stmt.excluded[k] for k in valores},
                  "actualizado_en": func.now()}))

    def guardar_propuesta_vinculado(
        self,
        periodo_id: int,
        trabajador_ide: int,
        clave: tuple[int, bool],
        vinculado_ide: int,
        propuesta: dict[str, Any],
        *,
        solo_si_vacia: bool = False,
    ) -> bool:
        """F-044 (R9): `guardar_propuesta` para la subfila de
        `vinculado_ide` bajo la línea `clave`: SOLO si sigue sin elegida y,
        con `solo_si_vacia`, sin propuesta. Una sentencia (`INSERT … SELECT`
        de la línea `ON CONFLICT … DO UPDATE … WHERE`): sin línea, nada."""
        donde = AsignacionVinculadoORM.partida_ide.is_(None)
        if solo_si_vacia:
            donde = donde & AsignacionVinculadoORM.propuesta_ide.is_(None)
        r = self._s.execute(upsert_asignacion_vinculado(
            id_de_asignacion(periodo_id, trabajador_ide, clave), vinculado_ide,
            {"propuesta_ide": propuesta["paride"],
             "propuesta_cod": propuesta.get("cod"),
             "propuesta_res": propuesta.get("res"),
             "propuesta_metodo": propuesta.get("metodo"),
             "propuesta_origen": propuesta.get("origen")}, donde=donde))
        return bool(r.rowcount)

    def guardar_propuesta(
        self,
        periodo_id: int,
        trabajador_ide: int,
        clave: tuple[int, bool],
        propuesta: dict[str, Any],
        *,
        solo_si_vacia: bool = False,
    ) -> bool:
        """F-055 (R14, R15, R31): guarda la propuesta del transfer
        (`{paride, cod, res, metodo, origen}`) en la línea `clave` (obra,
        postventa) SOLO si sigue sin elegida y, con `solo_si_vacia`, sin
        propuesta. Un `UPDATE` condicional del ORM: no pisa lo que otro haya
        puesto entre medias. Devuelve si la guardó. Sin evento."""
        obra_ide, es_postventa = clave
        condiciones = [
            AsignacionORM.periodo_id == periodo_id,
            AsignacionORM.trabajador_ide == trabajador_ide,
            AsignacionORM.obra_ide == obra_ide,
            AsignacionORM.es_postventa == bool(es_postventa),
            AsignacionORM.partida_ide.is_(None),
        ]
        if solo_si_vacia:
            condiciones.append(AsignacionORM.propuesta_ide.is_(None))
        r = self._s.execute(
            update(AsignacionORM).where(*condiciones).values(
                propuesta_ide=propuesta["paride"],
                propuesta_cod=propuesta["cod"],
                propuesta_res=propuesta["res"],
                propuesta_metodo=propuesta["metodo"],
                propuesta_origen=propuesta["origen"],
            )
        )
        return bool(r.rowcount)


# ----------------------------------------------------------------------
# Recursos vinculados (F-044)
# ----------------------------------------------------------------------
#: Columnas de `asignacion_vinculado` que escribe `upsert_asignacion_vinculado`
#: (las de datos: la pareja la pone la propia función).
_COLUMNAS_SUBFILA = tuple(
    c.name for c in AsignacionVinculadoORM.__table__.columns
    if c.name not in ("id", "asignacion_id", "vinculado_ide"))
#: Longitud del motivo de la traza (`String(300)`, como en `asignacion`).
_MOTIVO_MAX = 300


def id_de_asignacion(periodo_id: int, trabajador_ide: int,
                     clave: tuple[int, bool]) -> Select[Any]:
    """`SELECT asignacion.id` de la línea `clave` (obra, postventa) del
    trabajador en el periodo: para guardar una subfila sin conocer el `id`
    (selector y cola de propuestas), en la misma sentencia."""
    obra_ide, es_postventa = clave
    return select(AsignacionORM.id).where(
        AsignacionORM.periodo_id == periodo_id,
        AsignacionORM.trabajador_ide == trabajador_ide,
        AsignacionORM.obra_ide == obra_ide,
        AsignacionORM.es_postventa == bool(es_postventa),
    )


def upsert_asignacion_vinculado(asignacion: int | Select[Any],
                                vinculado_ide: int,
                                valores: dict[str, Any],
                                *, donde: Any = None) -> Any:
    """`INSERT … ON CONFLICT (asignacion_id, vinculado_ide) DO UPDATE` de la
    fila de una subfila (F-044, R8, R9, R30): solo actualiza las columnas de
    `valores` y, con `donde`, solo si la fila existente lo cumple (la
    propuesta no pisa una elegida). `asignacion` es el `id` o la subconsulta
    de `id_de_asignacion` (sin línea, no inserta nada). El motivo se corta a
    300. Columnas ajenas a la subfila o ninguna ⇒ `ValueError`."""
    if not valores or set(valores) - set(_COLUMNAS_SUBFILA):
        raise ValueError(f"columnas no válidas para la subfila: {sorted(valores)}")
    datos = dict(valores)
    if datos.get("sigrid_motivo") is not None:
        datos["sigrid_motivo"] = str(datos["sigrid_motivo"])[:_MOTIVO_MAX]
    tabla = AsignacionVinculadoORM.__table__
    if isinstance(asignacion, Select):
        columnas = ["asignacion_id", "vinculado_ide", *datos]
        origen = asignacion.add_columns(
            literal(vinculado_ide), *(literal(v, tabla.c[k].type)
                                      for k, v in datos.items()))
        stmt = pg_insert(tabla).from_select(columnas, origen)
    else:
        stmt = pg_insert(tabla).values(asignacion_id=asignacion,
                                       vinculado_ide=vinculado_ide, **datos)
    return stmt.on_conflict_do_update(
        index_elements=["asignacion_id", "vinculado_ide"],
        set_={k: stmt.excluded[k] for k in datos},
        where=donde,
    )


class PgVinculadoRepository:
    def __init__(self, session: Session) -> None:
        self._s = session

    def ides(self) -> set[int]:
        """Los `ide` de todo `recurso_vinculado`, activo o no (F-054, R14)."""
        return set(self._s.scalars(select(RecursoVinculadoORM.ide)).all())

    def sincronizar(self, resultado: ResultadoVinculos) -> ResultadoSyncMaestro:
        """Upsert por `res.ide` de lo que decide `vincular` (R3, R5). Los de
        tipo excluido no se guardan; sin campo o hacia un no trabajador se
        guardan sin trabajador e inactivos. El que deja de llegar queda
        inactivo y conserva lo demás: nunca se borra (sus subfilas lo
        nombran). `desactivados` cuenta los activos que dejan de serlo."""
        actuales = {v.ide: v for v in
                    self._s.scalars(select(RecursoVinculadoORM)).all()}
        recibidos: list[tuple[RecursoVinculado, int | None, str]] = [
            (v, t, ESTADO_VINCULADO) for v, t in resultado.vinculos]
        for v in (*resultado.sin_campo, *resultado.hacia_no_trabajador):
            recibidos.append((v, None, resultado.estado(v.ide) or ""))
        altas = actualizados = desactivados = 0
        for v, trabajador, estado in recibidos:
            valores = {
                "trabajador_ide": trabajador, "tipo": v.tipo,
                "tipo_res": v.tipo_res, "cod": v.cod,
                "descripcion": v.descripcion, "empresa": v.empresa,
                "fecha_baja": v.fecha_baja or None, "horide": v.horide,
                "activo": trabajador is not None, "estado_vinculo": estado,
            }
            existente = actuales.get(v.ide)
            if existente is None:
                self._s.add(RecursoVinculadoORM(ide=v.ide, **valores))
                altas += 1
                continue
            if existente.activo and not valores["activo"]:
                desactivados += 1
            if any(getattr(existente, k) != x for k, x in valores.items()):
                actualizados += 1
            for campo, valor in valores.items():
                setattr(existente, campo, valor)
        llegados = {v.ide for v, _, _ in recibidos}
        for ide, orm in actuales.items():
            if ide not in llegados and orm.activo:
                orm.activo = False
                desactivados += 1
        return ResultadoSyncMaestro(recibidos=len(recibidos), altas=altas,
                                    actualizados=actualizados,
                                    desactivados=desactivados)

    def guardar_subfila(self, asignacion: int | Select[Any], vinculado_ide: int,
                        valores: dict[str, Any], *, donde: Any = None) -> bool:
        """Ejecuta `upsert_asignacion_vinculado`; devuelve si tocó una fila."""
        r = self._s.execute(upsert_asignacion_vinculado(
            asignacion, vinculado_ide, valores, donde=donde))
        return bool(r.rowcount)


# ----------------------------------------------------------------------
# Cantidades del mes de los vinculados por % (F-069)
# ----------------------------------------------------------------------
def _a_importe(f: ImporteVinculadoORM, tipo: str | None = None,
               tipo_res: str | None = None,
               cod: str | None = None) -> ImporteMes:
    # D19: una fila puede no tener cantidad (solo el comentario). F-087: con
    # el tipo y el código de su recurso, si la consulta los trae.
    return ImporteMes(vinculado_ide=f.vinculado_ide, tipo=tipo,
                      tipo_res=tipo_res, cod=cod,
                      cantidad=None if f.cantidad is None
                      else Decimal(f.cantidad),
                      copiado=bool(f.copiado), comentario=f.comentario)


def importes_del_mes_de(s: Session, anio: int, mes: int,
                        vinculados: list[int]) -> dict[int, ImporteMes]:
    """F-069 (R16): las cantidades del mes (`importe_vinculado`) de esos
    vinculados en el periodo (anio, mes), en UNA lectura. Sin vinculados,
    ninguna."""
    if not vinculados:
        return {}
    filas = s.scalars(
        select(ImporteVinculadoORM)
        .join(PeriodoORM, PeriodoORM.id == ImporteVinculadoORM.periodo_id)
        .where(PeriodoORM.anio == anio, PeriodoORM.mes == mes,
               ImporteVinculadoORM.vinculado_ide.in_(sorted(set(vinculados))))
    ).all()
    return {f.vinculado_ide: _a_importe(f) for f in filas}


class PgImporteRepository:
    """`importe_vinculado` (F-069, R3, D7): la cantidad del mes de cada
    vinculado por %, con si es copiada y su comentario."""

    def __init__(self, session: Session) -> None:
        self._s = session

    def _consulta(self, periodo_id: int) -> Any:
        # F-087: con tipo, tipo_res y cod del recurso (etiqueta del Excel).
        return (select(ImporteVinculadoORM, RecursoVinculadoORM.trabajador_ide,
                       RecursoVinculadoORM.tipo, RecursoVinculadoORM.tipo_res,
                       RecursoVinculadoORM.cod)
                .join(RecursoVinculadoORM, RecursoVinculadoORM.ide
                      == ImporteVinculadoORM.vinculado_ide)
                .where(ImporteVinculadoORM.periodo_id == periodo_id)
                .order_by(ImporteVinculadoORM.vinculado_ide))

    def de_trabajador(self, periodo_id: int, trabajador_ide: int
                      ) -> dict[int, ImporteMes]:
        filas = self._s.execute(self._consulta(periodo_id).where(
            RecursoVinculadoORM.trabajador_ide == trabajador_ide)).all()
        return {f.vinculado_ide: _a_importe(f, *rv) for f, _, *rv in filas}

    def del_periodo(self, periodo_id: int) -> dict[int, dict[int, ImporteMes]]:
        out: dict[int, dict[int, ImporteMes]] = {}
        for f, trabajador, *rv in self._s.execute(
                self._consulta(periodo_id)).all():
            out.setdefault(trabajador, {})[f.vinculado_ide] = _a_importe(
                f, *rv)
        return out

    def guardar(self, periodo_id: int, importe: ImporteMes,
                usuario: str) -> None:
        """`INSERT … ON CONFLICT (periodo_id, vinculado_ide) DO UPDATE`."""
        valores = {"cantidad": importe.cantidad,
                   "copiado": bool(importe.copiado),
                   "comentario": importe.comentario,
                   "actualizado_por": usuario}
        stmt = pg_insert(ImporteVinculadoORM).values(
            periodo_id=periodo_id, vinculado_ide=importe.vinculado_ide,
            **valores)
        self._s.execute(stmt.on_conflict_do_update(
            constraint="uq_importe_vinculado",
            set_={**{k: stmt.excluded[k] for k in valores},
                  "actualizado_en": func.now()}))

    def borrar(self, periodo_id: int, vinculado_ide: int) -> None:
        self._s.execute(delete(ImporteVinculadoORM).where(
            ImporteVinculadoORM.periodo_id == periodo_id,
            ImporteVinculadoORM.vinculado_ide == vinculado_ide))


# ----------------------------------------------------------------------
# Incidencias (F-030)
# ----------------------------------------------------------------------
def _consulta_incidencias(periodo_id: int) -> Any:
    """Las incidencias del periodo con su obra y, si el código sigue en el
    catálogo, su letra y nombre (`LEFT JOIN`: una incidencia guardada no
    desaparece porque su código deje de leerse)."""
    return (
        select(IncidenciaORM, ObraORM.cod, ObraORM.descripcion,
               TipoIncidenciaORM.letra, TipoIncidenciaORM.nombre)
        .join(ObraORM, ObraORM.ide == IncidenciaORM.obra_ide)
        .outerjoin(TipoIncidenciaORM,
                   TipoIncidenciaORM.codigo == IncidenciaORM.codigo)
        .where(IncidenciaORM.periodo_id == periodo_id)
    )


_ORDEN_INCIDENCIAS = (IncidenciaORM.trabajador_ide, IncidenciaORM.dia_desde,
                      IncidenciaORM.id)


class PgIncidenciaRepository:
    def __init__(self, session: Session) -> None:
        self._s = session

    def de_periodo(self, periodo_id: int) -> dict[int, list[Incidencia]]:
        stmt = _consulta_incidencias(periodo_id).order_by(*_ORDEN_INCIDENCIAS)
        resultado: dict[int, list[Incidencia]] = {}
        for fila in self._s.execute(stmt).all():
            resultado.setdefault(fila[0].trabajador_ide, []).append(
                _a_incidencia(*fila))
        return resultado

    def de_trabajador(self, periodo_id: int,
                      trabajador_ide: int) -> list[Incidencia]:
        stmt = (_consulta_incidencias(periodo_id)
                .where(IncidenciaORM.trabajador_ide == trabajador_ide)
                .order_by(*_ORDEN_INCIDENCIAS))
        return [_a_incidencia(*fila) for fila in self._s.execute(stmt).all()]

    def reemplazar(self, periodo_id: int, trabajador_ide: int,
                   incidencias: list[Incidencia], usuario: str) -> None:
        """Sustituye las del trabajador por su `id` (anexo R30, R36, R38).

        Con `id` de una previa, la CONSERVA con su `id` y su traza (su
        `synckey` en Sigrid es `porcentajes:inc:{id}`, R24) y le pone obra,
        código y días y `quitada = false`. Sin `id`, o con uno repetido o
        que ya no está, la añade. Una previa que no viene queda `quitada` si
        está registrada (algún `hmores.ide` en su traza) y se borra si no."""
        previas = self._s.scalars(
            select(IncidenciaORM)
            .where(IncidenciaORM.periodo_id == periodo_id,
                   IncidenciaORM.trabajador_ide == trabajador_ide)
            .order_by(IncidenciaORM.id)
        ).all()
        por_id = {orm.id: orm for orm in previas}
        usadas: set[int] = set()
        for inc in incidencias:
            orm = por_id.get(inc.id) if inc.id not in usadas else None
            if orm is None:
                self._s.add(IncidenciaORM(
                    periodo_id=periodo_id, trabajador_ide=trabajador_ide,
                    obra_ide=inc.obra_ide, codigo=inc.codigo,
                    dia_desde=inc.dia_desde, dia_hasta=inc.dia_hasta,
                    quitada=False, actualizado_por=usuario))
                continue
            usadas.add(orm.id)
            nuevo = (*_clave_incidencia(inc), False)
            if (orm.obra_ide, orm.codigo, orm.dia_desde, orm.dia_hasta,
                    bool(orm.quitada)) != nuevo:
                (orm.obra_ide, orm.codigo, orm.dia_desde, orm.dia_hasta,
                 orm.quitada) = nuevo
                orm.actualizado_por = usuario
        for orm in previas:
            if orm.id in usadas:
                continue
            if orm.sigrid_ide_ini is None and orm.sigrid_ide_fin is None:
                self._s.delete(orm)
            elif not orm.quitada:
                orm.quitada, orm.actualizado_por = True, usuario
        self._s.flush()


# ----------------------------------------------------------------------
# Eventos (histórico / deshacer)
# ----------------------------------------------------------------------
class PgEventoRepository:
    def __init__(self, session: Session) -> None:
        self._s = session

    def registrar(
        self,
        periodo_id: int,
        trabajador_ide: int,
        tipo: TipoEvento,
        usuario: str,
        antes: list[dict[str, Any]],
        despues: list[dict[str, Any]],
    ) -> None:
        self._s.add(
            EventoORM(
                periodo_id=periodo_id,
                trabajador_ide=trabajador_ide,
                tipo=tipo.value,
                usuario=usuario,
                snapshot_antes=antes,
                snapshot_despues=despues,
            )
        )

    def ultimo_pendiente(
        self, periodo_id: int, trabajador_ide: int
    ) -> EventoPendiente | None:
        stmt = (
            select(EventoORM)
            .where(
                EventoORM.periodo_id == periodo_id,
                EventoORM.trabajador_ide == trabajador_ide,
                EventoORM.deshecho.is_(False),
            )
            .order_by(EventoORM.id.desc())
            .limit(1)
        )
        orm = self._s.scalars(stmt).first()
        if orm is None:
            return None
        return EventoPendiente(id=orm.id, usuario=orm.usuario,
                               snapshot_antes=orm.snapshot_antes,
                               tipo=orm.tipo)

    def marcar_deshecho(self, evento_id: int) -> None:
        self._s.execute(
            update(EventoORM).where(EventoORM.id == evento_id).values(deshecho=True)
        )

    def autores_ultimo_pendiente(self, periodo_id: int) -> dict[int, str]:
        """Autor del ÚLTIMO evento no deshecho de cada trabajador del
        periodo, en una sola consulta (F-027): el último es el de mayor `id`
        (el mismo orden que `ultimo_pendiente`), no «alguno pendiente»."""
        ultimos = (
            select(func.max(EventoORM.id))
            .where(
                EventoORM.periodo_id == periodo_id, EventoORM.deshecho.is_(False)
            )
            .group_by(EventoORM.trabajador_ide)
        )
        stmt = select(EventoORM.trabajador_ide, EventoORM.usuario).where(
            EventoORM.id.in_(ultimos)
        )
        return {ide: usuario for ide, usuario in self._s.execute(stmt).all()}


# ----------------------------------------------------------------------
# Unit of Work
# ----------------------------------------------------------------------
class SqlAlchemyUnitOfWork:
    """Agrupa los repositorios sobre una única Session/transacción."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory
        self._session: Session | None = None

    def __enter__(self) -> "SqlAlchemyUnitOfWork":
        self._session = self._session_factory()
        s = self._session
        self.trabajadores = PgTrabajadorRepository(s)
        self.obras = PgObraRepository(s)
        self.empresas = PgEmpresaRepository(s)
        self.tipos_incidencia = PgTipoIncidenciaRepository(s)
        self.periodos = PgPeriodoRepository(s)
        self.asignaciones = PgAsignacionRepository(s)
        self.incidencias = PgIncidenciaRepository(s)
        self.eventos = PgEventoRepository(s)
        self.vinculados = PgVinculadoRepository(s)
        self.importes = PgImporteRepository(s)  # F-069
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        assert self._session is not None
        try:
            if exc_type is not None:
                self._session.rollback()
        finally:
            self._session.close()
            self._session = None

    def commit(self) -> None:
        assert self._session is not None
        self._session.commit()

    def rollback(self) -> None:
        assert self._session is not None
        self._session.rollback()


# ----------------------------------------------------------------------
# Mapeos ORM → dominio
# ----------------------------------------------------------------------
def _entero(valor: Any) -> int | None:
    """Entero de Sigrid (p. ej. `con.emp`) o None si viene NULL."""
    return None if valor is None else int(valor)


def _fecha(valor: Any) -> int | None:
    """Fecha entera de Sigrid (AAAAMMDD) con 0 como «sin fecha» (None)."""
    return _entero(valor) or None


def _a_empresa(orm: EmpresaORM) -> Empresa:
    return Empresa(
        numero=orm.numemp,
        nombre=orm.nombre,
        de_baja=empresa_de_baja(orm.fecbaj, orm.desact),
    )


def _a_tipo_incidencia(orm: TipoIncidenciaORM) -> TipoIncidencia:
    return TipoIncidencia(ide=orm.ide, codigo=orm.codigo, letra=orm.letra,
                          nombre=orm.nombre, activa=orm.activa)


def _clave_incidencia(inc: Incidencia) -> tuple[int, str, int, int]:
    return (inc.obra_ide, inc.codigo, inc.dia_desde, inc.dia_hasta)


def _a_incidencia(orm: IncidenciaORM, obra_cod: str, obra_descripcion: str,
                  letra: str | None, nombre: str | None) -> Incidencia:
    """Sin el código en el catálogo, la letra de `letra_y_nombre` (el código
    sin `CI`) y sin nombre."""
    if letra is None:
        letra, nombre = letra_y_nombre(None, orm.codigo)
    return Incidencia(
        obra_ide=orm.obra_ide, codigo=orm.codigo, dia_desde=orm.dia_desde,
        dia_hasta=orm.dia_hasta, id=orm.id, obra_cod=obra_cod,
        obra_descripcion=obra_descripcion, letra=letra, nombre=nombre or "",
        sigrid_estado=orm.sigrid_estado, sigrid_parte_cod=orm.sigrid_parte_cod,
        sigrid_motivo=orm.sigrid_motivo, quitada=bool(orm.quitada),
        sigrid_ide_ini=orm.sigrid_ide_ini, sigrid_ide_fin=orm.sigrid_ide_fin,
        sigrid_dia_ini=orm.sigrid_dia_ini, sigrid_dia_fin=orm.sigrid_dia_fin,
        sigrid_dia_fin_antes=orm.sigrid_dia_fin_antes)


def _a_trabajador(orm: TrabajadorORM) -> Trabajador:
    return Trabajador(
        ide=orm.ide,
        cod=orm.cod,
        nombre=orm.nombre,
        dni=orm.dni,
        categoria=orm.categoria,
        activo=orm.activo,
        empresa=orm.empresa,
        fecha_baja=orm.fecha_baja,
    )


def _a_obra(orm: ObraORM) -> Obra:
    return Obra(
        ide=orm.ide,
        cod=orm.cod,
        descripcion=orm.descripcion,
        estado_sigrid=orm.estado_sigrid,
        activa=orm.activa,
        empresa=orm.empresa,
        admite_postventa=orm.admite_postventa,
        # F-074 (R11): con `getattr`, como los dobles de fila de antes.
        postventa_partida_ide=getattr(orm, "postventa_partida_ide", None),
        postventa_partida_cod=getattr(orm, "postventa_partida_cod", None),
        postventa_partida_res=getattr(orm, "postventa_partida_res", None),
        postventa_motivo=getattr(orm, "postventa_motivo", None),
    )


def _a_periodo(orm: PeriodoORM) -> Periodo:
    return Periodo(anio=orm.anio, mes=orm.mes, estado=EstadoPeriodo(orm.estado))


def _a_linea(a: AsignacionORM, o: ObraORM) -> Linea:
    return Linea(
        obra_ide=a.obra_ide,
        es_postventa=a.es_postventa,
        porcentaje=Decimal(a.porcentaje),
        cod=o.cod,
        descripcion=o.descripcion,
        obra_activa=o.activa,
        obra_empresa=o.empresa,
        obra_admite_postventa=o.admite_postventa,
        # F-074 (R12): la partida de postventa de su obra o su motivo (con
        # `getattr`: los dobles de fila anteriores a F-074 no la traen).
        obra_pv_ide=getattr(o, "postventa_partida_ide", None),
        obra_pv_cod=getattr(o, "postventa_partida_cod", None),
        obra_pv_res=getattr(o, "postventa_partida_res", None),
        obra_pv_motivo=getattr(o, "postventa_motivo", None),
    )


#: Lo que una subfila guarda en `asignacion_vinculado` al reemplazar las
#: líneas (R8, R9): la elegida y la propuesta y, desde F-069 (R3, R9), la
#: cantidad por obra, si es copiada y el comentario. La traza la escribe
#: solo `registro_sigrid` (R30) y, como la del titular, no sobrevive al
#: guardar.
_GUARDADO_SUBFILA = ("partida_ide", "partida_cod", "partida_res",
                     "propuesta_ide", "propuesta_cod", "propuesta_res",
                     "propuesta_metodo", "propuesta_origen",
                     "cantidad", "copiado", "comentario")


def _valores_subfila(v: SubfilaVinculado) -> dict[str, Any]:
    """Las columnas de la fila de `v`, o {} si no hay nada que guardar
    (sin elegida, propuesta, cantidad ni comentario): fila solo cuando hay
    algo (design §7.2)."""
    if (v.partida_ide is None and v.propuesta_ide is None
            and v.cantidad is None and v.comentario is None):
        return {}
    return {c: getattr(v, c) for c in _GUARDADO_SUBFILA}


def _a_subfila(v: RecursoVinculadoORM,
               f: AsignacionVinculadoORM | None) -> SubfilaVinculado:
    """La subfila del vinculado `v` con lo que guarda su fila `f` (si hay)."""
    base = SubfilaVinculado(vinculado_ide=v.ide, tipo=v.tipo,
                            tipo_res=v.tipo_res, cod=v.cod,
                            descripcion=v.descripcion)
    if f is None:
        return base
    return dataclasses.replace(
        base, **{c: getattr(f, c) for c in _GUARDADO_SUBFILA},
        sigrid_estado=f.sigrid_estado, sigrid_motivo=f.sigrid_motivo,
        sigrid_parte=f.sigrid_parte, sigrid_hmores_ide=f.sigrid_hmores_ide)


def subfilas_de(s: Session, asignaciones: list[AsignacionORM],
                anio_mes: tuple[int, int] | None):
    """F-044 (R6, R10): la función que da, para cada asignación, las
    subfilas de los vinculados ACTIVOS de su trabajador vigentes en el mes
    `anio_mes` (su `fecha_baja`, R4; sin mes, todos los activos), en el orden
    de `recurso_vinculado.ide`, con lo que su fila de `asignacion_vinculado`
    guarde. Dos lecturas más en total (vinculados y filas) y ninguna si no
    hay asignaciones con `id` o ningún trabajador tiene vinculados: sin
    ellos, la línea de hoy. La usan el cuadrante y el registro."""
    ids = [a.id for a in asignaciones if getattr(a, "id", None) is not None]
    if not ids:
        return lambda a: ()
    trabajadores = sorted({a.trabajador_ide for a in asignaciones})
    por_trabajador: dict[int, list[RecursoVinculadoORM]] = {}
    for v in s.scalars(
            select(RecursoVinculadoORM)
            .where(RecursoVinculadoORM.activo.is_(True),
                   RecursoVinculadoORM.trabajador_ide.in_(trabajadores))
            .order_by(RecursoVinculadoORM.ide)).all():
        if anio_mes is None or vigente_en(v.activo, v.fecha_baja, *anio_mes):
            por_trabajador.setdefault(v.trabajador_ide, []).append(v)
    if not por_trabajador:
        return lambda a: ()
    guardadas = {(f.asignacion_id, f.vinculado_ide): f for f in
                 s.scalars(select(AsignacionVinculadoORM).where(
                     AsignacionVinculadoORM.asignacion_id.in_(ids))).all()}

    def de(a: AsignacionORM) -> tuple[SubfilaVinculado, ...]:
        ide = getattr(a, "id", None)
        return tuple(_a_subfila(v, guardadas.get((ide, v.ide)))
                     for v in por_trabajador.get(a.trabajador_ide, []))
    return de


def _a_linea_con_partida(a: AsignacionORM, o: ObraORM,
                         vinculados: tuple[SubfilaVinculado, ...] = ()
                         ) -> Linea:
    """`_a_linea` más la partida elegida de la asignación y si es fija (la
    obra es una entrada VAR, `registro_paride` no nulo) (F-050, R12, R18) y
    las subfilas de sus vinculados (F-044, R6)."""
    return dataclasses.replace(
        _a_linea(a, o),
        partida_ide=a.partida_ide,
        partida_cod=a.partida_cod,
        partida_res=a.partida_res,
        partida_fija=o.registro_paride is not None,
        propuesta_ide=a.propuesta_ide,
        propuesta_cod=a.propuesta_cod,
        propuesta_res=a.propuesta_res,
        propuesta_metodo=a.propuesta_metodo,
        propuesta_origen=a.propuesta_origen,
        vinculados=vinculados,
        comentario=getattr(a, "comentario", None),   # F-069 (R9)
    )
