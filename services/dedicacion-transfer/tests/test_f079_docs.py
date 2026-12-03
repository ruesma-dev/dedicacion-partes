# tests/test_f079_docs.py
"""F-079 · T7 (R18): la regla del orden por persona, escrita una vez.

- `docs/ARCHITECTURE.md` la enuncia en el punto 26, con el ancla
  `#regla-orden` (una sola vez) y la decisión con su fecha y su spec; la
  descripción del transfer remite a ella.
- `test_f002_fuente_unica.py` la vigila en `ANCLAS`.
- `docs/INTEGRACION.md` dice qué `pos` escribe el transfer en §1 (la fila
  de `sigrid-api`) y en §7 (que Administración reordene a mano).

Solo lee ficheros del repositorio: ni red ni BBDD.
"""
from __future__ import annotations

from pathlib import Path

from tests.test_f002_fuente_unica import ANCLAS

RAIZ = Path(__file__).resolve().parents[3]
ARQUITECTURA = RAIZ / "docs" / "ARCHITECTURE.md"
INTEGRACION = RAIZ / "docs" / "INTEGRACION.md"
ANCLA = '<a id="regla-orden"></a>'


def _texto(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def _seccion(texto: str, inicio: str, fin: str) -> str:
    a = texto.index(inicio)
    return texto[a:texto.index(fin, a)]


def test_f079_r18_regla_26_con_su_ancla_una_vez():
    texto = _texto(ARQUITECTURA)
    assert texto.count(ANCLA) == 1
    assert f"\n26. {ANCLA}" in texto
    regla = _seccion(texto, f"26. {ANCLA}", "\n## ")
    for dato in ("pos", "F-079", "2026-12-02",
                 "specs/F-079-orden-por-persona-en-sigrid"):
        assert dato in regla, dato


def test_f079_r18_la_descripcion_del_transfer_remite_a_la_regla():
    transfer = _seccion(_texto(ARQUITECTURA),
                        "### `dedicacion-transfer`", "\n## ")
    assert "(#regla-orden)" in transfer


def test_f079_r18_ancla_vigilada_por_f002():
    assert "regla-orden" in ANCLAS


def test_f079_r18_integracion_nombra_f079_en_1_y_7():
    texto = _texto(INTEGRACION)
    s1 = _seccion(texto, "## 1 · ", "\n## 2 · ")
    fila = next(l for l in s1.splitlines() if l.startswith("| `sigrid-api`"))
    assert "Desde F-079" in fila and "pos" in fila
    s7 = _seccion(texto, "## 7 · ", "\n## 8 · ")
    assert any("Administración" in l and "F-079" in l and "pos" in l
               for l in s7.splitlines() if l.startswith("|"))
