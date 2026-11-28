# tests/test_f046_permiso_cierre_api.py
"""F-046 · Cerrar y reabrir el periodo, solo para ciertos usuarios (api).

Trazabilidad con `specs/F-046-permiso-cerrar-periodo/requirements.md`:

  - R1, R2: la regla pura de `domain/permisos.py`.
  - R3 (parte `.env.example`): la variable sin cuentas reales.

Todas las cuentas son de ejemplo (`@ejemplo`): ninguna real entra en el
repositorio (R3). Sin red ni BBDD.
"""
from __future__ import annotations

import pytest


@pytest.fixture()
def permisos():
    """El módulo bajo prueba, importado aquí para que la fase RED falle por
    lo que hace (o por no existir) y no al recoger el fichero."""
    from domain import permisos as modulo

    return modulo


# ================================== R1 ================================== #
@pytest.mark.parametrize(("texto", "esperado"), [
    ("ana.perez@ejemplo", {"ana.perez@ejemplo"}),
    ("ana@ejemplo,beto@ejemplo", {"ana@ejemplo", "beto@ejemplo"}),
    ("ana@ejemplo;beto@ejemplo", {"ana@ejemplo", "beto@ejemplo"}),
    # Mezcla de separadores, espacios en los extremos y entradas vacías.
    (" ana@ejemplo , ;beto@ejemplo;; ,carla@ejemplo ",
     {"ana@ejemplo", "beto@ejemplo", "carla@ejemplo"}),
    # Mayúsculas: la clave de usuario (F-027), sin distinguirlas.
    ("Ana.Perez@Ejemplo", {"ana.perez@ejemplo"}),
    ("local", {"local"}),
])
def test_f046_r1_autorizados_de_separa_por_coma_y_punto_y_coma(
        permisos, texto, esperado):
    assert permisos.autorizados_de(texto) == frozenset(esperado)


@pytest.mark.parametrize("texto", ["", "   ", ",", " ; , ;"])
def test_f046_r1_variable_vacia_o_ausente_es_ninguna_cuenta(permisos, texto):
    assert permisos.autorizados_de(texto) == frozenset()


def test_f046_r1_el_interior_de_cada_cuenta_no_se_toca(permisos):
    """Solo se quitan los espacios de los extremos: dos cuentas distintas
    no acaban con la misma clave por normalizar de más."""
    assert permisos.autorizados_de("ana perez@ejemplo") == frozenset(
        {"ana perez@ejemplo"})


def test_f046_r1_devuelve_frozenset(permisos):
    assert isinstance(permisos.autorizados_de("a@ejemplo"), frozenset)


# ================================== R2 ================================== #
AUTORIZADOS = frozenset({"ana.perez@ejemplo", "local"})


@pytest.mark.parametrize("usuario", [
    "ana.perez@ejemplo",
    " Ana.Perez@ejemplo ",
    "ANA.PEREZ@EJEMPLO",
    "local",
    "  LOCAL ",
])
def test_f046_r2_autorizado_si_su_clave_casa(permisos, usuario):
    assert permisos.puede_cerrar_periodo(usuario, AUTORIZADOS) is True


@pytest.mark.parametrize("usuario", [
    "ana",                       # prefijo: no casa
    "ana.perez",
    "ana.perez@ejemplo.es",      # sufijo de más: no casa
    "otra.cuenta@ejemplo",
    "",
    "desconocido",
    "ana. perez@ejemplo",
])
def test_f046_r2_no_autorizado_si_no_casa_exacta(permisos, usuario):
    assert permisos.puede_cerrar_periodo(usuario, AUTORIZADOS) is False


def test_f046_r2_lista_vacia_nadie(permisos):
    for usuario in ("local", "ana.perez@ejemplo", ""):
        assert permisos.puede_cerrar_periodo(usuario, frozenset()) is False


def test_f046_r2_con_la_lista_leida_de_la_variable(permisos):
    """La regla completa: la variable tal cual se escribe y el usuario tal
    cual llega en `X-Usuario`."""
    autorizados = permisos.autorizados_de(" Ana.Perez@Ejemplo ; beto@ejemplo")
    assert permisos.puede_cerrar_periodo(" ana.perez@ejemplo ", autorizados)
    assert permisos.puede_cerrar_periodo("BETO@ejemplo", autorizados)
    assert not permisos.puede_cerrar_periodo("carla@ejemplo", autorizados)
