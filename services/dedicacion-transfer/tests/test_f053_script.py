# tests/test_f053_script.py
"""F-053 · T15: `prueba_escritura_porcentajes.py` para las MANUAL M1-M6.

- `delegacion --ano A`: SOLO LECTURA, tres lecturas parametrizadas (partes
  del año de la obra de delegación, sus líneas por parte, mes y recurso, y
  las `porcentajes:` de delegados del año); la obra es la de pruebas con
  OBRA_PRUEBAS_FORZAR salvo con --permitir-modo-real. No escribe.
- `--obra X --recurso N [--porcentaje P] [--registro R]`: una línea por
  recurso con la propuesta del transfer guardada como `propuesta_*`.

Sin red ni BBDD: cliente y pipeline falsos. `ide` inventados.
"""
from __future__ import annotations

import prueba_escritura_porcentajes as script
import pytest
from domain.models.registro_models import ObraEntrada

from tests.test_f053_pipeline import SettingsF053


class _Cli:
    """Lo que lee `fase_delegacion`: obras por código y `_read` anotado."""

    def __init__(self):
        self.lecturas: list[tuple[str, list]] = []
        self.pedidas: list[str] = []

    def obra_por_codigo(self, cod, empresa):
        self.pedidas.append(cod)
        return ObraEntrada(ide={"GG": 496, "0404": 404}[cod], codigo=cod,
                           empresa=empresa)

    def _read(self, sql, params):
        self.lecturas.append((sql, list(params)))
        if "FROM hmo JOIN con" in sql:
            return [{"ide": 109, "cod": "PT26/00109", "est": 1,
                     "res": "Parte GASTOS GENERALES (COSTE DELEGACION)",
                     "mes": 12, "fec": 20261231, "synckey": None},
                    {"ide": 429, "cod": "PT26/00429", "est": 1,
                     "res": "Parte GASTOS GENERALES", "mes": 11,
                     "fec": 20261130, "synckey": None}]
        if "GROUP BY" in sql:
            return [{"hmoide": 109, "mes": 11, "reside": 537, "lineas": 3,
                     "can": 0.6, "nuestras": 0}]
        return [{"n": 0}]

    def escribir(self, statements):             # pragma: no cover
        raise AssertionError("la fase delegacion no escribe")


@pytest.mark.parametrize("pruebas,real,obra", [
    (True, False, "0404"), (True, True, "GG"), (False, False, "GG")])
def test_f053_t15_delegacion_solo_lectura_y_parametrizada(
        capsys, pruebas, real, obra):
    cli = _Cli()
    script.fase_delegacion(cli, SettingsF053(pruebas=pruebas), 2026, real)
    assert cli.pedidas == [obra]
    partes, lineas, cuenta = cli.lecturas
    ide = {"GG": 496, "0404": 404}[obra]
    assert partes[1] == [ide, 2026, 35]
    assert "hmo.synckey AS synckey" in partes[0]
    assert lineas[1] == ["porcentajes:%", 109]          # solo el de la marca
    assert "GROUP BY h.hmoide, h.mes, h.reside" in lineas[0]
    assert cuenta[1] == [2026, "porcentajes:%", "99"]
    for sql, params in cli.lecturas:
        assert sql.count("?") == len(params)
        assert not any(p in sql for p in ("2026", "537", "'99'"))
    out = capsys.readouterr().out
    assert "de delegación (marca 'COSTE DELEGACI' o synckey del alta): 1" in out
    assert "DELEGACIÓN PT26/00109" in out
    assert "en 2026, en cualquier parte: 0" in out


def test_f053_t15_delegacion_apagada_no_lee(capsys):
    cli = _Cli()
    script.fase_delegacion(cli, SettingsF053(tipos=""), 2026, False)
    assert cli.lecturas == [] and cli.pedidas == []
    assert "apagada" in capsys.readouterr().out


class _Pipeline:
    def __init__(self):
        self.pedido = None

    def proponer(self, **kw):
        self.pedido = kw
        return {"ok": True,
                "propuestas": {"0": {"paride": 6947, "cod": "CP.7",
                                     "res": "DELEG", "metodo": "delegacion",
                                     "origen": "CP.7"},
                               "1": None},
                "motivos": {"1": "la obra 0694 no tiene ninguna partida"}}


def test_f053_t15_lineas_de_recursos_con_la_propuesta(capsys):
    pl = _Pipeline()
    pet = script._peticion_recursos(pl, "0694", [537, 538], 0.2, 993001,
                                    2026, 11)
    assert pl.pedido["obra"].codigo == "0694"
    assert [l["recurso_ide"] for l in pl.pedido["lineas"]] == [537, 538]
    a, b = pet["lineas"]
    assert (a.registro_id, a.recurso_ide, a.porcentaje, a.ano, a.mes) == (
        993001, 537, 0.2, 2026, 11)
    assert (a.propuesta_paride, a.propuesta_cod, a.propuesta_metodo,
            a.propuesta_origen) == (6947, "CP.7", "delegacion", "CP.7")
    assert (b.registro_id, b.propuesta_paride) == (993002, None)
    assert pet["obra"].codigo == "0694"
    out = capsys.readouterr().out
    assert "Propuesta recurso 537: CP.7 (delegacion)" in out
    assert "ninguna — la obra 0694 no tiene ninguna partida" in out


def test_f053_t15_propuesta_de_otra_empresa_para(capsys):
    class Otra(_Pipeline):
        def proponer(self, **kw):
            return {"ok": False, "error": "obra de otra empresa"}
    with pytest.raises(SystemExit, match="otra empresa"):
        script._peticion_recursos(Otra(), "0694", [537], 0.2, 993001,
                                  2026, 11)


@pytest.mark.parametrize("argv", [
    ["preflight", "--obra", "0694"],
    ["ejecutar", "--recurso", "537"],
    ["preflight", "--obra", "0694", "--obra", "0725", "--recurso", "537"],
    ["preflight", "--obra", "0694", "--recurso", "537", "--porcentaje", "20"],
    ["verificar", "--obra", "0694", "--recurso", "537",
     "--incidencia", "537:CIV:1:2"],
])
def test_f053_t15_argumentos_invalidos(monkeypatch, argv):
    monkeypatch.setattr("sys.argv", ["prueba_escritura_porcentajes.py",
                                     *argv])
    with pytest.raises(SystemExit) as e:
        script.main()
    assert e.value.code == 2


def test_f053_t15_rangos_de_registro():
    # Fuera de los de incidencias (9901xx-9912xx) y testigos (9902xx).
    assert script.REGISTRO_RECURSO == 993001
    assert script._id_de_prueba(12, 99) < script.REGISTRO_RECURSO
