# tests/test_f090_docs.py
"""F-090 · T4 (R17): la excepción del parte de delegación, escrita una vez.

- `docs/ARCHITECTURE.md#regla-orden` la enuncia con su fecha y su spec, y
  conserva la decisión de F-079; `#regla-delegacion` remite a ella.
- `docs/INTEGRACION.md` la dice en §1 (la fila de `sigrid-api`) y en §7 (que
  Administración reordene a mano).

Solo lee ficheros del repositorio: ni red ni BBDD.
"""
from __future__ import annotations

from tests.test_f079_docs import (
    ANCLA,
    ARQUITECTURA,
    INTEGRACION,
    _seccion,
    _texto,
)

ANCLA_DELEGACION = '<a id="regla-delegacion"></a>'


def _plano(texto: str) -> str:
    """En una línea: los párrafos van partidos a mano."""
    return " ".join(texto.split())


def _regla_orden() -> str:
    return _plano(_seccion(_texto(ARQUITECTURA), f"26. {ANCLA}",
                           f"\n27. {ANCLA_DELEGACION}"))


def test_f090_r17_la_regla_del_orden_enuncia_la_excepcion():
    regla = _regla_orden()
    assert regla.count("**El parte de delegación, por obra.**") == 1
    excepcion = regla[regla.index("**El parte de delegación, por obra.**"):]
    for dato in ("(#regla-delegacion)", "obra → delegado → auxiliares",
                 "entera al final", "por nombre",
                 "aunque su código sea menor"):
        assert dato in excepcion, dato


def test_f090_r17_la_decision_con_su_fecha_y_su_spec_y_la_de_f079():
    regla = _regla_orden()
    for dato in ("2026-12-11", "F-090",
                 "specs/F-090-orden-parte-delegacion/requirements.md",
                 "2026-12-02", "F-079"):
        assert dato in regla, dato


def test_f090_r17_la_regla_de_delegacion_remite_a_la_excepcion():
    regla = _seccion(_texto(ARQUITECTURA), f"27. {ANCLA_DELEGACION}",
                     "\n## ")
    punto = _plano(_seccion(regla, "**Cada línea, a su obra.**",
                            "\n    - **"))
    assert "por obra y al final" in punto and "F-090" in punto
    assert "(#regla-orden)" in punto


def test_f090_r17_integracion_lo_dice_en_1_y_en_7():
    texto = _texto(INTEGRACION)
    s1 = _seccion(texto, "## 1 · ", "\n## 2 · ")
    fila = next(l for l in s1.splitlines() if l.startswith("| `sigrid-api`"))
    frase = fila[fila.index("Desde F-090"):]
    assert "parte de delegación" in frase and "al final" in frase
    assert "F-090" in fila.rsplit("|", 2)[1]            # la columna de specs
    s7 = _seccion(texto, "## 7 · ", "\n## 8 · ")
    (fila,) = [l for l in s7.splitlines()
               if l.startswith("| Que Administración reordene a mano")]
    assert "salvo en el parte de delegación" in fila and "F-090" in fila
