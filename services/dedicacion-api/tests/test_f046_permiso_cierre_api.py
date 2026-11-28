# tests/test_f046_permiso_cierre_api.py
"""F-046 · Cerrar y reabrir el periodo, solo para ciertos usuarios (api).

Trazabilidad con `specs/F-046-permiso-cerrar-periodo/requirements.md`:

  - R1, R2: la regla pura de `domain/permisos.py`.
  - R3 (parte `.env.example`): la variable sin cuentas reales.
  - R4-R10, R14: las rutas de cerrar y reabrir con `TestClient` sobre la
    app real y un contenedor falso (UoW en memoria); R10, con el de F-024.

Todas las cuentas son de ejemplo (`@ejemplo`): ninguna real entra en el
repositorio (R3). Sin red ni BBDD.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from tests.test_f024_rutas_empresa import BASE as BASE_F024
from tests.test_f024_rutas_empresa import api  # noqa: F401 (fixture)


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


# ================================== R3 ================================== #
ENV_EXAMPLE = Path(__file__).resolve().parents[1] / ".env.example"


def _lineas_variable(texto: str) -> list[str]:
    return [ln.strip() for ln in texto.splitlines()
            if ln.strip().startswith("USUARIOS_CIERRE_PERIODO")]


def test_f046_r3_env_example_declara_local_y_ninguna_cuenta():
    """El ejemplo trae `local` (para probar en el portátil sin Easy Auth,
    D7) y nunca una cuenta: ni una `@` en el valor."""
    texto = ENV_EXAMPLE.read_text(encoding="utf-8")
    assert _lineas_variable(texto) == ["USUARIOS_CIERRE_PERIODO=local"]
    assert "@" not in texto.split("USUARIOS_CIERRE_PERIODO=", 1)[1].split(
        "\n", 1)[0]


def test_f046_r3_ajuste_ausente_es_ninguna_cuenta(monkeypatch):
    """Sin la variable, el ajuste vale `""`, que es nadie (R1, D7)."""
    from config.settings import Settings
    from domain.permisos import autorizados_de

    monkeypatch.delenv("USUARIOS_CIERRE_PERIODO", raising=False)
    ajustes = Settings(_env_file=None)
    assert ajustes.usuarios_cierre_periodo == ""
    assert autorizados_de(ajustes.usuarios_cierre_periodo) == frozenset()


def test_f046_r3_ajuste_se_lee_del_entorno(monkeypatch):
    from config.settings import Settings

    monkeypatch.setenv("USUARIOS_CIERRE_PERIODO", "ana@ejemplo;local")
    assert Settings(_env_file=None).usuarios_cierre_periodo == \
        "ana@ejemplo;local"


# ============================ R4-R10, R14 =============================== #
#: Periodo de los tests de rutas: existe y empieza en el estado que se pida.
ANIO, MES = 2026, 11
CERRAR = f"/api/v1/periodos/{ANIO}/{MES}/cerrar"
REABRIR = f"/api/v1/periodos/{ANIO}/{MES}/reabrir"
INEXISTENTE = "/api/v1/periodos/2031/2/{accion}"


class _PeriodosMem:
    """Repositorio de periodos en memoria: anota cada `obtener` y cada
    `cambiar_estado` (con el usuario, si se lo pasan)."""

    def __init__(self, estado: str = "ABIERTO") -> None:
        from domain.models import EstadoPeriodo, Periodo

        self.periodos = {(ANIO, MES): Periodo(ANIO, MES,
                                              EstadoPeriodo(estado))}
        self.leidos: list[tuple[int, int]] = []
        self.cambios: list[tuple] = []

    def obtener(self, anio: int, mes: int):
        self.leidos.append((anio, mes))
        p = self.periodos.get((anio, mes))
        return (7, p) if p else None

    def cambiar_estado(self, anio: int, mes: int, estado: str, *usuario):
        from domain.models import EstadoPeriodo, Periodo

        self.cambios.append((anio, mes, estado, *usuario))
        p = Periodo(anio, mes, EstadoPeriodo(estado))
        self.periodos[(anio, mes)] = p
        return p


class _UowMem:
    def __init__(self, estado: str = "ABIERTO") -> None:
        self.periodos = _PeriodosMem(estado)
        self.commits = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc: object) -> None:
        return None

    def commit(self) -> None:
        self.commits += 1


def _cliente(monkeypatch, autorizados: str, estado: str = "ABIERTO"):
    """(cliente, uow) sobre la app real con un contenedor falso cuyos
    `settings` traen `USUARIOS_CIERRE_PERIODO = autorizados`."""
    from types import SimpleNamespace

    from config.settings import Settings
    from fastapi.testclient import TestClient
    from interface_adapters.api.app import build_app
    from interface_adapters.api.deps import obtener_contenedor

    monkeypatch.delenv("USUARIOS_CIERRE_PERIODO", raising=False)
    settings = Settings(_env_file=None, usuarios_cierre_periodo=autorizados)
    uow = _UowMem(estado)
    contenedor = SimpleNamespace(settings=settings, uow=lambda: uow)
    app = build_app(settings)
    app.dependency_overrides[obtener_contenedor] = lambda: contenedor
    return TestClient(app), uow


def _como(usuario: str | None) -> dict[str, str]:
    return {} if usuario is None else {"X-Usuario": usuario}


def _mensaje_403(usuario: str) -> dict[str, str]:
    return {"error": "Cerrar y reabrir el periodo está reservado a los "
                     f"usuarios autorizados; «{usuario}» no lo está."}


LISTA = "ana.perez@ejemplo; beto@ejemplo"


# --------------------------------- R4 ---------------------------------- #
@pytest.mark.parametrize("usuario", ["ana.perez@ejemplo", "BETO@Ejemplo"])
def test_f046_r4_autorizado_cierra(monkeypatch, usuario):
    cliente, uow = _cliente(monkeypatch, LISTA)
    r = cliente.post(CERRAR, headers=_como(usuario))
    assert r.status_code == 200, r.text
    assert r.json() == {"anio": ANIO, "mes": MES, "estado": "CERRADO"}
    assert uow.periodos.periodos[(ANIO, MES)].estado.value == "CERRADO"
    assert [c[:3] for c in uow.periodos.cambios] == [(ANIO, MES, "CERRADO")]
    assert uow.commits == 1


# --------------------------------- R5 ---------------------------------- #
def test_f046_r5_autorizado_reabre(monkeypatch):
    cliente, uow = _cliente(monkeypatch, LISTA, estado="CERRADO")
    r = cliente.post(REABRIR, headers=_como(" Ana.Perez@ejemplo "))
    assert r.status_code == 200, r.text
    assert r.json() == {"anio": ANIO, "mes": MES, "estado": "ABIERTO"}
    assert uow.periodos.periodos[(ANIO, MES)].estado.value == "ABIERTO"
    assert [c[:3] for c in uow.periodos.cambios] == [(ANIO, MES, "ABIERTO")]
    assert uow.commits == 1


# --------------------------------- R6 ---------------------------------- #
@pytest.mark.parametrize(("ruta", "estado"), [(CERRAR, "ABIERTO"),
                                              (REABRIR, "CERRADO")])
@pytest.mark.parametrize("usuario", ["otra.cuenta@ejemplo", "ana",
                                     "ana.perez@ejemplo.es", "desconocido"])
def test_f046_r6_no_autorizado_403_sin_tocar_nada(monkeypatch, ruta, estado,
                                                  usuario):
    cliente, uow = _cliente(monkeypatch, LISTA, estado=estado)
    r = cliente.post(ruta, headers=_como(usuario))
    assert r.status_code == 403, r.text
    assert r.json() == _mensaje_403(usuario)
    assert uow.periodos.periodos[(ANIO, MES)].estado.value == estado
    assert uow.periodos.cambios == []
    assert uow.commits == 0


def test_f046_r6_el_mensaje_no_enumera_a_los_autorizados(monkeypatch):
    cliente, _ = _cliente(monkeypatch, LISTA)
    texto = cliente.post(CERRAR, headers=_como("carla@ejemplo")).text
    assert "ana.perez" not in texto and "beto" not in texto


def test_f046_r6_sin_permiso_es_error_de_dominio_403():
    from domain.errors import ErrorDominio, SinPermisoPeriodo
    from interface_adapters.api.app import _HTTP_POR_ERROR

    assert issubclass(SinPermisoPeriodo, ErrorDominio)
    assert (SinPermisoPeriodo, 403) in _HTTP_POR_ERROR


# --------------------------------- R7 ---------------------------------- #
@pytest.mark.parametrize("lista", ["", "  ", " ; , "])
@pytest.mark.parametrize("ruta", [CERRAR, REABRIR])
@pytest.mark.parametrize("usuario", [None, "local", "ana.perez@ejemplo"])
def test_f046_r7_lista_vacia_403_a_cualquiera(monkeypatch, lista, ruta,
                                              usuario):
    cliente, uow = _cliente(monkeypatch, lista)
    r = cliente.post(ruta, headers=_como(usuario))
    assert r.status_code == 403, r.text
    assert r.json() == _mensaje_403(usuario or "local")
    assert uow.periodos.cambios == [] and uow.commits == 0


# --------------------------------- R8 ---------------------------------- #
@pytest.mark.parametrize("accion", ["cerrar", "reabrir"])
def test_f046_r8_no_autorizado_403_tambien_si_no_existe(monkeypatch, accion):
    cliente, uow = _cliente(monkeypatch, LISTA)
    r = cliente.post(INEXISTENTE.format(accion=accion),
                     headers=_como("carla@ejemplo"))
    assert r.status_code == 403, r.text
    # El permiso va antes que leer nada.
    assert uow.periodos.leidos == []


@pytest.mark.parametrize("accion", ["cerrar", "reabrir"])
def test_f046_r8_autorizado_404_si_no_existe(monkeypatch, accion):
    cliente, uow = _cliente(monkeypatch, LISTA)
    r = cliente.post(INEXISTENTE.format(accion=accion),
                     headers=_como("ana.perez@ejemplo"))
    assert r.status_code == 404, r.text
    assert r.json() == {"error": "Periodo 02/2031 no existe"}
    assert uow.periodos.cambios == [] and uow.commits == 0


def test_f046_r8_caso_de_uso_no_lee_sin_permiso():
    """El caso de uso, sin la ruta: sin permiso no lee el periodo."""
    from application.use_cases import CambiarEstadoPeriodo
    from domain.errors import SinPermisoPeriodo
    from domain.models import EstadoPeriodo

    uow = _UowMem()
    with pytest.raises(SinPermisoPeriodo):
        CambiarEstadoPeriodo().ejecutar(
            uow, ANIO, MES, EstadoPeriodo.CERRADO, usuario="carla@ejemplo",
            autorizados=frozenset({"ana.perez@ejemplo"}))
    assert uow.periodos.leidos == [] and uow.commits == 0


# --------------------------------- R9 ---------------------------------- #
@pytest.mark.parametrize("ruta", [CERRAR, REABRIR])
def test_f046_r9_sin_cabecera_es_local_y_pasa_si_local_esta(monkeypatch,
                                                           ruta):
    cliente, uow = _cliente(monkeypatch, "ana.perez@ejemplo;local")
    r = cliente.post(ruta)
    assert r.status_code == 200, r.text
    assert uow.commits == 1


@pytest.mark.parametrize("ruta", [CERRAR, REABRIR])
def test_f046_r9_sin_cabecera_es_local_y_no_pasa_si_no_esta(monkeypatch,
                                                           ruta):
    cliente, uow = _cliente(monkeypatch, LISTA)
    r = cliente.post(ruta)
    assert r.status_code == 403, r.text
    assert r.json() == _mensaje_403("local")
    assert uow.commits == 0


# --------------------------------- R10 --------------------------------- #
def test_f046_r10_guardar_una_fila_no_pide_permiso(api):  # noqa: F811
    """Con la lista sin el usuario, guardar la fila de un trabajador en un
    periodo abierto responde como hoy (contenedor de F-024)."""
    cliente, contenedor = api
    contenedor.settings = contenedor.settings.model_copy(
        update={"usuarios_cierre_periodo": "ana.perez@ejemplo"})
    r = cliente.put(f"{BASE_F024}/trabajadores/14/asignaciones",
                    headers=_como("otra.cuenta@ejemplo"),
                    json={"lineas": [{"obra_ide": 101, "porcentaje": 100}]})
    assert r.status_code == 200, r.text
    assert r.json()["trabajador"]["ide"] == 14


# --------------------------------- R14 --------------------------------- #
@pytest.mark.parametrize(("ruta", "estado", "accion"), [
    (CERRAR, "ABIERTO", "cerrado"), (REABRIR, "CERRADO", "reabierto")])
def test_f046_r14_log_info_con_accion_periodo_y_usuario(
        monkeypatch, caplog, ruta, estado, accion):
    cliente, _ = _cliente(monkeypatch, LISTA, estado=estado)
    with caplog.at_level("INFO", logger="application.use_cases"):
        r = cliente.post(ruta, headers=_como("Beto@ejemplo"))
    assert r.status_code == 200, r.text
    infos = [x.getMessage() for x in caplog.records
             if x.name == "application.use_cases" and x.levelname == "INFO"]
    assert infos == [f"[periodo] {accion} {MES:02d}/{ANIO} por Beto@ejemplo"]


def test_f046_r14_un_403_queda_en_el_warning_de_siempre(monkeypatch, caplog):
    cliente, _ = _cliente(monkeypatch, LISTA)
    with caplog.at_level("INFO"):
        r = cliente.post(CERRAR, headers=_como("carla@ejemplo"))
    assert r.status_code == 403
    assert not [x for x in caplog.records if "[periodo]" in x.getMessage()]
    avisos = [x.getMessage() for x in caplog.records
              if x.levelname == "WARNING"]
    assert avisos == ["SinPermisoPeriodo: " + _mensaje_403(
        "carla@ejemplo")["error"]]
