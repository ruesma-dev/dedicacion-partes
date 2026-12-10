# tests/test_f087_excel_comentarios.py
"""Tests offline de F-087: la columna I del Excel se llama «Comentarios» y
lleva el comentario guardado de cada línea (`Linea.comentario`, F-069 R9) y,
detrás, los de sus subfilas de vinculados (`SubfilaVinculado.comentario`),
uno por renglón y cada vinculado como «<tipo_res o tipo> <cod>: …». Los de
las cantidades del mes del trabajador (`CuadranteTrabajador.importes`) van
detrás, en la primera fila de su grupo en cada hoja, también en la «SIN
CARGA» (cambio pedido en human_review, 2026-12-09).

Dos niveles, como F-045 y F-076: contenido (`texto_comentarios` y los
grupos) y libro (exportador releído con openpyxl). Nombres inventados; sin
red, sin BBDD y sin ficheros.
"""
from __future__ import annotations

import dataclasses
import io
from decimal import Decimal

from domain.models import (
    CuadranteTrabajador,
    ImporteMes,
    Periodo,
    SubfilaVinculado,
)
from infrastructure.excel.contenido import (
    grupos_detalle,
    grupos_pestana,
    texto_comentarios,
    texto_comentarios_mes,
)
from infrastructure.excel.exporter import OpenpyxlExcelExporter
from openpyxl import load_workbook

from tests.test_f040_excel import _fila, _linea

_PERIODO = Periodo(anio=2026, mes=12)
_CAJA = SubfilaVinculado(vinculado_ide=1, tipo="CJ", tipo_res="Caja",
                         cod="CJ01", comentario="  tres viajes ")
_FURGO = SubfilaVinculado(vinculado_ide=2, tipo="VE", tipo_res=None,
                          cod="VE07", comentario="ida y vuelta")
_SIN = SubfilaVinculado(vinculado_ide=3, tipo="TF", tipo_res="Teléfono",
                        cod="TF02", comentario="   ")
_VP = ImporteMes(vinculado_ide=7, tipo="KM", cod="VP01", unidad="km",
                 cantidad=Decimal(120), comentario=" visita a proveedor y obra")
_VACIO = ImporteMes(vinculado_ide=8, tipo="CO", cod="CO02", comentario="  ")
_PEAJE = ImporteMes(vinculado_ide=9, tipo="CO", cod="CO01", comentario="peaje")
_MES_ALFA = "KM VP01: visita a proveedor y obra"


def _con(linea, comentario=None, vinculados=()):
    return dataclasses.replace(linea, comentario=comentario,
                               vinculados=tuple(vinculados))


def _con_mes(fila, *importes):
    return dataclasses.replace(fila, importes=tuple(importes))


def _muestra() -> list[CuadranteTrabajador]:
    """ALFA: línea con comentario y vinculados; solo vinculado; solo línea;
    ninguno (con un vinculado sin comentario); y comentarios del mes (uno
    vacío). BETA: postventa con comentario, sin mes. DELTA: obra sin
    comentario y postventa con él, y mes (sale en las dos pestañas). GAMMA:
    sin líneas (SIN CARGA) y con mes."""
    return [
        _con_mes(_fila(1, "ALFA PRUEBA UNO",
              _con(_linea("0101", "Obra Ficticia Norte", "40"),
                   "revisar horas", [_CAJA, _SIN, _FURGO]),
              _con(_linea("0102", "Obra Ficticia Sur", "30"),
                   None, [_SIN, _CAJA]),
              _con(_linea("0103", "Obra Ficticia Este", "20"), "solo línea"),
              _con(_linea("0104", "Obra Ficticia Oeste", "10"), "  ",
                   [_SIN])), _VP, _VACIO),
        _fila(2, "BETA PRUEBA DOS",
              _con(_linea("0702", "Hotel Inventado", "100", postventa=True),
                   "garantía")),
        _con_mes(_fila(4, "DELTA PRUEBA CUATRO",
                       _linea("0105", "Obra Ficticia Centro", "60"),
                       _con(_linea("0703", "Hotel Soñado", "40",
                                   postventa=True), "humedad")),
                 _PEAJE),
        _con_mes(_fila(3, "GAMMA PRUEBA TRES"), _VP, _PEAJE),
    ]


def _libro():
    contenido = OpenpyxlExcelExporter().exportar(_PERIODO, _muestra())
    return load_workbook(io.BytesIO(contenido))


# ----------------------------------------------------------------------
# Contenido
# ----------------------------------------------------------------------
def test_f087_linea_y_vinculados_en_orden_uno_por_renglon():
    ln = _muestra()[0].lineas[0]
    assert texto_comentarios(ln) == (
        "revisar horas\nCaja CJ01: tres viajes\nVE VE07: ida y vuelta")


def test_f087_solo_vinculado_solo_linea_y_ninguno():
    lineas = _muestra()[0].lineas
    assert texto_comentarios(lineas[1]) == "Caja CJ01: tres viajes"
    assert texto_comentarios(lineas[2]) == "solo línea"
    assert texto_comentarios(lineas[3]) == ""


def test_f087_vinculado_sin_tipo_ni_codigo_solo_el_texto():
    ln = _con(_linea("0105", "X", "1"), None,
              [SubfilaVinculado(vinculado_ide=4, comentario="suelto")])
    assert texto_comentarios(ln) == "suelto"


def test_f087_comentarios_del_mes_con_etiqueta_sin_vacios():
    filas = _muestra()
    assert texto_comentarios_mes(filas[0]) == _MES_ALFA
    assert texto_comentarios_mes(filas[1]) == ""
    assert texto_comentarios_mes(filas[3]) == (
        f"{_MES_ALFA}\nCO CO01: peaje")


def test_f087_grupos_mes_en_la_primera_fila_tambien_sin_carga():
    detalle = grupos_detalle(_muestra(), "Postv-")
    assert [ln.comentarios for ln in detalle[0].lineas] == [
        "revisar horas\nCaja CJ01: tres viajes\nVE VE07: ida y vuelta\n"
        + _MES_ALFA, "Caja CJ01: tres viajes", "solo línea", ""]
    assert detalle[1].lineas[0].comentarios == "garantía"
    assert [ln.comentarios for ln in detalle[2].lineas] == [
        "CO CO01: peaje", "humedad"]
    assert detalle[3].estado == "SIN CARGA"
    assert detalle[3].lineas[0].comentarios == f"{_MES_ALFA}\nCO CO01: peaje"
    postv = grupos_pestana(_muestra(), "Postv-", postventa=True)
    assert [g.lineas[0].comentarios for g in postv] == [
        "garantía", "humedad\nCO CO01: peaje",
        f"{_MES_ALFA}\nCO CO01: peaje"]


# ----------------------------------------------------------------------
# Libro
# ----------------------------------------------------------------------
def test_f087_cabecera_comentarios_en_las_tres_hojas():
    libro = _libro()
    assert [h.title for h in libro.worksheets] == [
        "Obras", "Postventa", "Detalle"]
    for hoja in libro.worksheets:
        assert hoja["I2"].value == "Comentarios", hoja.title
        assert hoja.max_column == 9
        assert hoja.auto_filter.ref == f"A2:I{hoja.max_row}", hoja.title


def test_f087_celdas_de_comentarios_por_hoja():
    libro = _libro()
    alfa = ["revisar horas\nCaja CJ01: tres viajes\nVE VE07: ida y vuelta\n"
            + _MES_ALFA, "Caja CJ01: tres viajes", "solo línea", None]
    gamma = f"{_MES_ALFA}\nCO CO01: peaje"   # SIN CARGA, en las tres
    esperado = {
        "Obras": alfa + ["CO CO01: peaje", gamma],
        "Postventa": ["garantía", "humedad\nCO CO01: peaje", gamma],
        "Detalle": alfa + ["garantía", "CO CO01: peaje", "humedad", gamma],
    }
    for nombre, valores in esperado.items():
        hoja = libro[nombre]
        assert [hoja.cell(r, 9).value
                for r in range(3, hoja.max_row + 1)] == valores, nombre
        assert hoja.cell(hoja.max_row, 8).value == "SIN CARGA", nombre
        for r in range(3, hoja.max_row + 1):
            celda = hoja.cell(r, 9)
            assert celda.alignment.wrap_text is True, (nombre, r)
            assert celda.alignment.vertical == "top", (nombre, r)
        assert not any(str(rango).startswith("I")
                       for rango in hoja.merged_cells.ranges), nombre


def test_f087_el_resto_de_columnas_no_cambia():
    """Mismo libro sin comentarios: columnas A-H idénticas."""
    sin = [dataclasses.replace(f, lineas=[_con(ln) for ln in f.lineas],
                               importes=()) for f in _muestra()]
    con_libro = _libro()
    sin_libro = load_workbook(io.BytesIO(
        OpenpyxlExcelExporter().exportar(_PERIODO, sin)))
    for nombre in ("Obras", "Postventa", "Detalle"):
        a, b = con_libro[nombre], sin_libro[nombre]
        assert a.max_row == b.max_row
        for r in range(1, a.max_row + 1):
            for c in range(1, 9):
                assert a.cell(r, c).value == b.cell(r, c).value, (nombre, r, c)
        assert {str(x) for x in a.merged_cells.ranges} == {
            str(x) for x in b.merged_cells.ranges}
