# infrastructure/db/orm_models.py
"""Modelos ORM (SQLAlchemy 2.0, estilo Mapped/mapped_column)."""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    false,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TrabajadorORM(Base):
    __tablename__ = "trabajador"

    # `res.ide` del RECURSO de Sigrid (F-026, D1): es el que la API manda al
    # transfer. Antes de F-026 era el `emp.ide` de la ficha de empleado.
    ide: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    cod: Mapped[str | None] = mapped_column(Text)
    nombre: Mapped[str] = mapped_column(Text, nullable=False)
    dni: Mapped[str | None] = mapped_column(Text)
    categoria: Mapped[str | None] = mapped_column(Text)
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    # Empresa de la ficha en Sigrid (`con.emp`, F-023). Nulable y sin default a
    # propósito: sobre una tabla con filas el ADD COLUMN lo deriva
    # `esquema.alters_faltantes` y las filas previas quedan a NULL hasta el
    # siguiente sync, que las rellena.
    empresa: Mapped[int | None] = mapped_column(Integer)
    # Fecha de baja del recurso (`con.fecbaj`, AAAAMMDD; NULL = sin baja),
    # F-026 R8. Decide la vigencia por mes (domain/vigencia.py). Nulable y
    # sin default: el ADD COLUMN lo deriva `esquema.alters_faltantes`.
    fecha_baja: Mapped[int | None] = mapped_column(Integer)
    sync_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (Index("ix_trabajador_activo_nombre", "activo", "nombre"),)


class ObraORM(Base):
    __tablename__ = "obra"

    ide: Mapped[int] = mapped_column(BigInteger, primary_key=True)  # ide de Sigrid
    cod: Mapped[str] = mapped_column(Text, nullable=False)
    descripcion: Mapped[str] = mapped_column(Text, nullable=False, default="")
    estado_sigrid: Mapped[str | None] = mapped_column(Text)
    activa: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    # Empresa de la ficha (`con.emp`, F-023): un mismo `cod` en dos empresas son
    # dos obras, cada una con su `ide`. Nulable y sin default, como en trabajador.
    empresa: Mapped[int | None] = mapped_column(Integer)
    # En el universo de postventa del transfer (F-025, R21). Independiente de
    # `activa`. `false` en servidor: el ADD COLUMN que deriva
    # `esquema.alters_faltantes` vale sobre una tabla con filas, y el
    # siguiente sync la rellena.
    admite_postventa: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=false()
    )
    # Entrada VAR (F-039, docs/ARCHITECTURE.md#regla-var): obra y partida de
    # Sigrid donde se registran sus líneas. `NULL` en las obras normales;
    # nulables y sin default, así el ADD COLUMN derivado vale sin migración.
    registro_obra_ide: Mapped[int | None] = mapped_column(BigInteger)
    registro_obra_cod: Mapped[str | None] = mapped_column(Text)
    registro_paride: Mapped[int | None] = mapped_column(BigInteger)
    # F-074 (R11, D2): la partida de postventa de la obra en el universo del
    # transfer (la que casa en el sync) o, si no casa, su motivo. Nulables y
    # sin default: el ADD COLUMN derivado vale sin migración y el siguiente
    # sync las rellena.
    postventa_partida_ide: Mapped[int | None] = mapped_column(BigInteger)
    postventa_partida_cod: Mapped[str | None] = mapped_column(Text)
    postventa_partida_res: Mapped[str | None] = mapped_column(Text)
    postventa_motivo: Mapped[str | None] = mapped_column(Text)
    sync_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (Index("ix_obra_activa_cod", "activa", "cod"),)


class EmpresaORM(Base):
    """Catálogo de empresas de Sigrid (`auxemp`), copia de solo lectura (F-032).

    La clave es `auxemp.numemp`, que es lo que casa con `con.emp` de las
    fichas de trabajador y obra; por eso NO se llama `empresa` (en este
    esquema esa columna es la referencia de las fichas a la empresa). La
    tabla la crea `create_all` al arrancar: nada de DDL a mano.
    """

    __tablename__ = "empresa"

    numemp: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=False
    )
    cod: Mapped[str | None] = mapped_column(Text)
    nombre: Mapped[str | None] = mapped_column(Text)  # auxemp.res
    # Tal cual vienen de Sigrid: «de baja» lo decide el dominio
    # (`domain.empresas.empresa_de_baja`), no la tabla.
    fecbaj: Mapped[int | None] = mapped_column(Integer)
    desact: Mapped[int | None] = mapped_column(Integer)
    sync_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class PeriodoORM(Base):
    __tablename__ = "periodo"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    anio: Mapped[int] = mapped_column(Integer, nullable=False)
    mes: Mapped[int] = mapped_column(Integer, nullable=False)
    estado: Mapped[str] = mapped_column(Text, nullable=False, default="ABIERTO")
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    cerrado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # F-046 (R11-R13): quién cerró (tal cual llega en X-Usuario) y quién y
    # cuándo reabrió por última vez. Solo auditoría: no sale en ninguna
    # respuesta (D6). Nulables: `esquema.py` las añade a una base ya creada.
    cerrado_por: Mapped[str | None] = mapped_column(Text)
    reabierto_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    reabierto_por: Mapped[str | None] = mapped_column(Text)

    __table_args__ = (
        UniqueConstraint("anio", "mes", name="uq_periodo_anio_mes"),
        CheckConstraint("mes BETWEEN 1 AND 12", name="ck_periodo_mes"),
        CheckConstraint("estado IN ('ABIERTO','CERRADO')", name="ck_periodo_estado"),
    )


class AsignacionORM(Base):
    __tablename__ = "asignacion"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    periodo_id: Mapped[int] = mapped_column(
        ForeignKey("periodo.id", ondelete="CASCADE"), nullable=False
    )
    trabajador_ide: Mapped[int] = mapped_column(
        ForeignKey("trabajador.ide"), nullable=False
    )
    obra_ide: Mapped[int] = mapped_column(ForeignKey("obra.ide"), nullable=False)
    es_postventa: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    porcentaje: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    actualizado_por: Mapped[str] = mapped_column(Text, nullable=False, default="local")

    # Traza del registro en Sigrid, escrita por `application/registro_sigrid.py`
    # y, desde F-054 (R23), por `aceptar_entrada` del repositorio al aceptar
    # una entrada traída de Sigrid (motivo «traída de Sigrid»); por nadie más
    # (ningún endpoint ni esquema Pydantic la expone). Las seis
    # son NULABLES y sin default a propósito: una asignación recién creada aún
    # no está registrada, y esa ausencia de valor es su estado inicial legítimo.
    # `String(N)` en vez del `Text` del resto del fichero porque son las
    # longitudes que la tabla ya tiene en la base; cambiarlas sería una
    # migración de tipo (ver `specs/F-003-orm-columnas-sigrid/design.md` §2).
    sigrid_estado: Mapped[str | None] = mapped_column(String(16))
    sigrid_parte_cod: Mapped[str | None] = mapped_column(String(24))
    sigrid_hmores_ide: Mapped[int | None] = mapped_column(Integer)
    sigrid_motivo: Mapped[str | None] = mapped_column(String(300))
    sigrid_registrado_at_utc: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
    sigrid_registrado_by: Mapped[str | None] = mapped_column(String(64))
    # Partida ELEGIDA de la línea (F-050, R12, D4,
    # docs/ARCHITECTURE.md#regla-partida): las tres nulas = automática (se
    # registra con la propuesta del transfer). Nulables y sin default: el
    # ADD COLUMN lo deriva `esquema.alters_faltantes`, sin migración.
    partida_ide: Mapped[int | None] = mapped_column(BigInteger)
    partida_cod: Mapped[str | None] = mapped_column(Text)
    partida_res: Mapped[str | None] = mapped_column(Text)
    # Propuesta GUARDADA de una línea automática (F-055, R13, D2,
    # docs/ARCHITECTURE.md#regla-partida): la calcula el transfer y la guarda
    # la api (preflight, selector y segundo plano); al registrar viaja como
    # `propuesta_*` y, si sigue valiendo, se escribe con ella. Nulables y sin
    # default: el ADD COLUMN lo deriva `esquema.alters_faltantes`.
    propuesta_ide: Mapped[int | None] = mapped_column(BigInteger)
    propuesta_cod: Mapped[str | None] = mapped_column(Text)
    propuesta_res: Mapped[str | None] = mapped_column(Text)
    propuesta_metodo: Mapped[str | None] = mapped_column(Text)
    propuesta_origen: Mapped[str | None] = mapped_column(Text)
    # Comentario de la línea del titular (F-069, R9, D14): viaja como `tex`
    # de su línea en Sigrid. Nulable y sin default (ADD COLUMN de `esquema`).
    comentario: Mapped[str | None] = mapped_column(String(200))

    __table_args__ = (
        UniqueConstraint(
            "periodo_id",
            "trabajador_ide",
            "obra_ide",
            "es_postventa",
            name="uq_asignacion_linea",
        ),
        CheckConstraint(
            "porcentaje > 0 AND porcentaje <= 100", name="ck_asignacion_pct"
        ),
        Index("ix_asignacion_periodo_trab", "periodo_id", "trabajador_ide"),
    )


class TipoIncidenciaORM(Base):
    """Catálogo de tipos de incidencia, copia de solo lectura de `auxhor` de
    Sigrid (los `CI*` salvo `CIZ`), que trae el sync (F-030, R3, D1). La clave
    es el `auxhor.ide`: nunca la genera PostgreSQL. Un código que deja de
    leerse o tiene fecha de baja queda `activa = false`; no se borra (R5).
    Tabla NUEVA: la crea `create_all` al arrancar, como `empresa` (F-032)."""

    __tablename__ = "tipo_incidencia"

    ide: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=False
    )
    codigo: Mapped[str] = mapped_column(Text, nullable=False)
    letra: Mapped[str] = mapped_column(Text, nullable=False)
    nombre: Mapped[str] = mapped_column(Text, nullable=False)
    activa: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    sync_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class IncidenciaORM(Base):
    """Incidencia de un trabajador en una obra durante un tramo de días del
    periodo (F-030, R17, docs/ARCHITECTURE.md#regla-incidencia). Va aparte de
    `asignacion` (cuyo `CHECK porcentaje > 0` sigue): no es una línea de % y
    no cuenta para el 100 % (R22). Tabla NUEVA, por `create_all`.

    La traza `sigrid_*` la escribe solo `application/registro_sigrid.py`
    (R31), como la de la asignación: nulables y sin default.

    Anexo R30 (R38, R39): `quitada` marca la registrada que el usuario quitó
    (sigue en Sigrid hasta retirarla a mano; nunca se borra la fila) y
    `sigrid_dia_ini`/`_fin`, el día de Sigrid de cada línea del par. Llegan
    a una base ya creada por `alters_faltantes` (`quitada` con
    `server_default`). F-062 (R15): `sigrid_dia_fin_antes`, igual."""

    __tablename__ = "incidencia"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    periodo_id: Mapped[int] = mapped_column(
        ForeignKey("periodo.id", ondelete="CASCADE"), nullable=False
    )
    trabajador_ide: Mapped[int] = mapped_column(
        ForeignKey("trabajador.ide"), nullable=False
    )
    obra_ide: Mapped[int] = mapped_column(ForeignKey("obra.ide"), nullable=False)
    codigo: Mapped[str] = mapped_column(Text, nullable=False)  # `CI*` de auxhor
    dia_desde: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    dia_hasta: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    actualizado_por: Mapped[str] = mapped_column(Text, nullable=False, default="local")
    sigrid_estado: Mapped[str | None] = mapped_column(String(16))
    sigrid_parte_cod: Mapped[str | None] = mapped_column(String(24))
    # `hmores.ide` de la línea de inicio (`CI*`) y de la de fin (`CIZ`).
    sigrid_ide_ini: Mapped[int | None] = mapped_column(Integer)
    sigrid_ide_fin: Mapped[int | None] = mapped_column(Integer)
    sigrid_motivo: Mapped[str | None] = mapped_column(String(300))
    sigrid_registrado_at_utc: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
    sigrid_registrado_by: Mapped[str | None] = mapped_column(String(64))
    # Anexo R30, al final para no mover el DDL de T3.
    quitada: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=false()
    )
    sigrid_dia_ini: Mapped[int | None] = mapped_column(SmallInteger)
    sigrid_dia_fin: Mapped[int | None] = mapped_column(SmallInteger)
    # F-062 (R15): el día original del `CIZ` ajeno que movió su `fin` (para
    # devolverlo, R16-R17). Al final, por `alters_faltantes`.
    sigrid_dia_fin_antes: Mapped[int | None] = mapped_column(SmallInteger)

    __table_args__ = (
        CheckConstraint(
            "dia_desde BETWEEN 1 AND 31 AND dia_hasta BETWEEN dia_desde AND 31",
            name="ck_incidencia_dias",
        ),
        Index("ix_incidencia_periodo_trab", "periodo_id", "trabajador_ide"),
    )


class EventoORM(Base):
    __tablename__ = "evento"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    periodo_id: Mapped[int] = mapped_column(
        ForeignKey("periodo.id", ondelete="CASCADE"), nullable=False
    )
    trabajador_ide: Mapped[int] = mapped_column(BigInteger, nullable=False)
    tipo: Mapped[str] = mapped_column(Text, nullable=False)
    usuario: Mapped[str] = mapped_column(Text, nullable=False, default="local")
    snapshot_antes: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB, nullable=False, default=list
    )
    snapshot_despues: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB, nullable=False, default=list
    )
    deshecho: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        Index(
            "ix_evento_periodo_trab_id",
            "periodo_id",
            "trabajador_ide",
            "id",
        ),
    )


class RecursoVinculadoORM(Base):
    """Recurso no persona de Sigrid (teléfono, gasoil, vehículo…) con el campo
    «Recurso Asociado» y su vínculo (F-044, R5, docs/ARCHITECTURE.md
    #regla-vinculado). Lo escribe solo el sync (`UpsertVinculadosStep`). La
    clave es el `res.ide` de Sigrid: nunca la genera PostgreSQL.

    `trabajador_ide` nulo cuando no hay vínculo (`estado_vinculo` lo dice:
    `sin_campo` o `no_trabajador`); el que deja de llegar o pierde su
    trabajador queda `activo = false` y no se borra: sus subfilas ya
    guardadas lo siguen nombrando. Tabla NUEVA, por `create_all`."""

    __tablename__ = "recurso_vinculado"

    ide: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=False
    )
    trabajador_ide: Mapped[int | None] = mapped_column(
        ForeignKey("trabajador.ide"), nullable=True
    )
    tipo: Mapped[str | None] = mapped_column(Text)        # `auxrestip.cod`
    tipo_res: Mapped[str | None] = mapped_column(Text)    # su descripción
    cod: Mapped[str | None] = mapped_column(Text)
    descripcion: Mapped[str | None] = mapped_column(Text)
    # `con.emp` y `con.fecbaj` (AAAAMMDD) del recurso (design §7.2).
    empresa: Mapped[int | None] = mapped_column(Integer)
    fecha_baja: Mapped[int | None] = mapped_column(Integer)
    horide: Mapped[int | None] = mapped_column(BigInteger)  # `res.horide`
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    estado_vinculo: Mapped[str] = mapped_column(Text, nullable=False)
    sincronizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(),
        onupdate=func.now()
    )

    __table_args__ = (
        Index("ix_recurso_vinculado_trabajador", "trabajador_ide", "activo"),
    )


class AsignacionVinculadoORM(Base):
    """Lo que se guarda de la subfila de un vinculado en una línea (F-044,
    R5, R8, R9, R30): la partida ELEGIDA (`partida_*`), la propuesta GUARDADA
    (`propuesta_*`, como en `asignacion`) y la traza del registro
    (`sigrid_*`). Fila solo cuando hay algo que guardar: la subfila sin fila
    es automática y sin registrar.

    Cuelga de la asignación con `ON DELETE CASCADE`: `reemplazar` borra y
    vuelve a insertar las líneas, y con ellas lo que la fila lleve. Todas las
    columnas de datos son nulables y sin default. La escribe
    `upsert_asignacion_vinculado` (`INSERT … ON CONFLICT` sobre la pareja).
    Tabla NUEVA, por `create_all`."""

    __tablename__ = "asignacion_vinculado"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    asignacion_id: Mapped[int] = mapped_column(
        ForeignKey("asignacion.id", ondelete="CASCADE"), nullable=False
    )
    vinculado_ide: Mapped[int] = mapped_column(
        ForeignKey("recurso_vinculado.ide"), nullable=False
    )
    partida_ide: Mapped[int | None] = mapped_column(BigInteger)
    partida_cod: Mapped[str | None] = mapped_column(Text)
    partida_res: Mapped[str | None] = mapped_column(Text)
    propuesta_ide: Mapped[int | None] = mapped_column(BigInteger)
    propuesta_cod: Mapped[str | None] = mapped_column(Text)
    propuesta_res: Mapped[str | None] = mapped_column(Text)
    propuesta_metodo: Mapped[str | None] = mapped_column(Text)
    propuesta_origen: Mapped[str | None] = mapped_column(Text)
    # Traza, con las longitudes de la de `asignacion`.
    sigrid_estado: Mapped[str | None] = mapped_column(String(16))
    sigrid_motivo: Mapped[str | None] = mapped_column(String(300))
    sigrid_parte: Mapped[str | None] = mapped_column(String(24))
    sigrid_hmores_ide: Mapped[int | None] = mapped_column(Integer)
    # F-069 (R3, D7, D12): la cantidad POR OBRA (caja) de esta línea, si su
    # vinculado es de reparto `obra`; si se copió del mes anterior sin
    # revisar (D11), y el comentario del vinculado en esta línea (R9).
    # Nulables y sin default, como el resto (ADD COLUMN de `esquema`).
    cantidad: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    copiado: Mapped[bool | None] = mapped_column(Boolean)
    comentario: Mapped[str | None] = mapped_column(String(200))

    __table_args__ = (
        UniqueConstraint("asignacion_id", "vinculado_ide",
                         name="uq_asignacion_vinculado"),
    )


class ImporteVinculadoORM(Base):
    """La cantidad DEL MES de un vinculado de reparto `pct` (km y viajes;
    F-069, R3, D7): una por periodo y vinculado, que el transfer reparte con
    el % de cada línea del titular. `copiado` si vino de copiar el mes
    anterior y nadie la ha revisado (D11). D19: `cantidad` nulable (un
    comentario sin cantidad se guarda igual); sin cantidad ni comentario no
    hay fila. Tabla NUEVA, por `create_all`."""

    __tablename__ = "importe_vinculado"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    periodo_id: Mapped[int] = mapped_column(
        ForeignKey("periodo.id", ondelete="CASCADE"), nullable=False
    )
    vinculado_ide: Mapped[int] = mapped_column(
        ForeignKey("recurso_vinculado.ide"), nullable=False
    )
    cantidad: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    copiado: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=false())
    comentario: Mapped[str | None] = mapped_column(String(200))
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    actualizado_por: Mapped[str] = mapped_column(Text, nullable=False, default="local")

    __table_args__ = (
        UniqueConstraint("periodo_id", "vinculado_ide",
                         name="uq_importe_vinculado"),
    )
