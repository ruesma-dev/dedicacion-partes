# domain/errors.py
"""Errores de negocio, mapeados a HTTP en interface_adapters/api."""
from __future__ import annotations


class ErrorDominio(Exception):
    """Base de los errores de negocio."""


class PeriodoNoEncontrado(ErrorDominio):
    pass


class PeriodoCerrado(ErrorDominio):
    pass


class SinPermisoPeriodo(ErrorDominio):
    """Quien pide cerrar o reabrir el periodo no está entre los autorizados
    de `USUARIOS_CIERRE_PERIODO` (F-046, R6): 403 sin tocar nada. El mensaje
    lleva el usuario tal cual llega y nunca la lista de autorizados."""


class TrabajadorNoEncontrado(ErrorDominio):
    pass


class ObraNoValida(ErrorDominio):
    pass


class TrabajadorNoValido(ErrorDominio):
    """`trabajador_ide` del cuerpo del registro que no es un entero ni `null`
    (F-056): 422 sin analizar ni escribir."""


class LineaNoEncontrada(ErrorDominio):
    """El trabajador no tiene línea con esa obra y ese modo en el periodo
    (F-050, R13): 404."""


class LineasInvalidas(ErrorDominio):
    pass


class NadaQueDeshacer(ErrorDominio):
    pass


class DeshacerAjeno(ErrorDominio):
    """El último cambio pendiente del trabajador es de otro usuario: solo
    puede deshacerlo quien lo hizo (F-027, decisión A). Mismo HTTP que
    `NadaQueDeshacer`."""


class SigridNoConfigurado(ErrorDominio):
    pass


class SigridError(ErrorDominio):
    pass


class UniversoPostventaNoDisponible(ErrorDominio):
    """El transfer no ha dado el universo de postventa (caído, `ok` que no es
    `true` o sin `obras`): el sync falla entero (F-025, R15, D3)."""


class PropuestaNoDisponible(ErrorDominio):
    """El transfer no ha dado la propuesta de partidas (caído, `ok` que no
    es `true` o sin `propuestas`): el selector no se abre; el cuadrante sigue
    funcionando (F-050, R17)."""


class UniversoVarNoDisponible(ErrorDominio):
    """El transfer no ha dado el universo VAR (caído, `ok` que no es `true` o
    sin `partidas`): el sync y el preview fallan enteros (F-039, R16)."""


class PorcentajesSigridNoDisponible(ErrorDominio):
    """El transfer no ha dado las líneas del periodo en Sigrid (caído, una
    lectura que falla o viene truncada, `ok` que no es `true` o sin
    `lineas`): traer de Sigrid falla entero, sin tocar la base (F-054, R3).
    502 con el motivo."""


class IncidenciaInvalida(ErrorDominio):
    """Las incidencias de un trabajador no valen (F-030, R19): un día fuera
    del mes, `desde` posterior a `hasta`, dos que comparten algún día, un
    código que no está activo o una obra que no se ofrece como normal. 422
    con el motivo, sin tocar nada."""


class ImporteInvalido(ErrorDominio):
    """La cantidad o el comentario de un vinculado de cantidad no valen
    (F-069, R5, R6): negativa, con más de dos decimales, por encima del tope
    de su unidad, un comentario de más de 200, un vinculado que no es del
    trabajador o no es de cantidad, una caja sin línea en esa obra o un
    vinculado repetido. 422 con el motivo, sin guardar nada."""


class CuerpoExportInvalido(ErrorDominio):
    """El cuerpo de `POST …/registro/enviado.xlsx` no vale (F-088, R10): no
    es un objeto, le falta `preflight` o una de sus listas no es una lista de
    objetos, o las claves no son listas de textos. 422 sin libro."""
