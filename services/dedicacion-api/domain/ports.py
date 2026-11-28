# domain/ports.py
"""Puertos de la arquitectura hexagonal.

Los casos de uso dependen de estos Protocols; las implementaciones viven
en infrastructure/ (PostgreSQL, sigrid-api, openpyxl).
"""
from __future__ import annotations

from typing import Any, Protocol

from domain.models import (
    CuadranteTrabajador,
    Empresa,
    EventoPendiente,
    ImporteMes,
    Incidencia,
    Linea,
    Obra,
    Periodo,
    ResultadoSyncMaestro,
    TipoIncidencia,
    ResultadoExistentes,
    ResultadoUniverso,
    ResultadoUniversoVar,
    TipoEvento,
    Trabajador,
)
from domain.vinculados import ResultadoVinculos


class SigridGateway(Protocol):
    """Acceso de solo lectura a Sigrid vía sigrid-api."""

    def leer(self, sql: str, parametros: list[Any] | None = None
             ) -> list[dict[str, Any]]:
        """Ejecuta la consulta y devuelve filas como dicts columna→valor.
        `parametros`, los valores de los `?` en orden (F-044)."""
        ...


class UniversoPostventaGateway(Protocol):
    """Universo de postventa, que calcula SOLO el transfer (F-025, D1)."""

    def universo_postventa(
        self, empresa: int, obras: list[dict[str, Any]]
    ) -> ResultadoUniverso:
        """Obras de `obras` (`ide`, `codigo`, `nombre`) que admiten postventa
        en `empresa`. Lanza `UniversoPostventaNoDisponible` si no lo hay."""
        ...


class UniversoVarGateway(Protocol):
    """Universo VAR, que calcula SOLO el transfer (F-039,
    docs/ARCHITECTURE.md#regla-var)."""

    def universo_var(self, empresa: int) -> ResultadoUniversoVar:
        """Obra VAR de `empresa` y sus partidas VAR. Lanza
        `UniversoVarNoDisponible` si el transfer no lo da."""
        ...


class UniversosGateway(UniversoPostventaGateway, UniversoVarGateway, Protocol):
    """Los dos universos que el sync pide al transfer (un solo cliente)."""


class PorcentajesSigridGateway(Protocol):
    """Las líneas mensuales del periodo en los partes de Sigrid, leídas y
    traducidas a entradas por el transfer (F-054, R4-R12,
    docs/ARCHITECTURE.md#regla-traer-sigrid). Solo lectura."""

    def porcentajes_existentes(
        self, empresa: int, anio: int, mes: int, obras: list[dict[str, Any]]
    ) -> ResultadoExistentes:
        """Las de `empresa` en el periodo; `obras` (`ide`, `codigo`,
        `nombre`), las que admiten postventa. Lanza
        `PorcentajesSigridNoDisponible` si el transfer no las da."""
        ...


class TrabajadorRepository(Protocol):
    def sincronizar(self, filas: list[dict[str, Any]]) -> ResultadoSyncMaestro: ...

    def listar_para_periodo(self, periodo_id: int) -> list[Trabajador]:
        """Activos + inactivos que tengan líneas en el periodo."""
        ...

    def obtener(self, ide: int) -> Trabajador | None: ...

    def empresas_activas(self) -> set[int]:
        """Empresas (`con.emp`) con al menos un trabajador activo, sin NULL."""
        ...


class ObraRepository(Protocol):
    def sincronizar(self, filas: list[dict[str, Any]]) -> ResultadoSyncMaestro: ...

    def listar_para_periodo(self, periodo_id: int) -> list[Obra]:
        """Activas + las que admiten postventa + las usadas en el periodo."""
        ...

    def existen(self, ides: set[int]) -> set[int]:
        """Subconjunto de `ides` que existen en el maestro."""
        ...

    def codigos(self, ides: set[int]) -> dict[int, str]:
        """`{ide: cod}` de las de `ides` que existen en el maestro (F-054
        T25, R46: los motivos de «Sincronizar Sigrid» nombran el código)."""
        ...

    def modos_ofrecibles(self, ides: set[int]) -> dict[int, tuple[bool, bool]]:
        """(activa, admite_postventa) de cada obra de `ides` (F-025, R20)."""
        ...

    def entradas_var(self, ides: set[int]) -> set[int]:
        """Las de `ides` que son entradas VAR (F-030, D7)."""
        ...


class EmpresaRepository(Protocol):
    """Catálogo de empresas copiado de Sigrid (`auxemp`, F-032)."""

    def sincronizar(self, filas: list[dict[str, Any]]) -> ResultadoSyncMaestro:
        """Upsert idempotente por `numemp`; no borra las que ya no llegan."""
        ...

    def listar(self) -> list[Empresa]:
        """Todas las empresas de la tabla, por número."""
        ...


class VinculadoRepository(Protocol):
    """Recursos vinculados y lo guardado de sus subfilas (F-044, R5)."""

    def sincronizar(self, resultado: ResultadoVinculos) -> ResultadoSyncMaestro:
        """Upsert por `res.ide` de lo que decide `vincular`; el que no llega
        o pierde su trabajador queda inactivo (nunca se borra)."""
        ...

    def ides(self) -> set[int]:
        """Los `ide` de todo `recurso_vinculado`, activo o no (F-054, R14:
        sus líneas de Sigrid solo cuentan en `de_vinculados`)."""
        ...


class ImporteRepository(Protocol):
    """Las cantidades DEL MES de los vinculados por % (F-069, R3, D7):
    `importe_vinculado`, una fila por periodo y vinculado."""

    def de_trabajador(self, periodo_id: int, trabajador_ide: int
                      ) -> dict[int, ImporteMes]:
        """Las del trabajador (por `recurso_vinculado.trabajador_ide`),
        por vinculado."""
        ...

    def del_periodo(self, periodo_id: int) -> dict[int, dict[int, ImporteMes]]:
        """Las del periodo, por trabajador y vinculado (una lectura)."""
        ...

    def guardar(self, periodo_id: int, importe: ImporteMes,
                usuario: str) -> None:
        """Upsert de la fila del vinculado (cantidad no nula)."""
        ...

    def borrar(self, periodo_id: int, vinculado_ide: int) -> None:
        """Borra la fila del vinculado, si la hay."""
        ...


class TipoIncidenciaRepository(Protocol):
    """Catálogo de incidencias copiado de `auxhor` (F-030, R3-R6)."""

    def sincronizar(self, filas: list[dict[str, Any]]) -> ResultadoSyncMaestro:
        """Upsert por `ide`; la que no llega o tiene baja, `activa = false`
        (nunca se borra)."""
        ...

    def activos(self) -> list[TipoIncidencia]:
        """Los activos, por orden de letra."""
        ...


class PeriodoRepository(Protocol):
    def listar(self) -> list[Periodo]: ...

    def obtener(self, anio: int, mes: int) -> tuple[int, Periodo] | None:
        """Devuelve (id interno, Periodo) o None."""
        ...

    def crear(self, anio: int, mes: int) -> tuple[int, Periodo]: ...

    def cambiar_estado(self, anio: int, mes: int, estado: str,
                       usuario: str) -> Periodo:
        """Pone el estado y guarda quién y cuándo (F-046, R11, R12)."""
        ...

    def anterior_con_datos(self, anio: int, mes: int) -> tuple[int, Periodo] | None:
        """Último periodo anterior a (anio, mes) con alguna asignación."""
        ...


class AsignacionRepository(Protocol):
    def lineas_de_trabajador(self, periodo_id: int, trabajador_ide: int) -> list[Linea]: ...

    def guardar_subfila_importe(self, periodo_id: int, trabajador_ide: int,
                                clave: tuple[int, bool], vinculado_ide: int,
                                valores: dict[str, Any]) -> None:
        """F-069 (R4, R32): cantidad, copiado y/o comentario de la subfila
        de `vinculado_ide` bajo la línea `clave`, sin tocar la línea."""
        ...

    def poner_comentario(self, periodo_id: int, trabajador_ide: int,
                         clave: tuple[int, bool], comentario: str | None
                         ) -> None:
        """F-069 (R32): el comentario de la línea `clave`, sin más."""
        ...

    def registradas(self, periodo_id: int
                    ) -> list[tuple[int, tuple[int, bool], int, int | None]]:
        """F-069 (R32): (trabajador, clave, `asignacion.id`,
        `sigrid_hmores_ide`) de cada línea del periodo."""
        ...

    def lineas_del_periodo(self, periodo_id: int) -> dict[int, list[Linea]]:
        """Mapa trabajador_ide → líneas (con datos de obra resueltos)."""
        ...

    def reemplazar(
        self,
        periodo_id: int,
        trabajador_ide: int,
        lineas: list[Linea],
        usuario: str,
    ) -> None:
        """Sustituye en bloque las líneas del trabajador (transaccional)."""
        ...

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
        """F-054 (R19, R23): la entrada aceptada de Sigrid en la línea de su
        clave, en su sitio (mismo `id` y subfilas) o nueva, con la traza de
        «ya registrada». Las demás líneas del trabajador no cambian."""
        ...

    def guardar_propuesta(
        self,
        periodo_id: int,
        trabajador_ide: int,
        clave: tuple[int, bool],
        propuesta: dict[str, Any],
        *,
        solo_si_vacia: bool = False,
    ) -> bool:
        """F-055 (R14, R15, R31): la propuesta del transfer en la línea,
        solo si sigue sin elegida (y sin propuesta con `solo_si_vacia`).
        Devuelve si la guardó."""
        ...


class IncidenciaRepository(Protocol):
    """Incidencias de los trabajadores por periodo (F-030, R17, R21)."""

    def de_periodo(self, periodo_id: int) -> dict[int, list[Incidencia]]:
        """trabajador → sus incidencias, con obra, letra y nombre."""
        ...

    def de_trabajador(self, periodo_id: int,
                      trabajador_ide: int) -> list[Incidencia]: ...

    def reemplazar(self, periodo_id: int, trabajador_ide: int,
                   incidencias: list[Incidencia], usuario: str) -> None:
        """Sustituye en bloque las del trabajador (transaccional)."""
        ...


class EventoRepository(Protocol):
    def registrar(
        self,
        periodo_id: int,
        trabajador_ide: int,
        tipo: TipoEvento,
        usuario: str,
        antes: list[dict[str, Any]],
        despues: list[dict[str, Any]],
    ) -> None: ...

    def ultimo_pendiente(
        self, periodo_id: int, trabajador_ide: int
    ) -> EventoPendiente | None:
        """Último evento no deshecho del trabajador, con su autor."""
        ...

    def marcar_deshecho(self, evento_id: int) -> None: ...

    def autores_ultimo_pendiente(self, periodo_id: int) -> dict[int, str]:
        """trabajador → autor de SU ÚLTIMO evento no deshecho del periodo
        (F-027); sin entrada si no tiene ninguno pendiente."""
        ...


class UnitOfWork(Protocol):
    """Frontera transaccional que agrupa los repositorios."""

    trabajadores: TrabajadorRepository
    obras: ObraRepository
    empresas: EmpresaRepository
    tipos_incidencia: TipoIncidenciaRepository  # F-030
    periodos: PeriodoRepository
    asignaciones: AsignacionRepository
    incidencias: IncidenciaRepository  # F-030
    eventos: EventoRepository
    vinculados: VinculadoRepository  # F-044
    importes: ImporteRepository  # F-069

    def __enter__(self) -> "UnitOfWork": ...

    def __exit__(self, *exc: object) -> None: ...

    def commit(self) -> None: ...

    def rollback(self) -> None: ...


class ExcelExporter(Protocol):
    def exportar(
        self,
        periodo: Periodo,
        filas: list[CuadranteTrabajador],
    ) -> bytes: ...
