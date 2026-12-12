# tests/test_f084_front.py
"""F-084 · R18 (front): el método `viaje` de la propuesta se rotula «regla
de viajes». Comprobación ESTÁTICA de `static/js/app.js` (patrón de
`test_f053_rotulo.py`): el front solo pinta el texto del método que decide el
transfer. Sin red ni navegador."""
from __future__ import annotations

import re

from tests.test_f053_rotulo import JS


def test_f084_r18_rotulo_del_metodo_viaje():
    m = re.search(r"^function rotuloOrigen\(.*?^}", JS,
                  re.DOTALL | re.MULTILINE)
    assert m, "no existe rotuloOrigen en app.js"
    assert 'viaje: "regla de viajes",' in m.group(0)
