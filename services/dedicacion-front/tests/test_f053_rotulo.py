# tests/test_f053_rotulo.py
"""F-053 · R14 (front): el método `delegacion` de la propuesta se rotula
«partida de delegación». Comprobación ESTÁTICA de `static/js/app.js`
(patrón de `test_f039_partida_fija.py`): el front solo pinta el texto del
método que decide el transfer. Sin red ni navegador."""
from __future__ import annotations

import re
from pathlib import Path

JS = (Path(__file__).resolve().parents[1] / "static" / "js" / "app.js"
      ).read_text(encoding="utf-8")


def test_f053_r14_rotulo_del_metodo_delegacion():
    m = re.search(r"^function rotuloOrigen\(.*?^}", JS,
                  re.DOTALL | re.MULTILINE)
    assert m, "no existe rotuloOrigen en app.js"
    assert 'delegacion: "partida de delegación",' in m.group(0)
