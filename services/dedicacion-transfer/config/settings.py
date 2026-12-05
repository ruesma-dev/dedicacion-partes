# config/settings.py
"""Configuración de porcentajes-transfer: registro de la dedicación
mensual (porcentajes) en los partes de trabajo de Sigrid."""
from __future__ import annotations

from functools import lru_cache

from application.services.delegacion import config_incompleta
from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore",
        populate_by_name=True,
    )

    # --- sigrid-api (único acceso a Sigrid) --- #
    sigrid_api_base_url: str = Field(..., alias="SIGRID_API_BASE_URL")
    sigrid_api_function_key: str = Field(..., alias="SIGRID_API_FUNCTION_KEY")
    # La ESCRITURA solo admite 'ruesma' (nunca la réplica ruesma_rep).
    sigrid_api_database: str = Field("ruesma", alias="SIGRID_API_DATABASE")
    sigrid_api_timeout_s: float = Field(60.0, alias="SIGRID_API_TIMEOUT_S")
    # Tope de sentencias por batch de sigrid-api (MAX_STATEMENTS_PER_BATCH=20).
    sigrid_max_statements: int = Field(15, alias="SIGRID_MAX_STATEMENTS")
    # F-047: filas por lectura (`max_rows`). Con 2.000 fijo, las obras con
    # más partidas no se podían registrar (la 0696 tiene 3.024). Tiene que
    # caber en el `MAX_ALLOWED_ROWS` de sigrid-api (500.000 desplegado). Un
    # `truncated` sigue siendo error: nunca se decide con filas parciales.
    sigrid_max_rows: int = Field(200_000, alias="SIGRID_MAX_ROWS")
    # F-055 (R23, D5): lecturas a la vez contra sigrid-api en un lote
    # (`POST /api/registro/preflight-lote` y `/api/partidas/propuesta-lote`).
    # 1 = en serie, como antes de F-055. Fuera de 1-8 el transfer no arranca.
    sigrid_lecturas_paralelas: int = Field(4, alias="SIGRID_LECTURAS_PARALELAS",
                                           ge=1, le=8)

    # --- Modo PRUEBAS: fuerza TODAS las escrituras a una obra --- #
    obra_pruebas_forzar: bool = Field(True, alias="OBRA_PRUEBAS_FORZAR")
    obra_pruebas_cod: str = Field("0404", alias="OBRA_PRUEBAS_COD")
    # Marca en hmores.tex de las líneas escritas en modo pruebas.
    marca_pruebas: str = Field("PRUEBA-PORC", alias="MARCA_PRUEBAS")

    # --- Reglas de porcentajes --- #
    # La postventa se registra en la obra de postventa (capítulo = obra
    # original). Se puede desactivar para volver a omitirlas.
    postventa_registrar: bool = Field(True, alias="POSTVENTA_REGISTRAR")
    postventa_obra_cod: str = Field("POSTV2",
                                    alias="POSTVENTA_OBRA_COD")
    # F-039 (ARCHITECTURE.md#regla-var): obra de obras varias cuyas partidas
    # hoja activas con número inicial >= VAR_PARTIDA_DESDE se ofrecen como
    # obras propias. Vacío = sin obra VAR (ni universo ni líneas VAR).
    var_obra_cod: str = Field("VAR", alias="VAR_OBRA_COD")
    var_partida_desde: int = Field(29, alias="VAR_PARTIDA_DESDE")
    # F-050 (ARCHITECTURE.md#regla-partida): meses hacia atrás, desde el del
    # cuadrante (incluido), en los que se busca la partida del parte anterior
    # y del último parte del recurso.
    propuesta_meses_atras: int = Field(24, alias="PROPUESTA_MESES_ATRAS")
    # F-062 (R19, D6): meses hacia atrás, desde el del cuadrante, en los que
    # se leen las rachas de incidencia (`CI*`/`CIZ`); al menos 1 (M−1).
    incidencias_meses_atras: int = Field(12, alias="INCIDENCIAS_MESES_ATRAS",
                                         ge=1)

    # --- F-053: delegados (ARCHITECTURE.md#regla-delegacion) --- #
    # Códigos de `auxrestip` (tipo de recurso) de los delegados, por comas.
    # Vacía = F-053 apagada: el registro decide como antes (R2).
    delegado_tipos: str = Field("99", alias="DELEGADO_TIPOS")
    # Obra del parte de delegación del año, en la empresa de la línea.
    delegacion_obra_cod: str = Field("GG", alias="DELEGACION_OBRA_COD")
    # Lo que reconoce el parte de delegación en `con.res` (D2), sin la letra
    # acentuada; y la descripción del que crea el transfer (la contiene, R3).
    delegacion_parte_marca: str = Field("COSTE DELEGACI",
                                        alias="DELEGACION_PARTE_MARCA")
    delegacion_parte_descripcion: str = Field(
        "Parte GASTOS GENERALES (COSTE DELEGACION)",
        alias="DELEGACION_PARTE_DESCRIPCION")
    # La partida de delegación de cada obra: su código o la subcuenta de su
    # cuenta (`obrparpar.caaide`) (D4).
    delegacion_partidas: str = Field("CP.7,CP.07", alias="DELEGACION_PARTIDAS")
    delegacion_subcuenta: str = Field("CP0007", alias="DELEGACION_SUBCUENTA")

    @model_validator(mode="after")
    def _delegacion_completa(self) -> Settings:
        """F-053 (R3): con delegados, sin obra, marca o descripción, o con
        una descripción que no contiene la marca en sus primeros 128
        caracteres (review B5), el transfer no arranca. La regla vive en
        `delegacion.py`, junto a la que reconoce el parte (review O2)."""
        problema = config_incompleta(
            self.delegado_tipos, self.delegacion_obra_cod,
            self.delegacion_parte_marca, self.delegacion_parte_descripcion)
        if problema:
            raise ValueError(problema)
        return self

    # --- Constantes del modelo Sigrid (confirmadas con datos reales) --- #
    tip_parte_trabajo: int = Field(35, alias="TIP_PARTE_TRABAJO")
    est_parte_activo: int = Field(1, alias="EST_PARTE_ACTIVO")
    # F-037: estados de un parte CERRADO, solo para los textos de los avisos
    # (DA7 de `partes`). «Cerrado» es todo lo que no es `est_parte_activo`.
    est_parte_cerrado: int = Field(3, alias="EST_PARTE_CERRADO")
    est_parte_imputado: int = Field(10, alias="EST_PARTE_IMPUTADO")
    paso_pos: int = Field(64, alias="PASO_POS")

    # --- Servidor --- #
    api_host: str = Field("0.0.0.0", alias="API_HOST")
    api_port: int = Field(8006, alias="API_PORT")
    log_level: str = Field("INFO", alias="LOG_LEVEL")
    log_dir: str = Field("logs", alias="LOG_DIR")


@lru_cache
def get_settings() -> Settings:
    return Settings()
