# application/services/delegacion.py
"""F-053 · Los delegados y su parte de GASTOS GENERALES del año (reglas
puras; ARCHITECTURE.md#regla-delegacion).

Módulo PURO: sin I/O, sin cliente. Los ajustes llegan como datos
(`ajustes_de`) y lo leído de Sigrid como modelos del dominio.

- Un **delegado** es un recurso cuyo tipo (`auxrestip.cod`) está en
  `DELEGADO_TIPOS` (D1): `es_delegado`, `tipo_de`.
- El **parte de delegación del año** es el parte de trabajo de obra de la
  obra `DELEGACION_OBRA_COD` con `hmo.ano` del año y la marca en su
  descripción, o la `hmo.synckey` del alta del transfer de ese año aunque
  se haya renombrado, en cualquier mes (D2, D2 bis): `es_de_delegacion`,
  `parte_de_delegacion` (destino, alta o motivo, R5, R8). Los demás no lo
  ven (`sin_partes_de_delegacion`, R22).
- La **partida de delegación** de una obra es su hoja activa con código en
  `DELEGACION_PARTIDAS` o cuenta de subcuenta `DELEGACION_SUBCUENTA`, única
  (D4): `es_partida_de_delegacion` (al registrar, R12) y
  `partida_de_delegacion` (la propuesta, R10, R11).

Reutiliza `cuenta_analitica.subcuenta` y `text_match.normalize_code`, que
solo se importan (son copias de `partes` y no cambian).
"""
from __future__ import annotations

import unicodedata
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from domain.models.registro_models import (
    HoraRecurso,
    ParteDestino,
    ParteSigrid,
    PartidaValida,
)

from application.services.cuenta_analitica import subcuenta
from application.services.estado_parte import MOTIVO_PARTE_CERRADO
from application.services.propuesta_partida import Propuesta
from application.services.text_match import normalize_code

#: Lo que cabe de la descripción en `con.res` del alta (`desc[:128]`,
#: como el alta de `partes`): la marca tiene que caer dentro (review B5).
LARGO_RES_PARTE = 128

#: El método de la propuesta de un delegado (R10, R14).
METODO_DELEGACION = "delegacion"
#: Mes del `hmo` del parte de delegación que crea el transfer (D3).
MES_PARTE_DELEGACION = 12
#: `hmo.synckey` del parte que crea el transfer (R5); `{ano}`.
SYNCKEY_PARTE_DELEGACION = "porcentajes:delegacion:{ano}"

# Motivos y avisos. Todos caben en los 300 caracteres de `sigrid_motivo`.
#: R8: el parte de delegación del año no está En registro.
MOTIVO_PARTE_CERRADO_DELEG = (
    MOTIVO_PARTE_CERRADO + ": el parte de delegación {cod} de {ano} "
    "({estado}) no está En registro; las líneas de los delegados no se "
    "registran ni van a un complementario")
#: R8: varios partes de delegación del año: no se elige ninguno.
MOTIVO_PARTE_AMBIGUO = (
    "parte de delegación ambiguo: la obra {obra} tiene {n} partes de "
    "delegación de {ano} ({cods}); no se registra en ninguno")
#: R11: la obra no tiene partida de delegación, o tiene varias.
MOTIVO_SIN_PARTIDA_DELEG = (
    "la obra {obra} {que} de delegación ({codigos} o cuenta {subcuenta}): "
    "no hay propuesta")
#: R12: la partida definida de un delegado no es de delegación.
MOTIVO_PARTIDA_NO_DELEGACION = (
    "la partida {cod} no es la partida de delegación ({codigos} o cuenta "
    "{subcuenta}) de la obra {obra}: no se escribe; elige su partida de "
    "delegación")
#: R22: el único parte En registro del periodo era el de delegación.
MOTIVO_SIN_MENSUAL = (
    "el único parte En registro de la obra {obra} en {mes:02d}/{ano} es el "
    "de delegación {cod}: no se registra en él ni se crea otro; pide a "
    "Administración el parte mensual")
#: La empresa no tiene la obra de delegación del ajuste.
MOTIVO_SIN_OBRA_DELEG = (
    "la obra de delegación {cod} no existe en la empresa {empresa}: las "
    "líneas de los delegados no se registran")
#: R5: el año no tiene parte de delegación: el ejecutar lo crea.
AVISO_ALTA_DELEGACION = (
    "la obra {obra} no tiene parte de delegación de {ano}: se creará {cod} "
    "(«{descripcion}») antes de las líneas")
#: R13: delegado sin partida definida (Regla C, a confirmar).
AVISO_SIN_PARTIDA_DELEG = (
    "delegado sin partida de delegación elegida ni propuesta: no se escribe "
    "sin confirmarlo; confirmado, va al parte de delegación sin partida")


@dataclass(frozen=True)
class AjustesDelegacion:
    """Los ajustes de F-053 ya limpios (`config/settings.py`, design §4)."""
    tipos: frozenset[str]
    obra_cod: str
    marca: str
    descripcion: str
    partidas: tuple[str, ...]
    subcuenta: str


def lista(texto: str | None) -> tuple[str, ...]:
    """Los valores de una variable por comas, sin espacios ni vacíos."""
    return tuple(x.strip() for x in (texto or "").split(",") if x.strip())


def _plano(texto: str | None) -> str:
    """Mayúsculas, sin tildes y con los espacios juntos (`con.res` tiene
    intercalación `CI_AS`: aquí se compara igual con y sin tilde)."""
    nfd = unicodedata.normalize("NFD", texto or "")
    sin = "".join(c for c in nfd if unicodedata.category(c) != "Mn")
    return " ".join(sin.upper().split())


def es_parte_de_delegacion(res: str | None, marca: str | None) -> bool:
    """D2: la descripción del parte contiene la marca (las dos en
    mayúsculas y sin tildes). Sin marca, ninguno lo es."""
    m = _plano(marca)
    return bool(m) and m in _plano(res)


def es_de_delegacion(p: ParteSigrid, marca: str | None, ano: int) -> bool:
    """D2, D2 bis (R7): el parte, de `hmo.ano` = `ano`, es de delegación si
    su descripción lleva la marca o si su `hmo.synckey` es la del alta del
    transfer de ESE año (la de otro año no cuenta)."""
    return (es_parte_de_delegacion(p.res, marca)
            or (p.synckey or "").strip()
            == SYNCKEY_PARTE_DELEGACION.format(ano=int(ano)))


def config_incompleta(tipos: str | None, obra: str | None,
                      marca: str | None,
                      descripcion: str | None) -> str | None:
    """R3: por qué la configuración no deja arrancar, o None. Sin tipos,
    F-053 está apagada y no se exige nada."""
    if not lista(tipos):
        return None
    for nombre, valor in (("DELEGACION_OBRA_COD", obra),
                          ("DELEGACION_PARTE_MARCA", marca),
                          ("DELEGACION_PARTE_DESCRIPCION", descripcion)):
        if not (valor or "").strip():
            return f"F-053: DELEGADO_TIPOS sin {nombre}"
    if not es_parte_de_delegacion(descripcion, marca):
        return ("F-053: DELEGACION_PARTE_DESCRIPCION no contiene la marca "
                "DELEGACION_PARTE_MARCA: el parte creado no se reconocería")
    if not es_parte_de_delegacion(descripcion[:LARGO_RES_PARTE], marca):
        return ("F-053: la marca DELEGACION_PARTE_MARCA tiene que estar en "
                f"los primeros {LARGO_RES_PARTE} caracteres de "
                "DELEGACION_PARTE_DESCRIPCION: el alta la recorta y el parte "
                "creado no se reconocería")
    return None


def ajustes_de(settings) -> AjustesDelegacion | None:
    """Los ajustes de F-053 o None si está apagada (`DELEGADO_TIPOS` vacío o
    unos ajustes sin la clave, R2)."""
    tipos = frozenset(t.upper() for t in lista(
        getattr(settings, "delegado_tipos", "")))
    if not tipos:
        return None
    return AjustesDelegacion(
        tipos=tipos,
        obra_cod=(settings.delegacion_obra_cod or "").strip(),
        marca=(settings.delegacion_parte_marca or "").strip(),
        descripcion=(settings.delegacion_parte_descripcion or "").strip(),
        partidas=lista(settings.delegacion_partidas),
        subcuenta=(settings.delegacion_subcuenta or "").strip())


def marca_de(settings) -> str | None:
    """R23: la marca con la que el cliente lee las líneas mensuales del
    parte de delegación; None con F-053 apagada (la lectura de siempre)."""
    a = ajustes_de(settings)
    return a.marca if a is not None else None


# ----------------------------- delegado ----------------------------- #

def tipo_de(horas: dict[int, list[HoraRecurso]], recurso) -> str | None:
    """R1: el tipo del recurso según su lectura de horas (todas las filas
    del recurso traen el mismo); None si no lo trae."""
    if not recurso:
        return None
    return next((h.tipo_cod for h in horas.get(int(recurso), [])
                 if h.tipo_cod), None)


def es_delegado(tipo_cod: str | None, tipos: frozenset[str]) -> bool:
    """R1: el tipo del recurso está en `DELEGADO_TIPOS`."""
    return (tipo_cod or "").strip().upper() in tipos


# ------------------------------ el parte ------------------------------ #

def sin_partes_de_delegacion(partes: Iterable[ParteSigrid], marca: str, *,
                             ano: int) -> list[ParteSigrid]:
    """R22: los partes del periodo (de `hmo.ano` = `ano`) que puede elegir
    una línea que no es de delegado (`elegir_parte`, que no cambia)."""
    return [p for p in partes if not es_de_delegacion(p, marca, ano)]


def solo_delegacion_en_registro(partes: Iterable[ParteSigrid], marca: str,
                                est_registro: int, *, ano: int) -> bool:
    """R22: el único En registro del periodo era el de delegación: las
    líneas que no son de delegado se omiten (`MOTIVO_SIN_MENSUAL`) sin
    alta."""
    abiertos = [p for p in partes if p.est == est_registro]
    return bool(abiertos) and all(es_de_delegacion(p, marca, ano)
                                  for p in abiertos)


def parte_de_delegacion(
    partes_del_ano: Iterable[ParteSigrid], ano: int, *, marca: str,
    est_registro: int, obra_cod: str | None = None,
    nombre_estado: Callable[[int | None], str] = lambda e: f"estado {e}",
) -> ParteDestino | str:
    """R5, R8: el parte de delegación del año entre los partes del año de la
    obra de delegación: el único con la marca o la `synckey` del alta de
    ese año (D2 bis), En registro, es el destino;
    ninguno, uno nuevo (`existe=False`, se crea, R5); cerrado o varios, el
    motivo de omisión. Nunca «el primero»."""
    suyos = sorted((p for p in partes_del_ano
                    if es_de_delegacion(p, marca, ano)),
                   key=lambda p: p.ide)
    if len(suyos) > 1:
        return MOTIVO_PARTE_AMBIGUO.format(
            obra=obra_cod, n=len(suyos), ano=ano,
            cods=", ".join(str(p.cod) for p in suyos))
    if not suyos:
        return ParteDestino(ano=int(ano), mes=MES_PARTE_DELEGACION,
                            obra_cod=obra_cod, existe=False, delegacion=True)
    p = suyos[0]
    if p.est != est_registro:
        return MOTIVO_PARTE_CERRADO_DELEG.format(
            cod=p.cod, ano=ano, estado=nombre_estado(p.est))
    return ParteDestino(ano=int(ano), mes=MES_PARTE_DELEGACION,
                        obra_cod=obra_cod, existe=True, ide=int(p.ide),
                        cod=p.cod, estado=p.est, del_periodo=[p],
                        delegacion=True)


# ----------------------------- la partida ----------------------------- #

def _codigos(codigos: Iterable[str]) -> set[str]:
    return {normalize_code(c) for c in codigos if normalize_code(c)}


def _por_cuenta(caa_cod: str | None, sub: str) -> bool:
    buscada = (sub or "").strip().upper()
    return bool(buscada) and (subcuenta(caa_cod) or "").upper() == buscada


def es_partida_de_delegacion(p: PartidaValida, codigos: Iterable[str],
                             sub: str) -> bool:
    """R12 (D4): la partida tiene uno de los códigos de delegación o una
    cuenta con la subcuenta de delegación. Que sea hoja activa de su obra
    lo mira `PartidaValida.vale_en`."""
    return (normalize_code(p.cod) in _codigos(codigos)
            or _por_cuenta(p.caa_cod, sub))


def partida_de_delegacion(nodos: dict, cuentas: dict[int, str | None],
                          codigos: Iterable[str], sub: str, *,
                          obra: str | None) -> Propuesta | str:
    """R10, R11 (D4): la propuesta de un delegado: la hoja activa del
    presupuesto (`nodos`) con un código de delegación o cuya cuenta
    (`cuentas`, por `ide` de partida) tiene la subcuenta, si es UNA; si no
    hay ninguna o hay varias, el motivo, que nombra los códigos y la obra."""
    cods = _codigos(codigos)
    codigos = tuple(codigos)
    candidatas = sorted(
        (n for n in nodos.values()
         if n.es_hoja and n.activa
         and (normalize_code(n.cod) in cods
              or _por_cuenta(cuentas.get(int(n.ide)), sub))),
        key=lambda n: n.ide)
    if len(candidatas) == 1:
        n = candidatas[0]
        return Propuesta(int(n.ide), n.cod, n.res, METODO_DELEGACION, n.cod)
    que = ("no tiene ninguna partida" if not candidatas else
           "tiene varias partidas (" + ", ".join(str(n.cod)
                                                 for n in candidatas) + ")")
    return MOTIVO_SIN_PARTIDA_DELEG.format(
        obra=obra, que=que, codigos="/".join(codigos), subcuenta=sub)
