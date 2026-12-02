# tests/test_f079_sql.py
"""F-079 · T2: `SigridWriteClient.posiciones_de_partes` (design §6).

- R14: las posiciones de los partes destino en UNA lectura agrupada
  (`hmoide IN`, trozos de `LOTE_PARAMETROS`), con `ide`, `pos`, `reside`,
  la hora y la `synckey`; cada parte pedido sale, vacío si no tiene líneas;
  medida como `posiciones_de_partes`. `max_pos` desaparece.
- R16: `truncated` o un fallo de la lectura suben como excepción.

Sin red ni BBDD: `_read` (o `httpx.post`) sustituido por un doble.
"""
from __future__ import annotations

import pytest
from domain.models.registro_models import PosicionLinea
from infrastructure.sigrid import sigrid_write_client as mod
from infrastructure.sigrid.sigrid_write_client import (
    LOTE_PARAMETROS,
    SigridWriteClient,
    medir_lecturas,
)

SQL = ("SELECT hmores.hmoide AS hmoide, hmores.ide AS ide, "
       "hmores.pos AS pos, hmores.reside AS reside, auxhor.cod AS hora, "
       "hmores.synckey AS synckey FROM hmores "
       "LEFT JOIN auxhor ON auxhor.ide = hmores.horide "
       "WHERE hmores.hmoide IN ({marcas})")


class _Falso:
    def __init__(self, filas: list[dict] | None = None) -> None:
        self.filas = filas or []
        self.llamadas: list[tuple[str, list]] = []

    def __call__(self, sql: str, params: list) -> list[dict]:
        self.llamadas.append((sql, list(params)))
        return [dict(f) for f in self.filas
                if int(f["hmoide"]) in set(params)]


def _cliente(falso=None) -> SigridWriteClient:
    cli = SigridWriteClient(base_url="http://sigrid.invalid",
                            function_key="sin-clave", database="ruesma")
    if falso is not None:
        cli._read = falso                    # type: ignore[method-assign]
    return cli


def _fila(hmoide, ide, pos, reside, hora, synckey) -> dict:
    return {"hmoide": hmoide, "ide": ide, "pos": pos, "reside": reside,
            "hora": hora, "synckey": synckey}


# ================================ R14 ==================================== #

def test_f079_r14_un_in_con_los_partes_parametrizados():
    falso = _Falso()
    _cliente(falso).posiciones_de_partes([778, 777, 778, None, 0])
    [(sql, params)] = falso.llamadas
    assert " ".join(sql.split()) == SQL.format(marcas="?,?")
    assert params == [777, 778]


def test_f079_r14_mapea_cada_fila_y_cada_parte_pedido_sale():
    falso = _Falso([
        _fila(777, 5001, 64, 200, " MENC ", " porcentajes:1 "),
        _fila(777, "5002", "128", "10", "OTEL", "porcentajes:vin:1:10"),
        _fila(777, 5003, None, None, None, None),
        _fila(777, 5004, 192, 300, "", "  "),
        _fila(779, 5005, 64, 400, "MJEFO", None),
    ])
    assert _cliente(falso).posiciones_de_partes(["777", 778, 779]) == {
        777: [PosicionLinea(777, 5001, 64, 200, "MENC", "porcentajes:1"),
              PosicionLinea(777, 5002, 128, 10, "OTEL",
                            "porcentajes:vin:1:10"),
              PosicionLinea(777, 5003, 0, 0, None, None),
              PosicionLinea(777, 5004, 192, 300, None, None)],
        778: [],
        779: [PosicionLinea(779, 5005, 64, 400, "MJEFO", None)]}


def test_f079_r14_en_trozos_de_lote_parametros():
    partes = list(range(1, LOTE_PARAMETROS + 3))
    falso = _Falso([_fila(LOTE_PARAMETROS + 2, 9, 64, 1, "MENC", None)])
    out = _cliente(falso).posiciones_de_partes(reversed(partes))
    assert [p for _, p in falso.llamadas] == [
        partes[:LOTE_PARAMETROS], partes[LOTE_PARAMETROS:]]
    assert " ".join(falso.llamadas[1][0].split()) == SQL.format(
        marcas="?,?")
    assert sorted(out) == partes
    assert out[LOTE_PARAMETROS + 2] == [
        PosicionLinea(LOTE_PARAMETROS + 2, 9, 64, 1, "MENC", None)]


def test_f079_r14_sin_partes_no_lee():
    falso = _Falso()
    assert _cliente(falso).posiciones_de_partes([]) == {}
    assert _cliente(falso).posiciones_de_partes([None, 0]) == {}
    assert falso.llamadas == []


def test_f079_r14_medida_con_su_nombre():
    with medir_lecturas() as m:
        _cliente(_Falso([_fila(7, 1, 64, 1, "MENC", None)])
                 ).posiciones_de_partes([7])
    assert [(l.nombre, l.filas) for l in m.lecturas] == [
        ("posiciones_de_partes", 1)]


def test_f079_r14_max_pos_ya_no_existe():
    assert not hasattr(SigridWriteClient, "max_pos")


# ================================ R16 ==================================== #

class _Respuesta:
    def __init__(self, cuerpo: dict, status: int = 200) -> None:
        self.status_code = status
        self._cuerpo = cuerpo
        self.text = str(cuerpo)

    def json(self) -> dict:
        return self._cuerpo


@pytest.mark.parametrize("cuerpo, status", [
    ({"ok": True, "columns": ["HMOIDE", "IDE", "POS", "RESIDE", "HORA",
                              "SYNCKEY"],
      "rows": [[777, 1, 64, 200, "MENC", None]], "truncated": True}, 200),
    ({"ok": False, "error": "x"}, 200),
    ({"ok": False}, 500),
])
def test_f079_r16_truncada_o_fallida_sube(monkeypatch, cuerpo, status):
    monkeypatch.setattr(mod.httpx, "post",
                        lambda url, **kw: _Respuesta(cuerpo, status))
    with medir_lecturas() as m, pytest.raises(RuntimeError):
        _cliente().posiciones_de_partes([777])
    assert [(l.nombre, l.filas) for l in m.lecturas] == [
        ("posiciones_de_partes", None)]
