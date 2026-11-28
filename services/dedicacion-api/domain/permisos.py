# domain/permisos.py
"""Quién puede cerrar y reabrir el periodo (F-046, D2-D4 y D7).

Cerrar y reabrir el periodo está reservado a las cuentas de la variable
`USUARIOS_CIERRE_PERIODO` de la api (las mismas para las dos acciones). Se
compara la cuenta que llega en `X-Usuario` con `clave_usuario`, la misma
comparación que deshacer (F-027): sin espacios en los extremos y sin
distinguir mayúsculas. Una lista vacía es **nadie**, `local` incluido: un
olvido al desplegar nunca abre el cierre a todos.

Único sitio de la regla: la usan el caso de uso `CambiarEstadoPeriodo` y el
`puede_cerrar_periodo` del cuadrante. La regla, en
`docs/ARCHITECTURE.md#regla-cierre`.
"""
from __future__ import annotations

import re

from domain.deshacer import clave_usuario

#: Separadores de la variable: comas o puntos y coma (R1).
_SEPARADORES = re.compile(r"[,;]")


def autorizados_de(texto: str) -> frozenset[str]:
    """Claves (`clave_usuario`) de las cuentas de `USUARIOS_CIERRE_PERIODO`,
    separadas por `,` o `;`; las vacías se descartan (R1)."""
    claves = (clave_usuario(cuenta) for cuenta in _SEPARADORES.split(texto))
    return frozenset(c for c in claves if c)


def puede_cerrar_periodo(usuario: str, autorizados: frozenset[str]) -> bool:
    """Verdadero si y solo si la clave de `usuario` es la de alguna cuenta
    autorizada (R2). Lista vacía => falso para cualquiera (R7)."""
    return clave_usuario(usuario) in autorizados
