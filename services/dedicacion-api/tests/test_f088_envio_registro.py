# tests/test_f088_envio_registro.py
"""F-088 · El Excel de lo que se manda a registrar en Sigrid (api).

Tres niveles (specs/F-088-incidencias-registro-excel/design.md §4-§5):

  - Filas (`application/envio_registro.py`): «Se envía a registrar»
    (R11-R16) e «Incidencias» (R17-R18), con los nombres del mes (R19) y
    elementos incompletos (R20).
  - Libro (`infrastructure/excel/envio_registro.py`): hojas, títulos,
    cabeceras y formato (R21-R22).
  - Ruta (`POST …/registro/enviado.xlsx`): respuesta, validación y que no
    llama al registro ni hace `commit` (R8-R10).

Los dobles del `pf` llevan la forma que PUBLICA el transfer (su adaptador
`interface_adapters/api/app.py`, `_respuesta_preflight`), no el `asdict` sin
más: las acciones con su `clave`, las líneas `CI*` solo con
`CLAVES_INCIDENCIA` (más `fec_antes` en una `editar` y `ajena` si lo es) y los
cierres sin `_CIERRE_PRIVADO` (docs/CONVENTIONS.md, «Tests»). Los servicios no
comparten intérprete (los dos tienen `application`, `domain`...), así que esas
constantes y los campos de cada dataclass se LEEN del código del transfer con
`ast`, sin importarlo: si cambian, cambian los dobles y la guarda
`test_f088_r20_los_dobles_tienen_la_forma_que_publica_el_transfer` lo dice.
Nombres y obras inventados. Sin red ni BBDD: el libro vive en memoria.
"""
from __future__ import annotations

import ast
import copy
import io
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient
from openpyxl import load_workbook

from application.envio_registro import (
    COLUMNAS_ENVIO,
    COLUMNAS_INCIDENCIAS,
    FilaEnvio,
    FilaIncidencia,
    filas_envio,
    filas_incidencias,
)
from config.settings import Settings
from domain.models import Incidencia, Periodo, Trabajador
from interface_adapters.api.app import build_app
from interface_adapters.api.deps import obtener_contenedor

# ================== la forma que publica el transfer ===================== #
TRANSFER = Path(__file__).resolve().parents[2] / "dedicacion-transfer"
_APP_TRANSFER = TRANSFER / "interface_adapters" / "api" / "app.py"


def _arbol(ruta: Path) -> ast.Module:
    return ast.parse(ruta.read_text(encoding="utf-8"))


def _constante_transfer(nombre: str) -> tuple[str, ...]:
    """Una tupla de textos del adaptador del transfer, leída sin importarlo."""
    for nodo in _arbol(_APP_TRANSFER).body:
        destino = (nodo.targets[0] if isinstance(nodo, ast.Assign)
                   else getattr(nodo, "target", None))
        if isinstance(destino, ast.Name) and destino.id == nombre:
            return tuple(ast.literal_eval(nodo.value))
    raise AssertionError(f"{nombre} ya no está en {_APP_TRANSFER}")


def _campos_transfer(relativa: str, clase: str) -> list[str]:
    """Los campos de un dataclass del transfer, en orden (los de `asdict`)."""
    for nodo in _arbol(TRANSFER / relativa).body:
        if isinstance(nodo, ast.ClassDef) and nodo.name == clase:
            return [x.target.id for x in nodo.body
                    if isinstance(x, ast.AnnAssign)
                    and isinstance(x.target, ast.Name)]
    raise AssertionError(f"{clase} ya no está en {relativa}")


#: `_con_incidencias` publica solo estas claves de cada `AccionIncidencia`.
CLAVES_INCIDENCIA = _constante_transfer("CLAVES_INCIDENCIA")
#: `_con_rachas` quita estas de cada `CierreRacha`.
CIERRE_PRIVADO = _constante_transfer("_CIERRE_PRIVADO")
_MODELOS = "domain/models/registro_models.py"


def _clave_conflicto(a: dict) -> str:
    """`clave_conflicto` del transfer (`CAMPOS_CLAVE`: recurso, periodo,
    hora, `paride`; `None` vale 0)."""
    return (f"{int(a.get('recurso_ide') or 0)}|{a['ano']}{a['mes']:02d}|"
            f"{int(a.get('hora_ide') or 0)}|{int(a.get('paride') or 0)}")


# ============================ dobles del pf ============================== #
OBRA_A = {"ide": 100, "codigo": "0101", "nombre": "Obra Ficticia Norte"}
OBRA_B = {"ide": 200, "codigo": "0202", "nombre": "Obra Ficticia Sur"}


def _accion(registro_id: int, accion: str = "escribir", **kw) -> dict:
    """Lo que publica `_respuesta_preflight` de una `AccionLinea`: su
    `asdict` (opcionales a `null`) más su `clave`."""
    base = {
        "registro_id": registro_id, "accion": accion, "ano": 2026, "mes": 10,
        "fecha_int": 20261031, "nombre": None, "motivo": None,
        "recurso_ide": None, "hora_ide": None, "hora_codigo": None,
        "can": None, "pre": None, "tot": None, "es_postventa": False,
        "destino": "obra", "paride": 0, "partida_cod": None,
        "partida_metodo": None, "partida_origen": None, "partida_res": None,
        "aviso": None, "hmores_ide": None, "linea_cero": None, "caa_ide": 0,
        "caa_cod": None, "caa_motivo": None, "caa_aviso": None,
        "caa_origen": None, "caa_nota": None, "tex_nuevo": None,
        "partida_no_valida": None, "delegado": False,
    }
    base.update(kw)
    return base | {"clave": kw.get("clave", _clave_conflicto(base))}


def _vinculado(registro_id: int, recurso_ide: int, accion: str = "escribir",
               **kw) -> dict:
    """`asdict(AccionVinculado)`."""
    base = {
        "registro_id": registro_id, "recurso_ide": recurso_ide,
        "accion": accion, "ano": 2026, "mes": 10, "fecha_int": 20261031,
        "tipo": None, "tipo_res": None, "cod": None, "nombre": None,
        "motivo": None, "hora_ide": None, "hora_codigo": None, "can": None,
        "pre": None, "tot": None, "destino": "obra", "paride": 0,
        "partida_cod": None, "partida_res": None, "partida_metodo": None,
        "partida_origen": None, "parte_cod": None, "aviso": None,
        "hmores_ide": None, "linea_cero": None, "caa_ide": 0,
        "caa_cod": None, "caa_motivo": None, "caa_aviso": None,
        "caa_origen": None, "caa_nota": None, "km": None, "precio_km": None,
        "reparto": None, "tex_nuevo": None, "partida_no_valida": None,
        "delegado": False,
    }
    base.update(kw)
    return base


def _linea_sigrid(ide: int, hora: str, can: float, fec: int) -> dict:
    """`asdict(LineaSigrid)`."""
    return {"ide": ide, "reside": 14, "fecha_int": fec, "horide": None,
            "hora_codigo": hora, "can": can, "tot": None, "synckey": None,
            "nuestra": False, "paride": 0, "hmoide": None, "parte_cod": None,
            "parte_est": None, "pre": None, "caaide": None, "tex": None,
            "enlazada": False, "obride": None, "ano": None, "mes": None}


def _conflicto(clave: str, recurso_ide: int, motivo: str = "pisado",
               **kw) -> dict:
    """Lo que publica `_conflicto` del transfer: el `asdict(Conflicto)`, sin
    `vinculado` si es `null` (el de un trabajador)."""
    base = {
        "clave": clave, "recurso_ide": recurso_ide, "nombre": None,
        "ano": 2026, "mes": 10, "parte_cod": None, "horide": None,
        "hora_codigo": None, "lineas": [], "contexto": [], "nuevas": [],
        "registros": [], "motivo": motivo, "suma_existente": 0.0,
        "suma_total": 0.0, "exceso": 0.0, "edita_ide": None,
        "a_cero_ides": [], "vinculado": None,
    }
    base.update(kw)
    if base["vinculado"] is None:
        del base["vinculado"]
    return base


def _asdict_incidencia(id_: int, rol: str, accion: str, fec: int,
                       **kw) -> dict:
    """`asdict(AccionIncidencia)`, lo que el transfer NO publica entero."""
    base = {
        "id": id_, "rol": rol, "accion": accion, "fecha_int": fec,
        "recurso_ide": None, "ano": 2026, "mes": 10, "hora_ide": None,
        "hora_codigo": None, "pre": 0.0, "paride": 0, "motivo": None,
        "parte_cod": None, "hmores_ide": None, "destino": "obra",
        "aviso": None, "caa_ide": 0, "caa_cod": None, "caa_motivo": None,
        "caa_aviso": None, "caa_origen": None, "caa_nota": None,
        "fec_antes": None, "hmoide": None, "synckey_leida": None,
        "can_leido": None, "ajena": False, "hmoide_destino": None,
        "obride": None, "cenide": None,
    }
    base.update(kw)
    return base


def _linea_inc(id_: int, rol: str, accion: str, fec: int, **kw) -> dict:
    """Lo que publica `_con_incidencias` de una `AccionIncidencia`: solo
    `CLAVES_INCIDENCIA`, más `fec_antes` si es `editar` y `ajena` si lo es.
    `recurso_ide` y `destino` NO llegan (aunque se pasen aquí)."""
    a = _asdict_incidencia(id_, rol, accion, fec, **kw)
    return ({k: a[k] for k in CLAVES_INCIDENCIA}
            | ({"fec_antes": a["fec_antes"]} if accion == "editar" else {})
            | ({"ajena": True} if a["ajena"] else {}))


def _parte(cod: str | None, **kw) -> dict:
    """`asdict(ParteDestino)` (lo que publica `partes` el transfer)."""
    base = {"ano": 2026, "mes": 10, "obra_cod": "0101", "existe": True,
            "ide": 3001, "cod": cod, "creado": False, "estado": 1,
            "complementario": False, "cerrados": [], "del_periodo": [],
            "aviso": None, "delegacion": False}
    base.update(kw)
    return base


def _racha(id_: int, **kw) -> dict:
    """`asdict(RachaResumen)`."""
    base = {"id": id_, "papel": "abre", "inicio_fec": None,
            "inicio_parte": None, "cierre": "cierra", "cierre_fec": None,
            "cierre_parte": None, "duena_id": id_, "avisos": []}
    base.update(kw)
    return base


def _asdict_cierre(recurso_ide: int, accion: str, fec: int, **kw) -> dict:
    """`asdict(CierreRacha)`, lo que el transfer NO publica entero."""
    base = {
        "recurso_ide": recurso_ide, "codigo": "CIV", "inicio_ide": 9001,
        "inicio_fec": 20260915, "inicio_parte": None, "accion": accion,
        "fecha_int": fec, "synckey": "porcentajes:cierre:9001",
        "incidencia_id": None, "motivo": "", "parte_cod": None,
        "hmoide": None, "obride": None, "cenide": None, "paride": None,
        "caaide": None, "hmores_ide": None, "hora_ide": None, "pre": 0.0,
        "requiere_confirmar": False, "clave": None,
    }
    base.update(kw)
    return base


def _cierre(recurso_ide: int, accion: str, fec: int, **kw) -> dict:
    """Lo que publica `_con_rachas` de un `CierreRacha`: sin
    `_CIERRE_PRIVADO`."""
    return {k: v for k, v in _asdict_cierre(recurso_ide, accion, fec,
                                            **kw).items()
            if k not in CIERRE_PRIVADO}


def _no_coincide(recurso_ide: int, lineas: list[dict], **kw) -> dict:
    """`asdict(NoCoincide)` (con `LineaVista`)."""
    base = {"tipo": "solo_sigrid", "recurso_ide": recurso_ide,
            "incidencia_id": None, "lineas": lineas,
            "motivo": "solo en Sigrid", "en_sigrid": []}
    base.update(kw)
    return base


def _sobrante(clave: str, recurso_ide: int, confirmable: bool = True,
              **kw) -> dict:
    """`asdict(Sobrante)`."""
    base = {
        "clave": clave, "hmores_ide": int(clave.split(":")[1]),
        "recurso_ide": recurso_ide, "vinculado": None, "obra_ide": 900,
        "obra_cod": "0909", "parte_cod": "PT/0001", "parte_est": 1,
        "hora": "HN", "paride": 0, "partida_cod": None, "can": 0.25,
        "synckey": None, "confirmable": confirmable, "motivo": None,
    }
    base.update(kw)
    return base


def _obra(obra: dict, **kw) -> dict:
    """Una obra del preflight de la api: `obra` más el `asdict(Preflight)`."""
    base = {"obra": obra, "ok": True, "error": None,
            "forzada_pruebas": False,
            "obra_destino": {"ide": obra["ide"], "codigo": obra["codigo"],
                             "nombre": obra["nombre"], "empresa": 1},
            "partes": [], "acciones": [], "conflictos": [], "incidencias": [],
            "rachas": [], "cierres_racha": [], "no_coincide": [],
            "vinculados": []}
    base.update(kw)
    return base


NOMBRES = {14: "ALFA PRUEBA UNO", 15: "BETA PRUEBA DOS"}
INC_V = Incidencia(obra_ide=100, codigo="CIV", dia_desde=3, dia_hasta=7,
                   id=501, letra="V", nombre="Vacaciones")
INCIDENCIAS = {501: (14, INC_V)}


def _envio(pf: dict, pisar=(), cero=()) -> list[FilaEnvio]:
    return filas_envio(pf, set(pisar), set(cero), NOMBRES, INCIDENCIAS)


def _inc(pf: dict, pisar=(), cero=()) -> list[FilaIncidencia]:
    return filas_incidencias(pf, set(pisar), set(cero), NOMBRES, INCIDENCIAS)


# ======================= «Se envía a registrar» ========================== #
def test_f088_r11_obra_con_error_una_fila_y_nada_mas():
    pf = {"obras": [_obra(OBRA_A, ok=False, error="obra no existe",
                          acciones=[_accion(1)])], "sobrantes": []}
    [fila] = _envio(pf)
    assert (fila.obra_cod, fila.obra_nombre) == ("0101", "Obra Ficticia Norte")
    assert fila.que_se_hara == "Error de la obra: no se registra"
    assert fila.aviso_motivo == "obra no existe"


def test_f088_r11_r16_una_fila_por_accion_con_sus_columnas():
    pf = {"obras": [_obra(OBRA_A, acciones=[
        _accion(1, nombre="ALFA PRUEBA UNO", recurso_ide=14, can=0.55,
                hora_codigo="HN", partida_cod="CI.1.20",
                partida_metodo="parte_anterior",
                partida_origen="parte P · 09/2026 · obra 0101",
                aviso="aviso de la caja"),
        _accion(2, "omitir", nombre="BETA PRUEBA DOS", recurso_ide=15,
                destino="postventa", can=0.3333, motivo="sin hora"),
        _accion(3, "ya_registrado", nombre="ALFA PRUEBA UNO", can=0.1),
        _accion(4, "rara", nombre="ALFA PRUEBA UNO"),
    ])]}
    filas = _envio(pf)
    assert [f.que_se_hara for f in filas] == [
        "Se escribe", "Se omite", "Ya registrada", "rara"]
    f = filas[0]
    assert f == FilaEnvio(
        obra_cod="0101", obra_nombre="Obra Ficticia Norte",
        trabajador="ALFA PRUEBA UNO", vinculado="", destino="Obra",
        que_se_hara="Se escribe", can=0.55, hora="HN", partida="CI.1.20",
        origen="parte anterior: parte P · 09/2026 · obra 0101", parte="",
        aviso_motivo="aviso de la caja", confirmacion="")
    assert filas[1].destino == "Postventa"
    assert filas[1].aviso_motivo == "sin hora"
    assert filas[1].can == 0.3333


def test_f088_r16_columnas_en_orden():
    assert COLUMNAS_ENVIO == [
        "Obra", "Nombre obra", "Trabajador", "Vinculado", "Destino",
        "Qué se hará", "%", "Cód. hora", "Partida", "Origen de la partida",
        "Parte", "Aviso / motivo", "Confirmación"]


def test_f088_r16_parte_de_las_acciones_desde_obra_partes():
    """Enmienda de R16 (2026-12-10): la `AccionLinea` no trae el parte; la
    columna «Parte» de las acciones de trabajador son los `cod` de
    `obra.partes`, sin repetir y unidos por « · ». Los vinculados, el suyo."""
    pf = {"obras": [_obra(OBRA_A, partes=[
        _parte("PT/0001"), _parte(None, existe=False),
        _parte("PV/0002", obra_cod="9101"), _parte("PT/0001", mes=9),
    ], acciones=[
        _accion(1, nombre="ALFA PRUEBA UNO"),
        _accion(2, "omitir", nombre="BETA PRUEBA DOS", motivo="sin hora"),
    ], vinculados=[
        _vinculado(1, 802, tipo="VEH", cod="V09", parte_cod="PT/7"),
    ]), _obra(OBRA_B, acciones=[_accion(3, nombre="ALFA PRUEBA UNO")])]}
    filas = _envio(pf)
    assert [(f.obra_cod, f.vinculado, f.parte) for f in filas] == [
        ("0101", "", "PT/0001 · PV/0002"),
        ("0101", "VEH V09", "PT/7"),
        ("0101", "", "PT/0001 · PV/0002"),
        ("0202", "", ""),
    ]


def test_f088_r12_vinculados_detras_de_su_accion():
    pf = {"obras": [_obra(OBRA_A, acciones=[
        _accion(1, nombre="ALFA PRUEBA UNO"),
        _accion(2, nombre="BETA PRUEBA DOS"),
    ], vinculados=[
        _vinculado(2, 801, "omitir", tipo="TEL", tipo_res="Teléfono",
                   cod="T01", nombre="BETA PRUEBA DOS", motivo="sin hora"),
        _vinculado(1, 802, tipo="VEH", cod="V09", nombre="ALFA PRUEBA UNO",
                   can=0.5, hora_codigo="VEH", parte_cod="PT/7"),
    ])]}
    filas = _envio(pf)
    assert [(f.trabajador, f.vinculado, f.que_se_hara) for f in filas] == [
        ("ALFA PRUEBA UNO", "", "Se escribe"),
        ("ALFA PRUEBA UNO", "VEH V09", "Se escribe"),
        ("BETA PRUEBA DOS", "", "Se escribe"),
        ("BETA PRUEBA DOS", "Teléfono T01", "Se omite"),
    ]
    assert filas[1].parte == "PT/7" and filas[1].can == 0.5
    assert filas[3].aviso_motivo == "sin hora"


def test_f088_r13_incidencias_agrupadas_por_id_y_cierres():
    pf = {"obras": [_obra(OBRA_A, incidencias=[
        _linea_inc(501, "ini", "escribir", 20261003, hora_codigo="V",
                   parte_cod="P"),
        _linea_inc(777, "ini", "omitir", 20261010, hora_codigo="CIE",
                   motivo="parte cerrado"),
        _linea_inc(501, "fin", "ya_registrado", 20261007, hora_codigo="CIZ"),
    ], cierres_racha=[
        _cierre(14, "escribir", 20260930, parte_cod="PT/9"),
        _cierre(15, "ya_registrado", 20260930),
        _cierre(14, "aviso", 20260930, motivo="no hay parte"),
    ])]}
    filas = _envio(pf)
    assert [f.que_se_hara for f in filas] == [
        "inicio V 03/10: se escribe en el parte P · fin CIZ 07/10: ya registrada",
        "inicio CIE 10/10: no se escribe: parte cerrado",
        "se cierra el 30/09 en el parte PT/9",
        "ya cerrada el 30/09",
        "no se cierra: no hay parte",
    ]
    assert filas[0].trabajador == "ALFA PRUEBA UNO"
    assert filas[0].aviso_motivo == "V Vacaciones del 3 al 7"
    assert filas[0].hora == "CIV"
    assert filas[0].obra_cod == "0101"
    # Sin la incidencia en el mes: «incidencia N», y Trabajador vacío: el
    # transfer no publica el `recurso_ide` de las líneas `CI*` (R16).
    assert filas[1].aviso_motivo == "incidencia 777"
    assert filas[1].trabajador == ""
    assert filas[1].hora == "CIE"
    # Destino vacío en las `CI*`: tampoco publica su `destino` (R16).
    assert [f.destino for f in filas[:2]] == ["", ""]
    assert (filas[2].trabajador, filas[2].hora, filas[2].parte) == (
        "ALFA PRUEBA UNO", "CIV", "PT/9")
    assert filas[2].aviso_motivo == "racha iniciada el 15/09"


def test_f088_r20_los_dobles_tienen_la_forma_que_publica_el_transfer():
    """R20 y CONVENTIONS («Tests»): los dobles salen de los dataclasses del
    transfer (sus campos, leídos del código) y de lo que filtra su
    adaptador. Si el transfer cambia la forma, este test lo dice."""
    assert list(_asdict_incidencia(1, "ini", "escribir", 20261001)) == (
        _campos_transfer(_MODELOS, "AccionIncidencia"))
    assert list(_asdict_cierre(14, "escribir", 20260930)) == _campos_transfer(
        "application/services/rachas.py", "CierreRacha")
    assert list(_accion(1)) == (_campos_transfer(_MODELOS, "AccionLinea")
                                + ["clave"])
    assert list(_vinculado(1, 2)) == _campos_transfer(_MODELOS,
                                                      "AccionVinculado")
    assert list(_conflicto("k", 14, vinculado={"tipo": "VEH"})) == (
        _campos_transfer(_MODELOS, "Conflicto"))
    assert "vinculado" not in _conflicto("k", 14)
    assert list(_parte("P")) == _campos_transfer(_MODELOS, "ParteDestino")
    # Lo que filtra el adaptador: ni `recurso_ide` ni `destino` en las `CI*`.
    assert set(CLAVES_INCIDENCIA) >= {"id", "rol", "accion", "hora_codigo"}
    assert not {"recurso_ide", "destino"} & set(CLAVES_INCIDENCIA)
    assert list(_linea_inc(1, "ini", "escribir", 20261001, recurso_ide=14)) \
        == list(CLAVES_INCIDENCIA)
    assert set(_linea_inc(1, "ini", "editar", 20261001, ajena=True)) == (
        set(CLAVES_INCIDENCIA) | {"fec_antes", "ajena"})
    cierre = _cierre(14, "escribir", 20260930, clave="cierre:9001")
    assert not set(cierre) & set(CIERRE_PRIVADO)
    assert {"recurso_ide", "codigo", "clave", "requiere_confirmar"} <= set(
        cierre)
    assert _accion(1, recurso_ide=14, hora_ide=7)["clave"] == "14|202610|7|0"


def test_f088_r13_texto_de_cada_accion_de_linea_de_incidencia():
    pf = {"obras": [_obra(OBRA_A, incidencias=[
        _linea_inc(501, "ini", "editar", 20261004, fec_antes=20261003,
                   hora_codigo="V", parte_cod="P"),
        _linea_inc(501, "devolver", "continua", 20261005),
        _linea_inc(501, "fin", "abierta", 20261031),
    ])]}
    [fila] = _envio(pf)
    assert fila.que_se_hara == (
        "inicio V 04/10: se cambia del 3 al 4 en el parte P · "
        "se devuelve 05/10: continúa la racha (sin línea) · "
        "fin 31/10: queda abierta (sin CIZ este mes)")


def test_f088_r13_cierre_pendiente():
    pf = {"obras": [_obra(OBRA_A, cierres_racha=[
        _cierre(14, "pendiente", 20260930)])]}
    [fila] = _envio(pf)
    assert fila.que_se_hara == "pendiente de confirmar: no se ha escrito"


def test_f088_r14_sobrantes_al_final():
    pf = {"obras": [_obra(OBRA_A, acciones=[_accion(1, nombre="X")])],
          "sobrantes": [
              _sobrante("cero:11", 14, partida_cod="CI.9"),
              _sobrante("cero:12", 15),
              _sobrante("cero:13", 14, confirmable=False,
                        motivo="parte de otro sistema"),
              _sobrante("cero:14", 802, vinculado={
                  "tipo": "VEH", "cod": "V09", "titular_ide": 15}),
          ]}
    filas = _envio(pf, cero=["cero:11", "cero:14"])
    assert [f.que_se_hara for f in filas] == [
        "Se escribe", "Se pone a 0", "No se toca", "No se puede poner a 0",
        "Se pone a 0"]
    s = filas[1]
    assert (s.obra_cod, s.trabajador, s.hora, s.partida, s.parte, s.can) == (
        "0909", "ALFA PRUEBA UNO", "HN", "CI.9", "PT/0001", 0.25)
    assert filas[2].partida == "sin partida"
    assert filas[3].aviso_motivo == "parte de otro sistema"
    assert (filas[4].trabajador, filas[4].vinculado) == (
        "BETA PRUEBA DOS", "VEH V09")
    assert all(f.confirmacion == "" for f in filas)


def test_f088_r14_sobrante_sin_obra_cod_usa_el_ide():
    pf = {"obras": [], "sobrantes": [_sobrante("cero:11", 14, obra_cod=None)]}
    [fila] = _envio(pf)
    assert fila.obra_cod == "900"


def test_f088_r15_confirmacion_de_trabajador_y_de_vinculado():
    pf = {"obras": [_obra(OBRA_A, acciones=[
        _accion(1, nombre="ALFA PRUEBA UNO", recurso_ide=14),
        _accion(2, nombre="BETA PRUEBA DOS", recurso_ide=15),
        _accion(3, nombre="BETA PRUEBA DOS", recurso_ide=15),
    ], vinculados=[
        _vinculado(1, 802, tipo="VEH", cod="V09", nombre="ALFA PRUEBA UNO"),
        _vinculado(1, 803, tipo="TEL", cod="T01", nombre="ALFA PRUEBA UNO"),
    ], conflictos=[
        _conflicto("14|HN|P", 14, registros=[1]),
        _conflicto("sobrecarga:14", 14, "sobrecarga", registros=[1]),
        _conflicto("sin_partida:2", 15, "sin_partida", registros=[2]),
        _conflicto("802|VEH|P", 802, registros=[1],
                   vinculado={"tipo": "VEH", "cod": "V09"}),
    ])]}
    filas = _envio(pf, pisar=["14|HN|P", "802|VEH|P"])
    assert [(f.vinculado, f.confirmacion) for f in filas] == [
        ("", "Pisar: confirmada · Sobrecarga: sin confirmar"),
        ("VEH V09", "Pisar: confirmada"),
        ("TEL T01", ""),
        ("", "Sin partida: sin confirmar"),
        ("", ""),
    ]


def test_f088_r15_confirmacion_de_un_cierre():
    pf = {"obras": [_obra(OBRA_A, cierres_racha=[
        _cierre(14, "escribir", 20260930, requiere_confirmar=True,
                clave="cierre:9001"),
        _cierre(15, "escribir", 20260930, requiere_confirmar=True,
                clave="cierre:9002"),
        _cierre(15, "escribir", 20260930),
    ])]}
    filas = _envio(pf, pisar=["cierre:9001"])
    assert [f.confirmacion for f in filas] == [
        "Cierre: confirmada", "Cierre: sin confirmar", ""]


def test_f088_r19_nombres_por_recurso_y_desconocidos():
    pf = {"obras": [_obra(OBRA_A, cierres_racha=[
        _cierre(99, "escribir", 20260930)])],
          "sobrantes": [_sobrante("cero:11", 98)]}
    filas = _envio(pf)
    assert [f.trabajador for f in filas] == ["recurso 99", "recurso 98"]


def test_f088_r19_accion_sin_nombre_usa_el_del_mes():
    pf = {"obras": [_obra(OBRA_A, acciones=[_accion(1, recurso_ide=15)])]}
    [fila] = _envio(pf)
    assert fila.trabajador == "BETA PRUEBA DOS"


def test_f088_r20_elementos_incompletos_no_rompen():
    pf = {"obras": [
        {"obra": None, "ok": True, "acciones": [{"accion": "escribir"}],
         "vinculados": [{}], "conflictos": [{"registros": None}],
         "incidencias": [{"id": None}], "cierres_racha": [{}]},
        {"ok": False},
    ], "sobrantes": [{}]}
    filas = _envio(pf)
    assert filas[0] == FilaEnvio("", "", "", "", "", "Se escribe", None,
                                 "", "", "", "", "", "")
    assert any(f.que_se_hara == "Error de la obra: no se registra"
               for f in filas)
    # La sobrante vacía: «No se puede poner a 0» y celdas vacías.
    assert filas[-1].que_se_hara == "No se puede poner a 0"
    assert filas[-1].obra_cod == "" and filas[-1].trabajador == ""


def test_f088_r20_el_pf_no_cambia():
    pf = {"obras": [_obra(OBRA_A, acciones=[_accion(1)])], "sobrantes": []}
    antes = copy.deepcopy(pf)
    _envio(pf)
    _inc(pf)
    assert pf == antes


def test_f088_r20_can_que_no_es_un_numero_queda_vacio():
    pf = {"obras": [_obra(OBRA_A, acciones=[
        _accion(1, can=1), _accion(2, can=True), _accion(3, can="0.5")])]}
    assert [f.can for f in _envio(pf)] == [1.0, None, None]


# ============================ «Incidencias» =============================== #
def _tipos(filas: list[FilaIncidencia]) -> list[str]:
    return [f.tipo for f in filas]


def test_f088_r17_a_obra_con_error():
    pf = {"obras": [_obra(OBRA_A, ok=False, error="obra no existe")]}
    [f] = _inc(pf)
    assert (f.obra_cod, f.tipo, f.motivo) == (
        "0101", "Error de la obra", "obra no existe")


def test_f088_r17_b_c_acciones_omitida_y_con_aviso():
    pf = {"obras": [_obra(OBRA_A, acciones=[
        _accion(1, "omitir", nombre="ALFA PRUEBA UNO", can=0.4,
                hora_codigo="HN", motivo="la partida no vale",
                partida_cod="CI.1", partida_no_valida="CI.9"),
        _accion(2, "omitir", nombre="BETA PRUEBA DOS", partida_cod="CI.2",
                motivo="sin hora"),
        _accion(3, "escribir", nombre="ALFA PRUEBA UNO", aviso="sin partida",
                destino="postventa"),
        _accion(4, "escribir", nombre="ALFA PRUEBA UNO"),
        _accion(5, "ya_registrado", nombre="ALFA PRUEBA UNO", aviso="x"),
    ])]}
    filas = _inc(pf)
    assert _tipos(filas) == ["Omitida", "Omitida", "Aviso"]
    assert filas[0] == FilaIncidencia(
        "0101", "Obra Ficticia Norte", "ALFA PRUEBA UNO", "", "Obra",
        "Omitida", 0.4, "HN", "CI.9", "", "la partida no vale", "")
    assert filas[1].partida == "CI.2"
    assert (filas[2].destino, filas[2].motivo) == ("Postventa", "sin partida")


def test_f088_r17_d_vinculados():
    pf = {"obras": [_obra(OBRA_A, acciones=[_accion(1, nombre="ALFA")],
                          vinculados=[
        _vinculado(1, 802, "omitir", tipo="VEH", cod="V09", nombre="ALFA",
                   motivo="sin hora", partida_no_valida="CI.8"),
        _vinculado(1, 803, "escribir", tipo="TEL", cod="T01", nombre="ALFA",
                   aviso="sin cuenta"),
        _vinculado(1, 804, "escribir", tipo="TEL", cod="T02", nombre="ALFA"),
    ])]}
    filas = _inc(pf)
    assert [(f.vinculado, f.tipo, f.motivo, f.partida) for f in filas] == [
        ("VEH V09", "Omitida", "sin hora", "CI.8"),
        ("TEL T01", "Aviso", "sin cuenta", ""),
    ]


def test_f088_r18_parte_de_las_acciones_desde_obra_partes():
    """Enmienda de R16 en R18 (humano, 2026-12-10, «Sí, también ahí»): la
    «Parte» de una «Omitida» o un «Aviso» de trabajador son los `cod` de
    `obra.partes`, sin repetir, unidos por « · »; la de un vinculado, la
    suya."""
    pf = {"obras": [_obra(OBRA_A, partes=[
        _parte("PT/0001"), _parte(None, existe=False),
        _parte("PV/0002", obra_cod="9101"), _parte("PT/0001", mes=9),
    ], acciones=[
        _accion(1, "omitir", nombre="ALFA PRUEBA UNO", motivo="sin hora"),
        _accion(2, "escribir", nombre="BETA PRUEBA DOS", aviso="sin partida"),
    ], vinculados=[
        _vinculado(1, 802, "omitir", tipo="VEH", cod="V09", nombre="ALFA",
                   motivo="sin hora", parte_cod="PT/7"),
    ]), _obra(OBRA_B, acciones=[
        _accion(3, "omitir", nombre="ALFA PRUEBA UNO", motivo="sin hora")])]}
    filas = _inc(pf)
    assert [(f.obra_cod, f.tipo, f.vinculado, f.parte) for f in filas] == [
        ("0101", "Omitida", "", "PT/0001 · PV/0002"),
        ("0101", "Aviso", "", "PT/0001 · PV/0002"),
        ("0101", "Omitida", "VEH V09", "PT/7"),
        ("0202", "Omitida", "", ""),
    ]


def test_f088_r17_e_conflictos_por_motivo():
    pf = {"obras": [_obra(OBRA_A, conflictos=[
        _conflicto("sin_partida:1", 14, "sin_partida", nombre="ALFA",
                   hora_codigo="HN", parte_cod="P1",
                   nuevas=[{"can": 0.25}]),
        _conflicto("sobrecarga:14", 14, "sobrecarga", nombre="ALFA",
                   nuevas=[{"can": 0.3}, {"can": 0.25}],
                   contexto=[_linea_sigrid(5, "HN", 0.6, 20261031)],
                   suma_existente=0.6, suma_total=1.15, exceso=0.15),
        _conflicto("14|HN|P", 14, "pisado", nombre="ALFA",
                   lineas=[_linea_sigrid(7, "HN", 0.5, 20261031),
                           _linea_sigrid(9, "HN", 0.2, 20261015)],
                   a_cero_ides=[9]),
        _conflicto("x:1", 14, None, nombre="ALFA",
                   lineas=[_linea_sigrid(3, "HN", 1, 20261031)], edita_ide=3,
                   vinculado={"tipo": "VEH", "cod": "V09"}),
        _conflicto("y:1", 14, "nuevo_motivo", nombre="ALFA"),
    ])]}
    filas = _inc(pf, pisar=["sobrecarga:14", "x:1"])
    assert _tipos(filas) == [
        "Sin partida", "Sobrecarga", "Pisar", "Pisar", "Confirmar"]
    assert [f.confirmada for f in filas] == ["No", "Sí", "No", "Sí", "No"]
    assert filas[0].motivo == "se escribiría sin partida de imputación"
    assert (filas[0].can, filas[0].hora, filas[0].parte) == (0.25, "HN", "P1")
    assert filas[1].can == 0.55
    assert filas[1].motivo == (
        "ya tiene 60 % (HN 60 %), se añade 55 % y sumaría 115 %, 15 % por "
        "encima de la jornada")
    assert filas[2].motivo == (
        "se edita la línea 7 (HN 50 %, fec 20261031); quedan a 0: línea 9 "
        "(HN 20 %, fec 20261015)")
    assert filas[3].motivo == "se edita la línea 3 (HN 100 %, fec 20261031)"
    assert filas[3].vinculado == "VEH V09"
    assert filas[4].motivo == "nuevo_motivo"


def test_f088_r17_e_pisado_sin_lineas_y_porcentaje_con_decimales():
    pf = {"obras": [_obra(OBRA_A, conflictos=[
        _conflicto("a", 14, "pisado"),
        _conflicto("b", 14, "sobrecarga", nuevas=[{"can": 0.3333}],
                   suma_existente=0.7, suma_total=1.0333, exceso=0.0333),
    ])]}
    filas = _inc(pf)
    assert filas[0].motivo == "se edita una línea ya registrada"
    assert filas[0].can is None
    assert filas[1].motivo == (
        "ya tiene 70 %, se añade 33,33 % y sumaría 103,33 %, 3,33 % por "
        "encima de la jornada")


def test_f088_r17_e_porcentaje_que_redondea_a_entero():
    """Mutación (superviviente 2): el porcentaje se redondea a dos decimales
    antes de decidir si es entero; 0,55004 es «55 %», no «55, %»."""
    pf = {"obras": [_obra(OBRA_A, conflictos=[
        _conflicto("b", 14, "sobrecarga", nuevas=[{"can": 0.45}],
                   suma_existente=0.55004, suma_total=1.00004, exceso=0),
    ])]}
    assert _inc(pf)[0].motivo.startswith("ya tiene 55 %, se añade 45 %")


def test_f088_r17_f_incidencia_con_alguna_linea_omitida():
    pf = {"obras": [_obra(OBRA_A, incidencias=[
        _linea_inc(501, "ini", "omitir", 20261003, motivo="parte cerrado"),
        _linea_inc(501, "fin", "omitir", 20261007, motivo="parte cerrado"),
        _linea_inc(502, "ini", "escribir", 20261010),
        _linea_inc(503, "ini", "continua", 20261001),
        _linea_inc(503, "fin", "abierta", 20261031),
        _linea_inc(778, "ini", "omitir", 20261012, hora_codigo="CIE",
                   recurso_ide=15, motivo="sin parte"),
    ])]}
    f, ajena = _inc(pf)
    assert (f.tipo, f.trabajador, f.hora, f.destino) == (
        "Incidencia no se escribe", "ALFA PRUEBA UNO", "CIV", "")
    # Ajena al mes: Trabajador y Destino vacíos (el transfer no los publica).
    assert (ajena.trabajador, ajena.destino, ajena.hora) == ("", "", "CIE")
    assert ajena.motivo == (
        "incidencia 778: inicio CIE 12/10: no se escribe: sin parte")
    assert f.motivo == (
        "V Vacaciones del 3 al 7: inicio 03/10: no se escribe: parte cerrado"
        " · fin 07/10: no se escribe: parte cerrado")


def test_f088_r17_g_cierres():
    pf = {"obras": [_obra(OBRA_A, cierres_racha=[
        _cierre(14, "escribir", 20260930, requiere_confirmar=True,
                clave="cierre:1"),
        _cierre(15, "escribir", 20260930, requiere_confirmar=True,
                clave="cierre:2"),
        _cierre(14, "aviso", 20260930, motivo="no hay parte"),
        _cierre(14, "escribir", 20260930),
        _cierre(14, "ya_registrado", 20260930),
        _cierre(14, "pendiente", 20260930),
    ])]}
    filas = _inc(pf, pisar=["cierre:2"])
    assert _tipos(filas) == ["Cierre de racha por confirmar",
                             "Cierre de racha por confirmar",
                             "Cierre de racha no se hace"]
    assert [f.confirmada for f in filas] == ["No", "Sí", ""]
    assert (filas[0].trabajador, filas[0].hora) == ("ALFA PRUEBA UNO", "CIV")
    assert filas[0].motivo == "se cierra el 30/09"
    assert filas[2].motivo == "no se cierra: no hay parte"


def test_f088_r17_h_avisos_de_racha():
    pf = {"obras": [_obra(OBRA_A, rachas=[
        _racha(501, avisos=["uno", "dos"]), _racha(777),
        _racha(778, avisos=["tres"])])]}
    filas = _inc(pf)
    assert [(f.tipo, f.trabajador, f.motivo, f.hora) for f in filas] == [
        ("Aviso de racha", "ALFA PRUEBA UNO", "V Vacaciones del 3 al 7: uno",
         "CIV"),
        ("Aviso de racha", "ALFA PRUEBA UNO", "V Vacaciones del 3 al 7: dos",
         "CIV"),
        ("Aviso de racha", "", "incidencia 778: tres", ""),
    ]


def test_f088_r17_i_j_no_coincide_y_sobrantes_al_final_y_el_orden():
    vista = {"ide": 31, "codigo": "CIV", "fecha_int": 20261003,
             "parte_cod": "P9"}
    pf = {"obras": [
        _obra(OBRA_A, acciones=[_accion(1, "omitir", nombre="A")],
              no_coincide=[_no_coincide(14, [vista, {**vista, "ide": 32,
                                                     "parte_cod": None}]),
                           _no_coincide(15, [])]),
        _obra(OBRA_B, acciones=[_accion(2, "omitir", nombre="B")]),
    ], "sobrantes": [
        _sobrante("cero:11", 14),
        _sobrante("cero:12", 15, confirmable=False, motivo="otro sistema"),
    ]}
    filas = _inc(pf, cero=["cero:11"])
    assert [(f.obra_cod, f.tipo) for f in filas] == [
        ("0101", "Omitida"), ("0202", "Omitida"),
        ("0101", "No coincide con Sigrid"),
        ("0909", "Sobrante en Sigrid"), ("0909", "Sobrante en Sigrid")]
    nc = filas[2]
    assert nc.trabajador == "ALFA PRUEBA UNO"
    assert nc.motivo == ("solo en Sigrid: CIV 03/10 · parte P9 · línea 31; "
                         "CIV 03/10 · línea 32")
    assert [f.confirmada for f in filas[3:]] == ["Sí", "No"]
    assert (filas[3].can, filas[3].hora, filas[3].parte, filas[3].partida) == (
        0.25, "HN", "PT/0001", "sin partida")
    assert filas[4].motivo == "otro sistema"


def test_f088_r18_columnas_en_orden():
    assert COLUMNAS_INCIDENCIAS == [
        "Obra", "Nombre obra", "Trabajador", "Vinculado", "Destino", "Tipo",
        "%", "Cód. hora", "Partida", "Parte", "Motivo", "Confirmada"]


def test_f088_r18_confirmada_vacia_salvo_conflictos_cierres_y_sobrantes():
    pf = {"obras": [_obra(OBRA_A, acciones=[
        _accion(1, "omitir", nombre="A", motivo="m")])]}
    [f] = _inc(pf, pisar=["1"], cero=["1"])
    assert f.confirmada == ""


def test_f088_r17_nada_que_avisar():
    pf = {"obras": [_obra(OBRA_A, acciones=[_accion(1, nombre="A")],
                          incidencias=[_linea_inc(501, "ini", "escribir",
                                                  20261003)],
                          cierres_racha=[_cierre(14, "ya_registrado",
                                                 20260930)],
                          rachas=[_racha(501)])],
          "sobrantes": []}
    assert _inc(pf) == []


def test_f088_r20_incidencias_con_elementos_incompletos():
    pf = {"obras": [
        {"ok": True, "acciones": [{"accion": "omitir"}],
         "vinculados": [{"accion": "omitir"}],
         "conflictos": [{}], "incidencias": [{"accion": "omitir"}],
         "cierres_racha": [{"accion": "otro"}], "rachas": [{"avisos": ["a"]}],
         "no_coincide": [{"lineas": [{}]}]},
        {"ok": False}], "sobrantes": [{}]}
    filas = _inc(pf)
    assert _tipos(filas) == [
        "Omitida", "Omitida", "Pisar", "Incidencia no se escribe",
        "Cierre de racha no se hace", "Aviso de racha", "Error de la obra",
        "No coincide con Sigrid", "Sobrante en Sigrid"]
    assert filas[0].obra_cod == "" and filas[0].trabajador == ""


# ================================ libro ================================== #
MOMENTO = datetime(2026, 12, 10, 9, 5, 7, tzinfo=ZoneInfo("Europe/Madrid"))


def _libro(envio=(), incidencias=(), pruebas=False):
    from infrastructure.excel.envio_registro import OpenpyxlRegistroExporter
    contenido = OpenpyxlRegistroExporter().exportar(
        Periodo(2026, 10), MOMENTO, pruebas, list(envio), list(incidencias))
    return load_workbook(io.BytesIO(contenido))


def _fila_envio(can, motivo="m") -> FilaEnvio:
    return FilaEnvio("0101", "Obra Ficticia Norte", "ALFA", "", "Obra",
                     "Se escribe", can, "HN", "CI.1", "origen", "P1", motivo,
                     "")


def _fila_inc(can, motivo="m") -> FilaIncidencia:
    return FilaIncidencia("0101", "Obra Ficticia Norte", "ALFA", "", "Obra",
                          "Omitida", can, "HN", "CI.1", "P1", motivo, "No")


def test_f088_r21_dos_hojas_en_orden_con_titulo_y_cabecera():
    libro = _libro([_fila_envio(0.5)], [_fila_inc(0.5)])
    assert libro.sheetnames == ["Incidencias", "Se envía a registrar"]
    inc, env = libro["Incidencias"], libro["Se envía a registrar"]
    cola = ("Octubre 2026 · enviado a registrar el 10/12/2026 a las 09:05 "
            "(hora de Madrid): lo pedido, no el resultado en Sigrid")
    assert inc["A1"].value == f"INCIDENCIAS · {cola}"
    assert env["A1"].value == f"SE ENVÍA A REGISTRAR · {cola}"
    assert [c.value for c in inc[2]] == COLUMNAS_INCIDENCIAS
    assert [c.value for c in env[2]] == COLUMNAS_ENVIO
    assert inc["A2"].font.bold and inc["A2"].fill.fgColor.rgb.endswith("1F3864")
    assert [c.value for c in env[3]] == [
        "0101", "Obra Ficticia Norte", "ALFA", None, "Obra", "Se escribe",
        0.5, "HN", "CI.1", "origen", "P1", "m", None]
    assert [c.value for c in inc[3]] == [
        "0101", "Obra Ficticia Norte", "ALFA", None, "Obra", "Omitida", 0.5,
        "HN", "CI.1", "P1", "m", "No"]


def test_f088_r21_modo_pruebas_en_el_titulo():
    libro = _libro(pruebas=True)
    for hoja in libro.worksheets:
        assert hoja["A1"].value.endswith(
            "lo pedido, no el resultado en Sigrid · MODO PRUEBAS")


def test_f088_r22_porcentaje_formato_y_ajuste():
    libro = _libro([_fila_envio(0.55), _fila_envio(0.3333),
                    _fila_envio(None)], [_fila_inc(1), _fila_inc(0.125)])
    env, inc = libro["Se envía a registrar"], libro["Incidencias"]
    assert (env["G3"].value, env["G3"].number_format) == (0.55, "0%")
    assert (env["G4"].value, env["G4"].number_format) == (0.3333, "0.00%")
    assert env["G5"].value is None
    assert (inc["G3"].value, inc["G3"].number_format) == (1.0, "0%")
    assert inc["G4"].number_format == "0.00%"
    assert env["L3"].alignment.wrap_text and env["F3"].alignment.wrap_text
    assert inc["K3"].alignment.wrap_text


def test_f088_r22_autofiltro_paneles_y_hoja_vacia():
    libro = _libro([_fila_envio(0.5), _fila_envio(0.5)], [])
    env, inc = libro["Se envía a registrar"], libro["Incidencias"]
    assert env.auto_filter.ref == "A2:M4"
    assert env.freeze_panes == "A3" and inc.freeze_panes == "A3"
    assert inc["A3"].value == "Sin incidencias"
    assert inc.auto_filter.ref == "A2:L2"
    assert env.page_setup.orientation == "landscape"
    vacio = _libro()
    assert vacio["Se envía a registrar"]["A3"].value == "Nada que registrar"


# ================================ ruta =================================== #
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


class _Registro:
    """El registro de Sigrid: anota cualquier llamada (no debe haber)."""

    def __init__(self) -> None:
        self.llamadas: list[str] = []

    def preflight(self, *a, **kw) -> dict:
        self.llamadas.append("preflight")
        return {}

    def ejecutar(self, *a, **kw) -> dict:
        self.llamadas.append("ejecutar")
        return {}


class _UowFalsa:
    """Solo lo que el caso lee; anota aperturas y `commit`."""

    def __init__(self, periodo: bool = True) -> None:
        self.aperturas = 0
        self.commits = 0
        periodo_ = (7, Periodo(2026, 10)) if periodo else None
        self.periodos = SimpleNamespace(obtener=lambda a, m: periodo_)
        self.trabajadores = SimpleNamespace(
            listar_para_periodo=lambda pid: [
                Trabajador(14, "C14", "ALFA PRUEBA UNO", None, None)])
        self.incidencias = SimpleNamespace(
            de_periodo=lambda pid: {14: [INC_V]})

    def __enter__(self):
        self.aperturas += 1
        return self

    def __exit__(self, *exc) -> None:
        return None

    def commit(self) -> None:
        self.commits += 1

    def rollback(self) -> None:
        return None


@pytest.fixture
def ruta(monkeypatch):
    """(cliente, contenedor falso) con EMPRESA_IMPUTACION = 1 y el reloj
    fijo en `MOMENTO`."""
    from infrastructure.excel.envio_registro import OpenpyxlRegistroExporter
    from interface_adapters.api import routes
    monkeypatch.delenv("EMPRESA_IMPUTACION", raising=False)
    monkeypatch.setattr(routes, "_ahora_madrid", lambda: MOMENTO)
    settings = Settings(_env_file=None)
    uow = _UowFalsa()
    contenedor = SimpleNamespace(
        settings=settings, uow=lambda: uow, registro_sigrid=_Registro(),
        exporter_registro=OpenpyxlRegistroExporter(), uow_falsa=uow)
    app = build_app(settings)
    app.dependency_overrides[obtener_contenedor] = lambda: contenedor
    return TestClient(app), contenedor


URL = "/api/v1/periodos/2026/10/registro/enviado.xlsx"
CUERPO = {"preflight": {"obras": [_obra(OBRA_A, acciones=[
    _accion(1, "omitir", nombre="ALFA PRUEBA UNO", motivo="sin hora")],
    incidencias=[_linea_inc(501, "ini", "escribir", 20261003)])],
    "sobrantes": []}, "pisar_claves": [], "cero_claves": []}


def _sin_tocar_nada(contenedor) -> None:
    assert contenedor.registro_sigrid.llamadas == []
    assert contenedor.uow_falsa.commits == 0


@pytest.mark.parametrize("query, empresa", [("", 1), ("?empresa=28", 28)])
def test_f088_r8_responde_el_libro_con_su_nombre(ruta, query, empresa):
    cliente, contenedor = ruta
    r = cliente.post(URL + query, json=CUERPO)
    assert r.status_code == 200, r.text
    assert r.headers["content-type"] == XLSX
    assert r.headers["content-disposition"] == (
        f'attachment; filename="registro_sigrid_202610_emp{empresa}_'
        '20261210-090507.xlsx"')
    libro = load_workbook(io.BytesIO(r.content))
    inc = libro["Incidencias"]
    assert inc["F3"].value == "Omitida" and inc["C3"].value == "ALFA PRUEBA UNO"
    env = libro["Se envía a registrar"]
    # R19: la incidencia del mes, con su nombre, leída de la uow.
    assert env["C4"].value == "ALFA PRUEBA UNO"
    assert env["L4"].value == "V Vacaciones del 3 al 7"
    _sin_tocar_nada(contenedor)


def test_f088_r8_modo_pruebas_en_el_libro(ruta):
    cliente, _ = ruta
    cuerpo = copy.deepcopy(CUERPO)
    cuerpo["preflight"]["obras"][0]["forzada_pruebas"] = True
    r = cliente.post(URL, json=cuerpo)
    libro = load_workbook(io.BytesIO(r.content))
    assert libro["Incidencias"]["A1"].value.endswith("· MODO PRUEBAS")


def test_f088_r8_hora_de_madrid():
    from interface_adapters.api.routes import _ahora_madrid
    ahora = _ahora_madrid()
    assert ahora.tzinfo is not None
    assert str(ahora.tzinfo) == "Europe/Madrid"


def test_f088_r8_plantilla_del_nombre_en_config():
    from config.settings import cargar_config
    assert cargar_config()["export"]["nombre_fichero_registro"] == (
        "registro_sigrid_{anio}{mes:02d}_emp{empresa}_{momento}.xlsx")


@pytest.mark.parametrize("cuerpo", [
    [], "texto", None, {}, {"preflight": None}, {"preflight": []},
    {"preflight": {"obras": {}}}, {"preflight": {"obras": [1]}},
    {"preflight": {"obras": [{"obra": "x"}]}},
    {"preflight": {"obras": [{"acciones": [1]}]}},
    {"preflight": {"obras": [{"conflictos": {}}]}},
    {"preflight": {"obras": [{"cierres_racha": ["x"]}]}},
    {"preflight": {"sobrantes": [1]}},
    {"preflight": {"sobrantes": {}}},
    {"preflight": {}, "pisar_claves": "a"},
    {"preflight": {}, "pisar_claves": [1]},
    {"preflight": {}, "cero_claves": [None]},
])
def test_f088_r10_cuerpo_malo_422_sin_abrir_la_uow(ruta, cuerpo):
    cliente, contenedor = ruta
    r = cliente.post(URL, json=cuerpo)
    assert r.status_code == 422, r.text
    assert "error" in r.json()
    assert contenedor.uow_falsa.aperturas == 0
    _sin_tocar_nada(contenedor)


@pytest.mark.parametrize("obra", [
    {"ok": True, "conflictos": [{"registros": 5}], "acciones": [
        {"registro_id": 1}]},
    {"ok": True, "incidencias": [{"id": [1]}]},
    {"ok": True, "rachas": [{"avisos": 3}]},
    {"ok": True, "cierres_racha": [{"accion": "escribir",
                                    "requiere_confirmar": True,
                                    "clave": ["x"]}]},
    {"ok": True, "acciones": [{"recurso_ide": {"a": 1}}]},
    {"ok": True, "conflictos": [{"motivo": "pisado", "a_cero_ides": 7,
                                 "lineas": [{"ide": 1}]}]},
])
def test_f088_r10_tipos_raros_dentro_de_un_elemento_422(ruta, obra):
    """Observación 3 de la review 1: un tipo raro dentro de un elemento
    válido es un cuerpo malo (422 con `error`, sin abrir la `uow`), no un
    500."""
    cliente, contenedor = ruta
    r = cliente.post(URL, json={"preflight": {"obras": [obra]}})
    assert r.status_code == 422, r.text
    assert "error" in r.json()
    assert contenedor.uow_falsa.aperturas == 0
    _sin_tocar_nada(contenedor)


def test_f088_r10_claves_desconocidas_y_nulas_valen(ruta):
    cliente, contenedor = ruta
    r = cliente.post(URL, json={
        "preflight": {"obras": None, "sobrantes": None, "otra": 1,
                      "partidas_obra": [1]},
        "pisar_claves": None, "extra": True})
    assert r.status_code == 200, r.text
    libro = load_workbook(io.BytesIO(r.content))
    assert libro["Incidencias"]["A3"].value == "Sin incidencias"
    _sin_tocar_nada(contenedor)


def test_f088_r10_preflight_vacio_vale(ruta):
    """Mutación (superviviente 1): un `preflight` `{}` no es uno que falta:
    sin obras ni sobrantes, el libro sale vacío (200), no 422."""
    cliente, contenedor = ruta
    r = cliente.post(URL, json={"preflight": {}})
    assert r.status_code == 200, r.text
    libro = load_workbook(io.BytesIO(r.content))
    assert libro["Incidencias"]["A3"].value == "Sin incidencias"
    _sin_tocar_nada(contenedor)


def test_f088_r10_periodo_inexistente_404(ruta):
    cliente, contenedor = ruta
    contenedor.uow_falsa.periodos = SimpleNamespace(obtener=lambda a, m: None)
    r = cliente.post(URL, json=CUERPO)
    assert r.status_code == 404
    assert "error" in r.json()
    _sin_tocar_nada(contenedor)


def test_f088_r9_la_ruta_no_toca_el_registro_ni_el_transfer():
    """Estático: la ruta y el caso no nombran el registro, el transfer ni
    Sigrid, ni hacen `commit`."""
    import inspect

    import application.envio_registro as caso
    from interface_adapters.api import routes
    # Sin los docstrings, que sí dicen que no se llama al transfer.
    ruta_ = inspect.getsource(routes.exportar_envio).split('"""')[2]
    fuente = "".join(inspect.getsource(caso).split('"""')[2::2])
    for prohibido in ("registro_sigrid", "transfer", "sigrid", ".commit("):
        assert prohibido not in ruta_, prohibido
    for prohibido in ("registro_sigrid", "transfer_client", "TransferClient",
                      "sigrid_client", ".commit("):
        assert prohibido not in fuente, prohibido


def test_f088_r8_contenedor_con_exporter_por_defecto():
    """El `Contenedor` real gana `exporter_registro` con defecto: los tests
    que lo construyen a mano no cambian."""
    import dataclasses

    from infrastructure.excel.envio_registro import OpenpyxlRegistroExporter
    from interface_adapters.api.deps import Contenedor
    campo = {f.name: f for f in dataclasses.fields(Contenedor)}[
        "exporter_registro"]
    assert isinstance(campo.default_factory(), OpenpyxlRegistroExporter)


def test_f088_r8_tzdata_en_requirements():
    from pathlib import Path
    req = (Path(__file__).resolve().parents[1] / "requirements.txt").read_text(
        encoding="utf-8")
    assert "tzdata>=2024.1" in req


# ============================ documentación ============================== #
def test_f088_r24_el_endpoint_en_los_tres_documentos():
    from pathlib import Path
    raiz = Path(__file__).resolve().parents[3]
    for ruta in ("docs/ARCHITECTURE.md", "docs/INTEGRACION.md",
                 "services/dedicacion-api/README.md"):
        texto = " ".join((raiz / ruta).read_text(encoding="utf-8").split())
        assert "registro/enviado.xlsx" in texto, ruta
        assert ("no escribe ni llama al transfer" in texto
                or "**no escribe** (ni en Sigrid" in texto
                or "**no escribe ni llama al transfer**" in texto), ruta
