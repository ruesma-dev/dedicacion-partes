# infrastructure/excel/envio_registro.py
"""F-088 · El libro de lo que se manda a registrar en Sigrid (R21, R22).

Dos hojas, en este orden: «Incidencias» y «Se envía a registrar». Fila 1, el
título con el mes y la fecha y hora (de Madrid) en que se pidió, y que es lo
pedido, no el resultado en Sigrid; fila 2, la cabecera con el estilo de
`exporter.py`; desde la 3, las filas que arma `application/envio_registro.py`.
Aquí solo se pinta.
"""
from __future__ import annotations

import io
from collections.abc import Sequence
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Alignment

from application.envio_registro import (
    COLUMNAS_ENVIO,
    COLUMNAS_INCIDENCIAS,
    FilaEnvio,
    FilaIncidencia,
)
from domain.models import Periodo
from infrastructure.excel.exporter import _mes, _rematar, _titulo_y_cabecera

_AJUSTE = Alignment(wrap_text=True, vertical="top")
_ANCHOS_ENVIO = (10, 30, 30, 18, 11, 40, 9, 10, 14, 30, 14, 50, 30)
_ANCHOS_INCIDENCIAS = (10, 30, 30, 18, 11, 28, 9, 10, 14, 14, 60, 12)
#: Columnas con ajuste de texto (1-based): «Qué se hará» y «Aviso /
#: motivo» en el envío; «Motivo» en las incidencias.
_AJUSTADAS_ENVIO = (6, 12)
_AJUSTADAS_INCIDENCIAS = (11,)
#: Columna «%» (G) de las dos hojas.
_COL_PCT = 7


class OpenpyxlRegistroExporter:
    def exportar(self, periodo: Periodo, momento: datetime, pruebas: bool,
                 envio: list[FilaEnvio],
                 incidencias: list[FilaIncidencia]) -> bytes:
        libro = Workbook()
        cola = (f"{_mes(periodo)} · enviado a registrar el "
                f"{momento:%d/%m/%Y} a las {momento:%H:%M} (hora de Madrid): "
                "lo pedido, no el resultado en Sigrid"
                + (" · MODO PRUEBAS" if pruebas else ""))
        _hoja(libro.active, "Incidencias", f"INCIDENCIAS · {cola}",
              COLUMNAS_INCIDENCIAS, [_valores_incidencia(f)
                                     for f in incidencias],
              "Sin incidencias", _AJUSTADAS_INCIDENCIAS, _ANCHOS_INCIDENCIAS)
        _hoja(libro.create_sheet(), "Se envía a registrar",
              f"SE ENVÍA A REGISTRAR · {cola}", COLUMNAS_ENVIO,
              [_valores_envio(f) for f in envio], "Nada que registrar",
              _AJUSTADAS_ENVIO, _ANCHOS_ENVIO)
        buffer = io.BytesIO()
        libro.save(buffer)
        return buffer.getvalue()


def _valores_envio(f: FilaEnvio) -> list:
    return [f.obra_cod, f.obra_nombre, f.trabajador, f.vinculado, f.destino,
            f.que_se_hara, f.can, f.hora, f.partida, f.origen, f.parte,
            f.aviso_motivo, f.confirmacion]


def _valores_incidencia(f: FilaIncidencia) -> list:
    return [f.obra_cod, f.obra_nombre, f.trabajador, f.vinculado, f.destino,
            f.tipo, f.can, f.hora, f.partida, f.parte, f.motivo, f.confirmada]


def _hoja(hoja, nombre: str, titulo: str, cabecera: list[str],
          filas: Sequence[list], vacia: str, ajustadas: tuple[int, ...],
          anchos: tuple[int, ...]) -> None:
    hoja.title = nombre
    _titulo_y_cabecera(hoja, titulo, cabecera)
    if not filas:
        hoja.cell(3, 1, vacia)
    for r, valores in enumerate(filas, start=3):
        for col, valor in enumerate(valores, start=1):
            celda = hoja.cell(r, col)
            if col == _COL_PCT:
                _celda_pct(celda, valor)
            else:
                celda.value = valor if valor != "" else None
            if col in ajustadas:
                celda.alignment = _AJUSTE
    _rematar(hoja, anchos, len(filas) + 2)


def _celda_pct(celda, can: float | None) -> None:
    """R22: la fracción (`can`) con `0%` si es entera y `0.00%` si no."""
    if can is None:
        return
    celda.value = float(can) + 0.0      # + 0.0: sin «-0» en el libro
    n = round(can * 100, 2)
    celda.number_format = "0%" if n == int(n) else "0.00%"
