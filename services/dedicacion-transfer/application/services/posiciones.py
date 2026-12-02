# application/services/posiciones.py
"""F-079 (ARCHITECTURE.md#regla-orden; design §2 y §4): la `pos` de lo que
el transfer inserta en un parte de Sigrid, para que el parte se vea
agrupado por persona y no por concepto.

Sigrid enseña las líneas de un parte por `hmores.pos`. Lo que se inserta va
en bloques por persona (D6: sus titulares, detrás de cada uno sus
vinculados, y al final sus incidencias y cierres):

- con ancla (la mayor `pos` de esa persona en el parte) y sitio hasta la
  línea siguiente, en ese hueco, repartido a partes iguales (R4, D8);
- si no, el bloque entero al final, de `paso` en `paso` (R5, D7), los
  bloques por el nombre de su persona (R3, D5).

Nunca se cambia la `pos` de una línea que ya está en el parte (D1, D2): se
elige solo la de lo nuevo. Puro: no lee ni escribe nada (las líneas del
parte llegan de `SigridWriteClient.posiciones_de_partes`).
"""
from __future__ import annotations

import unicodedata
from collections.abc import Iterable
from dataclasses import dataclass, field

from domain.models.registro_models import PosicionLinea

#: Prefijo de las `synckey` nuestras (`PREFIJO_SYNCKEY` del cliente), que
#: no se importa aquí: este módulo no toca la infraestructura (lo vigila un
#: test, que también comprueba que es el mismo).
PREFIJO_NUESTRA = "porcentajes:"
#: Las de los vinculados de un titular: `porcentajes:vin:{registro_id}:`.
_PREFIJO_VINCULADO = f"{PREFIJO_NUESTRA}vin:"


@dataclass(frozen=True)
class Bloque:
    """Las líneas nuevas de una persona (o de un titular, en la fase V) en
    un parte. `orden`: dónde va entre los bloques que van al final (§2.4);
    `ancla`: la `pos` de su ancla en el parte, o None; `claves`: las
    `synckey` de sus líneas, en su orden; `reserva`: por `synckey`, los
    vinculados que se escribirán detrás en la fase V (R6)."""
    orden: tuple
    ancla: int | None
    claves: tuple[str, ...]
    reserva: dict[str, int] = field(default_factory=dict)


def _normalizar(nombre: str | None) -> str:
    """Mayúsculas, sin tildes (NFKD sin marcas) y sin espacios a los
    lados. No se usa `text_match.py`: es copia de `partes`."""
    texto = unicodedata.normalize("NFKD", nombre or "")
    sin_marcas = "".join(c for c in texto if not unicodedata.combining(c))
    return sin_marcas.upper().strip()


def clave_persona(nombre: str | None, recurso_ide: int) -> tuple:
    """R3 (D5): la clave de orden de una persona. Con nombre,
    `(0, nombre normalizado, recurso)`; sin él, `(1, "", recurso)`: detrás
    de todos los que lo tienen."""
    normalizado = _normalizar(nombre)
    if normalizado:
        return (0, normalizado, int(recurso_ide))
    return (1, "", int(recurso_ide))


def _maxima(posiciones: Iterable[int]) -> int | None:
    return max(posiciones, default=None)


def ancla_persona(lineas: list[PosicionLinea], *, recurso_ide: int,
                  registros: set[int]) -> int | None:
    """Fase T (§2.2): la mayor `pos` de la persona en el parte. Cuentan sus
    líneas `M*` o nuestras (`porcentajes:…`) y nuestros vinculados de sus
    `registros`; las diarias de Administración (`H*`, `CI*` sin `synckey`)
    no. None si no tiene ninguna."""
    vinculados = tuple(f"{_PREFIJO_VINCULADO}{int(r)}:" for r in registros)

    def es_suya(l: PosicionLinea) -> bool:
        sk = l.synckey or ""
        if l.reside == recurso_ide and (
                (l.hora_codigo or "").startswith("M")
                or sk.startswith(PREFIJO_NUESTRA)):
            return True
        return sk.startswith(vinculados)

    return _maxima(l.pos for l in lineas if es_suya(l))


def ancla_titular(lineas: list[PosicionLinea], *, registro_id: int,
                  titular_ide: int | None) -> int | None:
    """Fase V (§2.2, R7): la mayor `pos` entre la línea del titular (por su
    `ide`, que puede tener una `synckey` ajena, o por la suya) y nuestros
    vinculados de ese `registro_id`. None si no hay ninguna."""
    propia = f"{PREFIJO_NUESTRA}{int(registro_id)}"
    vinculados = f"{_PREFIJO_VINCULADO}{int(registro_id)}:"
    return _maxima(l.pos for l in lineas
                   if l.ide == titular_ide or l.synckey == propia
                   or (l.synckey or "").startswith(vinculados))


def _en_hueco(ancla: int | None, pesos: list[int], ocupadas: list[int],
              paso: int) -> list[int] | None:
    """§2.3, 1: las `pos` del bloque entre su ancla y la línea siguiente,
    o None si no tiene ancla, si su ancla es la última o si no cabe."""
    if ancla is None or ancla < 0:
        return None
    siguiente = min((p for p in ocupadas if p > ancla), default=None)
    if siguiente is None:
        return None
    paso_h = min(paso, (siguiente - ancla) // (sum(pesos) + 1))
    if paso_h < 1:
        return None
    nuevas, antes = [], 0
    for peso in pesos:
        nuevas.append(ancla + paso_h * (1 + antes))
        antes += peso
    return nuevas


def colocar(lineas: list[PosicionLinea], bloques: list[Bloque],
            paso: int) -> dict[str, int]:
    """§2.3: `{synckey: pos}` de las líneas nuevas de UN parte. Los bloques,
    por su `orden`; cada uno en el hueco de su ancla si cabe entero
    (contando su reserva) o, si no, entero al final, de `paso` en `paso`.
    Lo ya asignado cuenta como ocupado para el bloque siguiente (R8)."""
    ocupadas = [l.pos for l in lineas]
    fin = max([0, *ocupadas])
    salida: dict[str, int] = {}
    for b in sorted(bloques, key=lambda x: x.orden):
        if not b.claves:
            continue
        pesos = [1 + int(b.reserva.get(k, 0)) for k in b.claves]
        nuevas = _en_hueco(b.ancla, pesos, ocupadas, paso)
        if nuevas is None:
            nuevas = [fin + paso * (i + 1) for i in range(len(b.claves))]
            fin = nuevas[-1]
        salida.update(zip(b.claves, nuevas))
        ocupadas.extend(nuevas)
    return salida
