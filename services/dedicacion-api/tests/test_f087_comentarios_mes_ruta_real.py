# tests/test_f087_comentarios_mes_ruta_real.py
"""F-087, ronda 2 (review 2, cambio requerido 1 y observaciones a-c): los
comentarios de las cantidades del mes llegan al Excel REAL con su etiqueta
«<tipo_res|tipo> <cod>: <texto>», por la ruta de producción entera:

  `GET …/export.xlsx` → `ObtenerCuadrante` → `PgImporteRepository.del_periodo`
  (el repositorio real, sobre una sesión doble que devuelve, para cada
  columna que pide la consulta, lo que daría la base) → `OpenpyxlExcelExporter`
  real, releído con openpyxl.

Nadie monta aquí un `ImporteMes` a mano: los arma el repositorio. Los
trabajadores de la muestra (F-024) no tienen subfilas de vinculados: los
comentarios del mes salen igual («deben salir siempre», observación b), y
también los de un vinculado que no está en sus líneas (observación c).
Sin red, sin BBDD y sin `.env`.
"""
from __future__ import annotations

import io
from decimal import Decimal
from types import SimpleNamespace

from infrastructure.db.orm_models import ImporteVinculadoORM
from infrastructure.db.repositories import PgImporteRepository
from infrastructure.excel.exporter import OpenpyxlExcelExporter
from openpyxl import load_workbook

from tests import test_f024_rutas_empresa as _rutas
from tests.test_f024_rutas_empresa import BASE

api = _rutas.api  # el fixture de F-024 (cliente, contenedor falso)


class _SesionFiel:
    """Sesión doble: por cada fila guardada (`importe_vinculado` + su
    `recurso_vinculado`), devuelve una tupla con lo que pide la consulta, en
    su orden: la entidad `ImporteVinculadoORM` o la columna del recurso por
    su nombre. Si la consulta cambia de columnas, la respuesta cambia con
    ella, como en la base."""

    def __init__(self, filas) -> None:
        self.filas = filas
        self.sentencias: list = []

    def execute(self, stmt):
        self.sentencias.append(stmt)
        cols = stmt.column_descriptions
        tuplas = [tuple(im if d.get("entity") is ImporteVinculadoORM
                        and d["type"] is ImporteVinculadoORM
                        else recurso[d["name"]] for d in cols)
                  for im, recurso in self.filas]
        return SimpleNamespace(all=lambda: tuplas)


def _fila(vid, trabajador, comentario, *, tipo, tipo_res, cod, cantidad=None):
    im = ImporteVinculadoORM(periodo_id=1, vinculado_ide=vid,
                             cantidad=cantidad, copiado=False,
                             comentario=comentario)
    return im, {"trabajador_ide": trabajador, "ide": vid, "tipo": tipo,
                "tipo_res": tipo_res, "cod": cod}


_FILAS = [
    # Ana (10): con líneas, ninguna con subfilas; un vinculado de km con
    # descripción de tipo y otro sin ella; y uno solo con espacios.
    _fila(7, 10, " visita a proveedor y obra", tipo="VP",
          tipo_res="Vehículo propio", cod="VP01", cantidad=Decimal(120)),
    _fila(8, 10, "peaje", tipo="CO", tipo_res=None, cod="CO01"),
    _fila(9, 10, "   ", tipo="VI", tipo_res="Viajes", cod="VI01"),
    # Eva (14): SIN CARGA, con un comentario del mes.
    _fila(12, 14, "sin obra este mes", tipo="VP",
          tipo_res="Vehículo propio", cod="VP02"),
]


def _exportar(api_):
    cliente, contenedor = api_
    uow = contenedor.uow()
    uow.importes = PgImporteRepository(_SesionFiel(_FILAS))
    contenedor.exporter = OpenpyxlExcelExporter()
    r = cliente.get(f"{BASE}/export.xlsx")
    assert r.status_code == 200, r.text
    return load_workbook(io.BytesIO(r.content))


def _primera_fila(hoja, nombre):
    """Columna I de la primera fila del grupo de `nombre` (la A va
    combinada: su valor está en la primera fila)."""
    for r in range(3, hoja.max_row + 1):
        if hoja.cell(r, 1).value == nombre:
            return r, hoja.cell(r, 9).value
    raise AssertionError(f"{nombre} no está en {hoja.title}")


def test_f087_r2_el_excel_real_lleva_los_del_mes_con_su_etiqueta(api):
    libro = _exportar(api)
    for nombre in ("Obras", "Detalle"):
        _, valor = _primera_fila(libro[nombre], "Ana")
        assert valor == ("Vehículo propio VP01: visita a proveedor y obra\n"
                         "CO CO01: peaje"), nombre


def test_f087_r2_sin_carga_lleva_los_suyos_en_las_tres_hojas(api):
    libro = _exportar(api)
    for hoja in libro.worksheets:
        r, valor = _primera_fila(hoja, "Eva")
        assert hoja.cell(r, 8).value == "SIN CARGA", hoja.title
        assert valor == "Vehículo propio VP02: sin obra este mes", hoja.title


def test_f087_r2_la_consulta_trae_tipo_tipo_res_y_cod_del_recurso():
    """El repositorio real rellena la etiqueta desde `recurso_vinculado`."""
    repo = PgImporteRepository(_SesionFiel(_FILAS))
    vp = repo.del_periodo(1)[10][7]
    assert (vp.tipo, vp.tipo_res, vp.cod) == ("VP", "Vehículo propio", "VP01")
    assert (vp.cantidad, vp.comentario) == (Decimal(120),
                                            " visita a proveedor y obra")
    assert repo.de_trabajador(1, 10)[8].cod == "CO01"
