# tests/test_f053_reglas.py
"""F-053 · Reglas puras de los delegados y sus ajustes (design §4, §5).

R1-R3, R8, R11 y R22 sobre `application/services/delegacion.py` y
`config/settings.py`. Sin red, sin BBDD y sin `.env` (`_env_file=None`).
Los `ide` y códigos son inventados; las obras se nombran como en la
exploración (0699 sin `CP.7` pero con la cuenta, 0654-B con `CP.7` sin
cuenta) sin ningún dato real más.
"""
from __future__ import annotations

import pytest
from application.services import delegacion as dl
from application.services.estado_parte import MOTIVO_PARTE_CERRADO
from application.services.partida_catalog import PartidaNodo
from config.settings import Settings
from domain.models.registro_models import ParteSigrid, PartidaValida
from pydantic import ValidationError

MARCA = "COSTE DELEGACI"
EST = 1
_VARIABLES = ("DELEGADO_TIPOS", "DELEGACION_OBRA_COD",
              "DELEGACION_PARTE_MARCA", "DELEGACION_PARTE_DESCRIPCION",
              "DELEGACION_PARTIDAS", "DELEGACION_SUBCUENTA")


@pytest.fixture(autouse=True)
def _entorno(monkeypatch):
    """Lo obligatorio de `Settings` (sin secretos) y las variables de F-053
    sin tocar: cada test pone las suyas."""
    monkeypatch.setenv("SIGRID_API_BASE_URL", "http://sigrid.invalid")
    monkeypatch.setenv("SIGRID_API_FUNCTION_KEY", "sin-clave")
    for v in _VARIABLES:
        monkeypatch.delenv(v, raising=False)


def _parte(ide: int, res: str | None, est: int = EST,
           cod: str | None = None) -> ParteSigrid:
    return ParteSigrid(ide=ide, cod=cod or f"PT26/{ide:05d}", est=est,
                       res=res)


def _nodo(ide: int, cod: str, *, hoja: bool = True, activa: bool = True,
          res: str = "COSTES ESTRUCTURA. DELEGACIÓN") -> PartidaNodo:
    return PartidaNodo(ide=ide, padide=1, cod=cod, res=res, tex=None,
                       es_hoja=hoja, activa=activa)


# ------------------------------- R1 -------------------------------- #

def test_f053_r1_tipo_99_es_delegado_y_otro_no():
    assert dl.es_delegado("99", frozenset({"99"})) is True
    assert dl.es_delegado(" 99 ", frozenset({"99"})) is True
    assert dl.es_delegado("01", frozenset({"99"})) is False
    assert dl.es_delegado(None, frozenset({"99"})) is False


def test_f053_r1_tipo_de_toma_el_de_las_horas_del_recurso():
    from domain.models.registro_models import HoraRecurso
    horas = {7: [HoraRecurso(1, "MDEL", None, 10.0, tipo_cod=None),
                 HoraRecurso(2, "OTEL", None, 5.0, tipo_cod="99")]}
    assert dl.tipo_de(horas, 7) == "99"
    assert dl.tipo_de(horas, 8) is None
    assert dl.tipo_de(horas, None) is None


# ----------------------------- R2, R3 ------------------------------ #

def test_f053_r2_tipos_vacios_apagan_la_feature():
    class St:
        delegado_tipos = " , "
    assert dl.ajustes_de(St()) is None
    # Unos ajustes sin la clave (los dobles de antes de F-053), igual.
    assert dl.ajustes_de(object()) is None


def test_f053_r2_ajustes_por_defecto_de_settings():
    a = dl.ajustes_de(Settings(_env_file=None))
    assert a == dl.AjustesDelegacion(
        tipos=frozenset({"99"}), obra_cod="GG", marca=MARCA,
        descripcion="Parte GASTOS GENERALES (COSTE DELEGACION)",
        partidas=("CP.7", "CP.07"), subcuenta="CP0007")


def test_f053_r2_tipos_vacios_en_settings_arrancan_sin_lo_demas(monkeypatch):
    monkeypatch.setenv("DELEGADO_TIPOS", "")
    monkeypatch.setenv("DELEGACION_OBRA_COD", "")
    monkeypatch.setenv("DELEGACION_PARTE_MARCA", "")
    monkeypatch.setenv("DELEGACION_PARTE_DESCRIPCION", "")
    assert dl.ajustes_de(Settings(_env_file=None)) is None


@pytest.mark.parametrize("variable,valor,texto", [
    ("DELEGACION_OBRA_COD", " ", "DELEGACION_OBRA_COD"),
    ("DELEGACION_PARTE_MARCA", "", "DELEGACION_PARTE_MARCA"),
    ("DELEGACION_PARTE_DESCRIPCION", "", "DELEGACION_PARTE_DESCRIPCION"),
    ("DELEGACION_PARTE_DESCRIPCION", "Parte GASTOS GENERALES",
     "no contiene la marca"),
])
def test_f053_r3_configuracion_incompleta_no_arranca(monkeypatch, variable,
                                                      valor, texto):
    monkeypatch.setenv(variable, valor)
    with pytest.raises(ValidationError) as e:
        Settings(_env_file=None)
    errores = e.value.errors()
    assert len(errores) == 1 and errores[0]["type"] == "value_error"
    assert texto in errores[0]["msg"]


def test_f053_r3_descripcion_con_tilde_contiene_la_marca(monkeypatch):
    monkeypatch.setenv("DELEGACION_PARTE_DESCRIPCION",
                       "Parte GASTOS GENERALES (COSTE DELEGACIÓN)")
    assert Settings(_env_file=None).delegacion_parte_descripcion.endswith(
        "DELEGACIÓN)")


def test_f053_r3_config_incompleta_pura():
    assert dl.config_incompleta("", "", "", "") is None
    assert dl.config_incompleta("99", "GG", MARCA,
                                "Parte (COSTE DELEGACION)") is None
    assert "DELEGACION_OBRA_COD" in dl.config_incompleta("99", "", MARCA,
                                                         "x COSTE DELEGACI")


def test_f053_r3_la_marca_en_los_primeros_128_caracteres():
    """Review B5: el alta corta `con.res` a 128 (como `partes`); con la
    marca más allá, el parte creado no se reconocería (R7). No arranca."""
    larga = "X" * 200 + " (COSTE DELEGACION)"
    motivo = dl.config_incompleta("99", "GG", MARCA, larga)
    assert motivo and "128" in motivo
    justa = "X" * (128 - len(MARCA)) + MARCA
    assert dl.config_incompleta("99", "GG", MARCA, justa) is None
    assert dl.config_incompleta("99", "GG", MARCA, justa + "Y" * 50) is None
    assert dl.config_incompleta("99", "GG", MARCA, "Y" + justa) is not None


def test_f053_r3_lista_parte_por_comas():
    assert dl.lista(" CP.7 , ,CP.07,") == ("CP.7", "CP.07")
    assert dl.lista(None) == ()


# ----------------------- reconocer el parte (R7) ------------------------ #

@pytest.mark.parametrize("res", [
    "Parte GASTOS GENERALES (COSTE DELEGACION)",
    "Parte GASTOS GENERALES (COSTE DELEGACIÓN)",
    "parte gastos generales (coste delegación) (PRUEBA-PORC)",
])
def test_f053_r7_marca_con_y_sin_tilde(res):
    assert dl.es_parte_de_delegacion(res, MARCA) is True


@pytest.mark.parametrize("res", [
    "Parte GASTOS GENERALES", "Parte GASTOS GENERALES RETENCIONES", None, ""])
def test_f053_r7_sin_marca_no_es_de_delegacion(res):
    assert dl.es_parte_de_delegacion(res, MARCA) is False


def test_f053_r7_marca_vacia_no_reconoce_nada():
    assert dl.es_parte_de_delegacion("Parte (COSTE DELEGACION)", "") is False


# ------------------------------- R8 -------------------------------- #

def test_f053_r8_ninguno_es_alta():
    p = dl.parte_de_delegacion([_parte(5, "Parte GASTOS GENERALES")], 2027,
                               marca=MARCA, est_registro=EST, obra_cod="GG")
    assert p.existe is False and p.delegacion is True
    assert (p.ano, p.mes, p.obra_cod, p.ide) == (2027, 12, "GG", None)


def test_f053_r8_el_unico_en_registro_es_el_destino():
    deleg = _parte(9, "Parte GASTOS GENERALES (COSTE DELEGACION)")
    p = dl.parte_de_delegacion(
        [_parte(5, "Parte GASTOS GENERALES"), deleg], 2026, marca=MARCA,
        est_registro=EST, obra_cod="GG")
    assert (p.existe, p.ide, p.cod, p.estado) == (True, 9, deleg.cod, EST)
    assert p.delegacion is True and p.del_periodo == [deleg]


def test_f053_r8_cerrado_omite_nombrandolo():
    m = dl.parte_de_delegacion(
        [_parte(9, "Parte (COSTE DELEGACION)", est=3, cod="PT26/00109")],
        2026, marca=MARCA, est_registro=EST, obra_cod="GG",
        nombre_estado=lambda e: "Cerrado" if e == 3 else "?")
    assert isinstance(m, str)
    assert m.startswith(MOTIVO_PARTE_CERRADO)
    assert "PT26/00109" in m and "Cerrado" in m and "2026" in m


def test_f053_r8_dos_son_ambiguos_nunca_el_primero():
    m = dl.parte_de_delegacion(
        [_parte(9, "Parte (COSTE DELEGACION)", cod="PT26/00109"),
         _parte(11, "Parte (COSTE DELEGACIÓN)", cod="PT26/00500")],
        2026, marca=MARCA, est_registro=EST, obra_cod="GG")
    assert isinstance(m, str) and "ambiguo" in m
    assert "PT26/00109" in m and "PT26/00500" in m and "GG" in m


def test_f053_r8_uno_cerrado_y_otro_abierto_es_ambiguo():
    m = dl.parte_de_delegacion(
        [_parte(9, "Parte (COSTE DELEGACION)", est=3),
         _parte(11, "Parte (COSTE DELEGACION)")],
        2026, marca=MARCA, est_registro=EST, obra_cod="GG")
    assert isinstance(m, str) and "ambiguo" in m


# ------------------------------- R22 ------------------------------- #

def test_f053_r22_sin_partes_de_delegacion():
    normal = _parte(5, "Parte GASTOS GENERALES")
    deleg = _parte(9, "Parte (COSTE DELEGACION)")
    assert dl.sin_partes_de_delegacion([normal, deleg], MARCA,
                                       ano=2026) == [normal]


def test_f053_r22_el_unico_en_registro_era_de_delegacion():
    deleg = _parte(9, "Parte (COSTE DELEGACION)")
    cerrado = _parte(5, "Parte GASTOS GENERALES", est=3)
    abierto = _parte(6, "Parte GASTOS GENERALES")
    assert dl.solo_delegacion_en_registro([deleg, cerrado], MARCA, EST,
                                          ano=2026)
    assert not dl.solo_delegacion_en_registro([deleg, abierto], MARCA, EST,
                                              ano=2026)
    assert not dl.solo_delegacion_en_registro([cerrado], MARCA, EST,
                                              ano=2026)
    # El de delegación cerrado no deja «sin mensual»: se crea uno nuevo.
    assert not dl.solo_delegacion_en_registro(
        [_parte(9, "Parte (COSTE DELEGACION)", est=3)], MARCA, EST, ano=2026)


# --------------------------- R11, R12 ------------------------------ #

CODIGOS = ("CP.7", "CP.07")


def test_f053_r12_es_partida_de_delegacion_por_codigo_o_por_cuenta():
    def pv(cod, caa):
        return PartidaValida(ide=1, obride=2, cod=cod, res=None, es_hoja=True,
                             activa=True, caa_cod=caa)
    assert dl.es_partida_de_delegacion(pv("CP.7", None), CODIGOS, "CP0007")
    assert dl.es_partida_de_delegacion(pv("cp.07", None), CODIGOS, "CP0007")
    # La 0699: otro código, su cuenta.
    assert dl.es_partida_de_delegacion(pv("03.07", "0699.CP0007"), CODIGOS,
                                       "CP0007")
    assert not dl.es_partida_de_delegacion(pv("CI.1.1", "0699.CI0001"),
                                           CODIGOS, "CP0007")
    assert not dl.es_partida_de_delegacion(pv(None, None), CODIGOS, "CP0007")
    assert not dl.es_partida_de_delegacion(pv("03.07", "0699.CP0007"),
                                           CODIGOS, "")


def test_f053_r11_la_0699_por_cuenta():
    nodos = {1: _nodo(1, "03.07"), 2: _nodo(2, "CI.1.1")}
    p = dl.partida_de_delegacion(nodos, {1: "0699.CP0007", 2: "0699.CI0001"},
                                 CODIGOS, "CP0007", obra="0699")
    assert (p.paride, p.cod, p.metodo, p.origen) == (1, "03.07",
                                                     "delegacion", "03.07")


def test_f053_r11_la_0654b_por_codigo_sin_cuenta():
    nodos = {1: _nodo(1, "CP.7"), 2: _nodo(2, "CP", hoja=False)}
    p = dl.partida_de_delegacion(nodos, {}, CODIGOS, "CP0007", obra="0654-B")
    assert (p.paride, p.cod, p.res, p.metodo) == (
        1, "CP.7", "COSTES ESTRUCTURA. DELEGACIÓN", "delegacion")


def test_f053_r11_codigo_y_cuenta_de_la_misma_es_una():
    nodos = {1: _nodo(1, "CP.07")}
    p = dl.partida_de_delegacion(nodos, {1: "0725.CP0007"}, CODIGOS,
                                 "CP0007", obra="0725")
    assert p.paride == 1


def test_f053_r11_dos_candidatas_es_motivo():
    nodos = {1: _nodo(1, "CP.7"), 2: _nodo(2, "09.1")}
    m = dl.partida_de_delegacion(nodos, {2: "X.CP0007"}, CODIGOS, "CP0007",
                                 obra="0700")
    assert isinstance(m, str)
    assert "varias" in m and "0700" in m and "CP.7" in m and "CP.07" in m


def test_f053_r11_ninguna_es_motivo():
    nodos = {1: _nodo(1, "CI.1.1"), 2: _nodo(2, "CP.7", activa=False),
             3: _nodo(3, "CP.07", hoja=False)}
    m = dl.partida_de_delegacion(nodos, {}, CODIGOS, "CP0007", obra="GG")
    assert isinstance(m, str)
    assert "no tiene" in m and "GG" in m and "CP.7/CP.07" in m
