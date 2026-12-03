# tests/test_f079_posiciones.py
"""F-079 · T1: la `pos` de lo que se inserta, funciones puras
(`application/services/posiciones.py`; design §2 y §4).

- R1: un bloque por persona; ninguna línea nueva de otra persona entre dos
  de la misma.
- R2: dentro del bloque, el orden de sus claves.
- R3: los bloques que van al final, por el nombre de su persona
  (mayúsculas, sin tildes); los sin nombre, detrás, por `recurso_ide`.
- R4: con ancla y hueco, el bloque en el hueco, repartido.
- R5: sin ancla, ancla última o sin sitio, el bloque entero al final, con
  `PASO_POS`.
- R6: la reserva de los vinculados detrás de cada titular.
- R7: el ancla del titular (fase V).
- R8: `pos` enteras, > 0 y distintas de las del parte.
- R9: cada parte, por separado.

Sin red ni BBDD; los `ide` son inventados.
"""
from __future__ import annotations

import ast
import dataclasses
from pathlib import Path

import pytest
from application.services import posiciones as mod
from application.services.posiciones import (
    PREFIJO_NUESTRA,
    Bloque,
    ancla_persona,
    ancla_titular,
    clave_persona,
    colocar,
)
from domain.models.registro_models import PosicionLinea

PASO = 64


def _l(pos: int, *, reside: int = 900, hora: str | None = "HLPE",
       synckey: str | None = None, ide: int | None = None,
       hmoide: int = 777) -> PosicionLinea:
    return PosicionLinea(hmoide=hmoide, ide=ide if ide is not None else pos,
                         pos=pos, reside=reside, hora_codigo=hora,
                         synckey=synckey)


def _b(*claves: str, orden: tuple = (0, "A", 1), ancla: int | None = None,
       reserva: dict[str, int] | None = None) -> Bloque:
    return Bloque(orden=orden, ancla=ancla, claves=tuple(claves),
                  reserva=dict(reserva or {}))


# =========================== el módulo, puro ============================ #

def test_f079_posiciones_no_lee_ni_importa_infraestructura():
    arbol = ast.parse(Path(mod.__file__).read_text(encoding="utf-8"))
    importados = {n.module or "" for n in ast.walk(arbol)
                  if isinstance(n, ast.ImportFrom)}
    importados |= {a.name for n in ast.walk(arbol)
                   if isinstance(n, ast.Import) for a in n.names}
    assert not any(i.startswith(("infrastructure", "httpx", "requests"))
                   for i in importados), importados


def test_f079_prefijo_es_el_de_las_nuestras():
    from infrastructure.sigrid.sigrid_write_client import (
        PREFIJO_SYNCKEY,
        synckey_de,
    )
    assert PREFIJO_NUESTRA == PREFIJO_SYNCKEY == "porcentajes:"
    assert synckey_de(1).startswith(PREFIJO_NUESTRA)


# ======================== R3 · clave de la persona ======================= #

def test_f079_r8_bloque_y_posicion_son_inmutables():
    """Las líneas leídas se comparten entre los bloques de un parte y entre
    las dos fases: ni ellas ni los bloques pueden cambiar por el camino
    (campaña de mutación, supervivientes `frozen=True` → `False`)."""
    linea = PosicionLinea(hmoide=777, ide=1, pos=64, reside=200,
                          hora_codigo="MENC", synckey=None)
    bloque = Bloque(orden=(0, "A", 200), ancla=64, claves=("porcentajes:1",))
    with pytest.raises(dataclasses.FrozenInstanceError):
        linea.pos = 128
    with pytest.raises(dataclasses.FrozenInstanceError):
        bloque.ancla = None


def test_f079_r3_clave_con_nombre_mayusculas_sin_tildes_ni_espacios():
    assert clave_persona("  Núñez Ávila, José ", 7) == (
        0, "NUNEZ AVILA, JOSE", 7)
    assert clave_persona("muñoz", "8") == (0, "MUNOZ", 8)


@pytest.mark.parametrize("nombre", [None, "", "   "])
def test_f079_r3_clave_sin_nombre_va_detras(nombre):
    assert clave_persona(nombre, 7) == (1, "", 7)


def test_f079_r3_orden_alfabetico_sin_tildes_y_sin_nombre_detras():
    personas = [("ZAPATA", 1), (None, 3), ("Álvarez", 9), ("BUENO", 2),
                ("", 2), ("alvarez", 4)]
    ordenadas = sorted(personas, key=lambda p: clave_persona(*p))
    assert ordenadas == [("alvarez", 4), ("Álvarez", 9), ("BUENO", 2),
                         ("ZAPATA", 1), ("", 2), (None, 3)]


# =================== R4, R5 · el ancla de la persona (T) ================== #

def test_f079_r4_ancla_persona_cuenta_m_nuestras_y_sus_vinculados():
    lineas = [
        _l(100, reside=200, hora="MENC"),                       # sí: M*
        _l(150, reside=200, hora="CIV",
           synckey="porcentajes:inc:7:ini"),                   # sí: nuestra
        _l(170, reside=10, hora="OTEL",
           synckey="porcentajes:vin:1:10"),                    # sí: su vin
        _l(300, reside=200, hora="HLPE"),                       # diaria
        _l(310, reside=200, hora="CIV"),                        # CI* ajena
        _l(320, reside=200, hora="HEGR", synckey="partes:9:1"),  # de partes
        _l(400, reside=10, hora="OTEL",
           synckey="porcentajes:vin:9:10"),                    # de otro
        _l(500, reside=400, hora="MJEFO"),                      # otra persona
        _l(510, reside=400, hora="OTEL",
           synckey="porcentajes:vin:11:10"),                   # vin de 11
    ]
    assert ancla_persona(lineas, recurso_ide=200, registros={1, 2}) == 170


@pytest.mark.parametrize("linea", [
    _l(80, reside=200, hora="MENC"),
    _l(80, reside=200, hora="OTEL", synckey="porcentajes:2"),
    _l(80, reside=10, hora="OTEL", synckey="porcentajes:vin:2:10"),
])
def test_f079_r4_cada_criterio_del_ancla_basta_solo(linea):
    assert ancla_persona([_l(40), linea, _l(900)], recurso_ide=200,
                         registros={2}) == 80


@pytest.mark.parametrize("linea", [
    _l(80, reside=200, hora="HLPE"),
    _l(80, reside=200, hora=None),
    _l(80, reside=200, hora="CIZ", synckey="partes:1"),
    _l(80, reside=201, hora="MENC"),
    _l(80, reside=201, hora="OTEL", synckey="porcentajes:5"),
    _l(80, reside=10, hora="OTEL", synckey="porcentajes:vin:22:10"),
    _l(80, reside=10, hora="OTEL", synckey="porcentajes:vin:2"),
])
def test_f079_r5_sin_ancla_si_nada_es_de_la_persona(linea):
    assert ancla_persona([linea], recurso_ide=200, registros={2}) is None


def test_f079_r5_sin_registros_solo_cuentan_las_de_su_recurso():
    lineas = [_l(80, reside=200, hora="MENC"),
              _l(90, reside=10, synckey="porcentajes:vin:2:10")]
    assert ancla_persona(lineas, recurso_ide=200, registros=set()) == 80
    assert ancla_persona([], recurso_ide=200, registros={2}) is None


# ===================== R7 · el ancla del titular (V) ===================== #

def test_f079_r7_ancla_titular_su_linea_y_sus_vinculados():
    lineas = [
        _l(40, ide=6001, reside=200, hora="MENC", synckey="partes:1"),
        _l(60, reside=10, synckey="porcentajes:vin:1:10"),
        _l(90, reside=11, synckey="porcentajes:vin:1:11"),
        _l(500, reside=10, synckey="porcentajes:vin:11:10"),
        _l(510, reside=400, hora="MJEFO", synckey="porcentajes:12"),
        _l(520, reside=200, hora="MENC"),
        _l(530, reside=200, hora="CIV", synckey="porcentajes:inc:4:ini"),
    ]
    assert ancla_titular(lineas, registro_id=1, titular_ide=6001) == 90


@pytest.mark.parametrize("linea, titular_ide", [
    (_l(80, ide=6001, reside=200, hora="MENC", synckey="partes:1"), 6001),
    (_l(80, ide=6002, reside=200, hora="MENC", synckey="porcentajes:1"),
     None),
    (_l(80, ide=6003, reside=10, synckey="porcentajes:vin:1:10"), None),
])
def test_f079_r7_cada_criterio_del_ancla_titular_basta_solo(linea,
                                                            titular_ide):
    otras = [_l(40, ide=1), _l(900, ide=2)]
    assert ancla_titular([otras[0], linea, otras[1]], registro_id=1,
                         titular_ide=titular_ide) == 80


@pytest.mark.parametrize("linea", [
    _l(80, ide=6001, reside=200, hora="MENC", synckey="porcentajes:11"),
    _l(80, ide=6002, reside=200, hora="MENC", synckey="porcentajes:1:x"),
    _l(80, ide=6003, reside=10, synckey="porcentajes:vin:11:10"),
    _l(80, ide=6004, reside=200, hora="MENC"),
])
def test_f079_r7_sin_ancla_titular(linea):
    assert ancla_titular([linea], registro_id=1, titular_ide=None) is None
    assert ancla_titular([linea], registro_id=1, titular_ide=7) is None


# ======================== R5 · al final, con paso ======================== #

def test_f079_r5_parte_vacio_desde_cero_con_paso():
    assert colocar([], [_b("a", "b")], PASO) == {"a": 64, "b": 128}
    assert colocar([], [_b("a", "b")], 10) == {"a": 10, "b": 20}


def test_f079_r5_al_final_tras_la_mayor_pos_del_parte():
    lineas = [_l(64), _l(320), _l(128)]
    assert colocar(lineas, [_b("a", "b")], PASO) == {"a": 384, "b": 448}


def test_f079_r5_al_final_la_reserva_no_cambia_el_paso():
    """Detrás de cada titular quedan `paso - 1` huecos para sus vinculados."""
    assert colocar([_l(64)], [_b("t1", "t2", reserva={"t1": 3})],
                   PASO) == {"t1": 128, "t2": 192}


def test_f079_r5_ancla_ultima_del_parte_va_al_final():
    lineas = [_l(64), _l(500, reside=200, hora="MENC")]
    assert colocar(lineas, [_b("a", ancla=500)], PASO) == {"a": 564}


def test_f079_r5_sin_sitio_en_el_hueco_el_bloque_entero_al_final():
    lineas = [_l(100), _l(102), _l(640)]
    # Dos elementos entre 100 y 102: 2 // 3 = 0, no caben.
    assert colocar(lineas, [_b("a", "b", ancla=100)], PASO) == {
        "a": 704, "b": 768}


def test_f079_r5_el_bloque_no_se_parte_aunque_quepa_uno():
    lineas = [_l(100), _l(103), _l(640)]
    # Uno cabría (3 // 2 = 1); tres, no (3 // 4 = 0): todo al final.
    assert colocar(lineas, [_b("a", "b", "c", ancla=100)], PASO) == {
        "a": 704, "b": 768, "c": 832}


# ========================= R4 · en el hueco ============================== #

def test_f079_r4_un_elemento_con_hueco_grande_a_un_paso_del_ancla():
    assert colocar([_l(100), _l(400)], [_b("a", ancla=100)], PASO) == {
        "a": 164}


def test_f079_r4_un_elemento_en_hueco_pequeno_cae_en_el_punto_medio():
    assert colocar([_l(100), _l(164)], [_b("a", ancla=100)], PASO) == {
        "a": 132}
    assert colocar([_l(100), _l(103)], [_b("a", ancla=100)], PASO) == {
        "a": 101}


def test_f079_r4_varios_repartidos_a_partes_iguales():
    # 3 elementos entre 100 y 200: paso 100 // 4 = 25.
    assert colocar([_l(100), _l(200)], [_b("a", "b", "c", ancla=100)],
                   PASO) == {"a": 125, "b": 150, "c": 175}


def test_f079_r4_justo_cabe_con_paso_uno():
    assert colocar([_l(100), _l(103)], [_b("a", "b", ancla=100)], PASO) == {
        "a": 101, "b": 102}


def test_f079_r4_la_siguiente_es_la_menor_pos_por_encima_del_ancla():
    lineas = [_l(900), _l(50), _l(300), _l(100), _l(200)]
    # Siguiente 200: 100 // 2 = 50, por debajo del paso.
    assert colocar(lineas, [_b("a", ancla=100)], PASO) == {"a": 150}
    # Con una línea igual al ancla, la siguiente sigue siendo 200.
    assert colocar([*lineas, _l(100)], [_b("a", "b", "c", ancla=100)],
                   PASO) == {"a": 125, "b": 150, "c": 175}


def test_f079_r4_el_ancla_cero_tambien_es_ancla():
    assert colocar([_l(0), _l(1000)], [_b("a", ancla=0)], PASO) == {"a": 64}


# ============================= R6 · reserva ============================== #

def test_f079_r6_reserva_detras_de_cada_titular():
    # Pesos 3 (a, con 2 vinculados) y 1 (b): 300 // 5 = 60.
    pos = colocar([_l(100), _l(400)],
                  [_b("a", "b", ancla=100, reserva={"a": 2})], PASO)
    assert pos == {"a": 160, "b": 340}
    # Tras «a» caben sus 2 vinculados: a < a+60 < a+120 < b.


def test_f079_r6_la_reserva_cuenta_para_saber_si_cabe():
    # Sin reserva, dos caben en 100..103 (3 // 3 = 1); con la de «a», no.
    lineas = [_l(100), _l(103), _l(640)]
    assert colocar(lineas, [_b("a", "b", ancla=100)], PASO) == {
        "a": 101, "b": 102}
    assert colocar(lineas, [_b("a", "b", ancla=100, reserva={"a": 1})],
                   PASO) == {"a": 704, "b": 768}


def test_f079_r6_reserva_del_ultimo_deja_sitio_hasta_la_siguiente():
    pos = colocar([_l(100), _l(200)],
                  [_b("a", "b", ancla=100, reserva={"b": 2})], PASO)
    # Pesos 1 y 3: 100 // 5 = 20; b + 3 * 20 = 200 cabe justo.
    assert pos == {"a": 120, "b": 140}


# ===================== R1, R2, R3 · varios bloques ======================= #

def test_f079_r3_los_bloques_al_final_en_su_orden_no_en_el_de_llegada():
    bloques = [_b("z1", "z2", orden=clave_persona("Zapata", 1)),
               _b("s1", orden=clave_persona(None, 2)),
               _b("a1", "a2", orden=clave_persona("Álvarez", 9))]
    assert colocar([_l(64)], bloques, PASO) == {
        "a1": 128, "a2": 192, "z1": 256, "z2": 320, "s1": 384}


def test_f079_r2_dentro_del_bloque_el_orden_de_sus_claves():
    pos = colocar([], [_b("t", "inc:ini", "inc:fin", "cierre")], PASO)
    assert sorted(pos, key=pos.get) == ["t", "inc:ini", "inc:fin", "cierre"]


def test_f079_r1_lo_asignado_cuenta_como_ocupado_para_el_siguiente():
    """A va al final (sin ancla) antes que B, cuyo ancla era la última:
    ahora B tiene siguiente (lo de A) y cabe en el hueco."""
    lineas = [_l(64), _l(500, reside=400, hora="MJEFO")]
    bloques = [_b("a1", "a2", orden=(0, "A", 1)),
               _b("b1", orden=(0, "B", 2), ancla=500)]
    assert colocar(lineas, bloques, PASO) == {"a1": 564, "a2": 628,
                                               "b1": 532}


def test_f079_r1_dos_anclas_iguales_no_se_intercalan():
    lineas = [_l(100, ide=1), _l(100, ide=2), _l(400)]
    bloques = [_b("x1", "x2", orden=(0, "X", 1), ancla=100),
               _b("y1", "y2", orden=(0, "Y", 2), ancla=100)]
    pos = colocar(lineas, bloques, PASO)
    assert pos == {"x1": 164, "x2": 228, "y1": 121, "y2": 142}
    x = sorted([pos["x1"], pos["x2"]])
    y = sorted([pos["y1"], pos["y2"]])
    assert y[-1] < x[0] or x[-1] < y[0]


def test_f079_r1_al_final_tras_lo_ya_puesto_al_final():
    bloques = [_b("a", orden=(0, "A", 1)), _b("b", "c", orden=(0, "B", 2))]
    assert colocar([_l(64)], bloques, PASO) == {"a": 128, "b": 192,
                                                 "c": 256}


def test_f079_r1_bloque_vacio_no_mueve_el_final():
    bloques = [_b(orden=(0, "A", 1)), _b("b", orden=(0, "B", 2))]
    assert colocar([_l(64)], bloques, PASO) == {"b": 128}
    assert colocar([_l(64)], [], PASO) == {}


# ============================ R8 · únicas, > 0 =========================== #

def test_f079_r8_unicas_enteras_mayores_que_cero_y_ninguna_leida():
    lineas = [_l(10), _l(11), _l(64), _l(65), _l(130), _l(131)]
    bloques = [_b("a", "b", orden=(0, "A", 1), ancla=10),
               _b("c", orden=(0, "B", 2), ancla=65),
               _b("d", orden=(0, "C", 3), ancla=131),
               _b("e", "f", orden=(0, "D", 4))]
    pos = colocar(lineas, bloques, PASO)
    valores = list(pos.values())
    leidas = {l.pos for l in lineas}
    assert all(type(p) is int and p > 0 for p in valores)
    assert len(set(valores)) == len(valores) == 6
    assert not leidas & set(valores)


def test_f079_r8_parte_con_pos_negativas_empieza_en_cero():
    assert colocar([_l(-500), _l(-10)], [_b("a")], PASO) == {"a": 64}


def test_f079_r8_ancla_negativa_va_al_final():
    lineas = [_l(-200, reside=200, hora="MENC"), _l(64)]
    assert colocar(lineas, [_b("a", ancla=-200)], PASO) == {"a": 128}


# ======================== R9 · cada parte, aparte ======================== #

def test_f079_r9_cada_parte_con_su_final_y_sus_anclas():
    obra = [_l(64, hmoide=1), _l(128, hmoide=1)]
    postventa = [_l(1000, hmoide=2), _l(2000, hmoide=2)]
    bloque = [_b("a", ancla=1000)]
    assert colocar(obra, bloque, PASO) == {"a": 192}
    assert colocar(postventa, bloque, PASO) == {"a": 1064}
    assert colocar(obra, bloque, PASO) == {"a": 192}
