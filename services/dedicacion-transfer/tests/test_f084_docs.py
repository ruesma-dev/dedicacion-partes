# tests/test_f084_docs.py
"""F-084 · T8 (R21): la regla, escrita una vez en `docs/ARCHITECTURE.md`.

- `#regla-partida`: el parte anterior es la última línea y cómo casa el
  casamiento; `#regla-vinculado`: su historial y los viajes; las dos, con
  su fecha y su spec.
- La cabecera de `partida_matcher.py` dice que ya no es copia literal.

Solo lee ficheros del repositorio: ni red ni BBDD.
"""
from __future__ import annotations

from tests.test_f079_docs import ARQUITECTURA, RAIZ, _seccion, _texto

ANCLA_PARTIDA = '19. <a id="regla-partida"></a>'
ANCLA_VINCULADO = '22. <a id="regla-vinculado"></a>'
FIRMA = "specs/F-084-casado-partida-por-nombre/"


def _plano(texto: str) -> str:
    """En una línea: los párrafos van partidos a mano."""
    return " ".join(texto.split())


def _regla(ancla: str, siguiente: str) -> str:
    return _plano(_seccion(_texto(ARQUITECTURA), ancla, f"\n{siguiente}"))


def _partida() -> str:
    return _regla(ANCLA_PARTIDA, "20. <a")


def _vinculado() -> str:
    return _regla(ANCLA_VINCULADO, "23. <a")


def test_f084_r21_el_parte_anterior_es_la_ultima_linea():
    regla = _partida()
    for dato in ("gana la partida de la **última** línea con `can` > 0",
                 "la `fec` más reciente", "la última escrita",
                 "si ya no es hoja activa, este paso no propone",
                 "En (3) gana la partida"):
        assert dato in regla, dato
    assert "En (1) y (3) gana" not in regla


def test_f084_r21_el_casamiento():
    regla = _partida()
    assert regla.count("**El casamiento** (F-084).") == 1
    punto = regla[regla.index("**El casamiento** (F-084)."):]
    for dato in ("descripción corta de la partida (`res`)",
                 "nunca con su texto largo", "palabra a palabra, exacto",
                 "tolerancia fonética", "`ING`, `ADMVO` y `AYTE`",
                 "empatan hojas de descripción distinta",
                 "la de código menor"):
        assert dato in punto, dato


def test_f084_r21_el_vinculado_y_los_viajes():
    regla = _vinculado()
    assert "la última línea, como el parte anterior" in regla
    assert "la de más `can` sumado" not in regla
    assert "Empate: este paso no propone" not in regla
    assert regla.count("**Viajes** (tipo `VIAJE`, F-084)") == 1
    viajes = regla[regla.index("**Viajes** (tipo `VIAJE`, F-084)"):]
    for dato in ("no pasan por 2-4", "«VIAJE» o «VIAJES»",
                 "la única del CI.4", "la del trabajador", "«VEHICULOS»",
                 "Método `viaje`", "«GASTOS DESPLAZADOS» no vale"):
        assert dato in viajes, dato


def test_f084_r21_la_decision_con_su_fecha_y_su_spec():
    for regla in (_partida(), _vinculado()):
        for dato in (FIRMA, "2026-12-03", "2026-12-12"):
            assert dato in regla, dato


def test_f084_r21_la_cabecera_del_casador_dice_que_no_es_copia_literal():
    codigo = _texto(RAIZ / "services" / "dedicacion-transfer" / "application"
                    / "services" / "partida_matcher.py")
    cabecera = _plano(codigo[:codigo.index("from __future__")])
    for dato in ("NO literal desde F-084", "2026-12-12",
                 "docs/ARCHITECTURE.md#regla-partida", FIRMA,
                 "partes-persistencia"):
        assert dato in cabecera, dato
