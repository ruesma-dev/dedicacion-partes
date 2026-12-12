# application/services/partida_matcher.py
"""Casa una linea de horas (categoria del trabajador y, si aplica, su nombre)
con una PARTIDA del presupuesto.

Senales y prioridad (de mas a menos fuerte):
  1. ROL + NOMBRE: la categoria casa con el ROL de la partida (texto antes del
     parentesis, p.ej. "CAPATAZ" en "CAPATAZ (MARTIN)") Y el nombre del
     recurso aparece en la descripcion corta. -> 1.00 (auto_nombre)
  2. NOMBRE COMPLETO: >=2 tokens del nombre aparecen (nombre+apellido), aunque
     el rol no case. -> 0.92 (auto_nombre). Asi el nombre completo tiene
     prioridad, pero un APELLIDO suelto (1 token comun) NO pisa un rol correcto.
  3. ROL: la categoria casa con el rol (sin nombre). -> 0.50..0.90 (auto_categoria)
  4. Apellido suelto sin rol -> se descarta (demasiado debil, falsos positivos).

El parentesis de la descripcion se ignora para casar la categoria (asi
"OFICIAL (REMATES Y AYUDAS)" casa "Oficial" limpio).

COPIA de `partes-persistencia` (lista cerrada de `CLAUDE.md`), pero NO
literal desde F-084 (2026-12-12; la regla, en
`docs/ARCHITECTURE.md#regla-partida`; el porque, en
`specs/F-084-casado-partida-por-nombre/`). Aqui, y no en `partes`:
  - el nombre se compara SOLO con la descripcion corta (`res`), nunca con el
    texto largo: primero palabra a palabra, EXACTO; si asi ninguna hoja casa
    por nombre, otra pasada con la tolerancia fonetica de siempre;
  - `ING`, `ADMVO` y `AYTE` se leen enteras en la categoria, en el rol y en
    el ambito (`ABREVIATURAS_CATEGORIA`);
  - un empate entre hojas de descripcion distinta no propone (nunca "la
    primera del presupuesto"); entre iguales, la de codigo menor.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from application.services import text_match as tm
from application.services.partida_catalog import PartidaNodo

_STOP = {
    "de", "del", "la", "el", "los", "las", "y", "o", "u", "en", "a", "al",
    "por", "para", "con", "sin", "obra", "obras", "ci", "cd", "cp",
    "coste", "costes", "indirecto", "indirectos", "gasto", "gastos",
}

UMBRAL_ROL = 0.50          # fraccion de tokens de categoria que casan el rol
NOMBRE_TOKEN_MIN_LEN = 4   # longitud minima de token de nombre para contar
NOMBRE_FUERTE_MIN = 2      # nº de tokens de nombre que dan prioridad (nombre completo)

#: F-084 (R5, D4): abreviaturas de categoria que el casador lee enteras
#: (lista cerrada: las que usan las categorias de persona de Sigrid).
ABREVIATURAS_CATEGORIA = {"ing": "ingeniero", "admvo": "administrativo",
                          "ayte": "ayudante"}

_TROZOS = re.compile(r"[0-9]+|[^0-9]+")


@dataclass
class PartidaMatch:
    partida: PartidaNodo
    score: float
    metodo: str            # "auto_nombre" | "auto_categoria"


def _content_tokens(texto: str | None) -> list[str]:
    toks = tm._tokens(tm.normalize(texto or ""))
    return [t for t in toks if len(t) >= 3 and t not in _STOP]


def _enteras(tokens: list[str]) -> list[str]:
    """Los tokens con las abreviaturas de categoria enteras (R5)."""
    return [ABREVIATURAS_CATEGORIA.get(t, t) for t in tokens]


def _tokens_categoria(texto: str | None) -> list[str]:
    """Las palabras que cuentan de una categoria o de un rol."""
    return _enteras(_content_tokens(texto))


def clave_orden_codigo(cod: str | None) -> tuple:
    """Orden natural de un código: los grupos de dígitos como enteros y el
    resto en mayúsculas (`CI.1.9` antes que `CI.1.10`). Cada trozo lleva
    delante si es texto (`True`) o número (`False`): así nunca se compara un
    número con un texto, y los números van antes."""
    return tuple((False, int(t)) if t.isascii() and t.isdigit()
                 else (True, t.upper())
                 for t in _TROZOS.findall((cod or "").strip()))


def _rol_texto(p: PartidaNodo) -> str:
    """Rol de la partida = descripcion (res) hasta el primer parentesis."""
    base = (p.res or p.tex or "")
    corte = base.find("(")
    if corte > 0:
        base = base[:corte]
    return base


def _folded(tokens) -> set[str]:
    return {tm.phonetic_fold(t) for t in tokens if len(t) >= 3}


def _rol_folded(p: PartidaNodo) -> set[str]:
    """Las palabras del rol, plegadas y con las abreviaturas enteras."""
    return _folded(_enteras(tm._tokens(_rol_texto(p))))


def _token_en(token: str, folded: set[str]) -> bool:
    f = tm.phonetic_fold(token)
    if f in folded:
        return True
    for pf in folded:
        if tm._osa_distance(f, pf) <= 1:
            return True
        # Abreviaturas: "OFIC." casa "OFICIAL", "ADMIN" casa
        # "ADMINISTRATIVO". Prefijo de al menos 4 letras en cualquier
        # sentido (evita falsos positivos de prefijos cortos).
        if len(f) >= 4 and pf.startswith(f):
            return True
        if len(pf) >= 4 and f.startswith(pf):
            return True
    return False


def _score_rol(categoria: str | None, rol_folded: set[str]) -> float:
    """Casado categoria<->rol en AMBOS sentidos: cuenta tanto la fraccion
    de tokens de la CATEGORIA cubiertos por el rol como la fraccion de
    tokens del ROL cubiertos por la categoria, y se queda con la mayor.
    Asi "OFIC. 1a ALBANIL" casa la partida "OFICIAL" (el rol entero esta
    contenido en la categoria) aunque la categoria traiga mas apellidos."""
    cats = _tokens_categoria(categoria)
    if not cats:
        return 0.0
    hits_cat = sum(1 for t in cats if _token_en(t, rol_folded))
    score_cat = hits_cat / len(cats)
    cat_folded = _folded(cats)
    roles = list(rol_folded)
    if roles and cat_folded:
        hits_rol = sum(1 for t in roles if _token_en(t, cat_folded))
        score_rol = hits_rol / len(roles)
    else:
        score_rol = 0.0
    return max(score_cat, score_rol)


def _rol_exacto(categoria: str | None, rol_texto: str) -> bool:
    a = _tokens_categoria(categoria)
    b = _tokens_categoria(rol_texto)
    return bool(a) and set(a) == set(b)


def _tokens_nombre(nombre: str | None) -> list[str]:
    return [t for t in _content_tokens(nombre)
            if len(t) >= NOMBRE_TOKEN_MIN_LEN]


def _hits_exactos(nombre: str | None, res: str | None) -> int:
    """R1: palabras del nombre IGUALES a una de la descripcion corta."""
    palabras = set(tm._tokens(res))
    return sum(1 for t in _tokens_nombre(nombre) if t in palabras)


def _hits_foneticos(nombre: str | None, res: str | None) -> int:
    """R2: palabras del nombre parecidas (plegado, distancia <= 1, prefijo
    de 4 letras) a una de la descripcion corta."""
    folded = _folded(tm._tokens(res))
    return sum(1 for t in _tokens_nombre(nombre) if _token_en(t, folded))


def _puntuadas(
    categoria: str | None, nombre: str | None,
    candidatas: list[PartidaNodo], umbral: float, *, exacto: bool,
) -> list[tuple[tuple, PartidaMatch]]:
    """Una pasada: `(clave, partida casada)` de cada candidata que casa, con
    el nombre exacto o con la tolerancia fonetica. La clave ordena por
    puntuacion, rol exacto, puntuacion del rol y palabras del nombre."""
    hits = _hits_exactos if exacto else _hits_foneticos
    out: list[tuple[tuple, PartidaMatch]] = []
    for p in candidatas:
        rol_score = _score_rol(categoria, _rol_folded(p))
        rol_ok = rol_score >= umbral
        nombre_hits = hits(nombre, p.res)
        if rol_ok and nombre_hits >= 1:
            score, metodo = 1.0, "auto_nombre"           # rol + nombre
        elif nombre_hits >= NOMBRE_FUERTE_MIN:
            score, metodo = 0.92, "auto_nombre"          # nombre completo (prioridad)
        elif rol_ok:
            score, metodo = 0.50 + 0.40 * rol_score, "auto_categoria"  # solo rol
        else:
            continue                                     # apellido suelto / nada
        clave = (score, _rol_exacto(categoria, _rol_texto(p)), rol_score,
                 nombre_hits)
        out.append((clave, PartidaMatch(partida=p, score=round(score, 4),
                                        metodo=metodo)))
    return out


def _ganadora(puntuadas: list[tuple[tuple, PartidaMatch]]
              ) -> PartidaMatch | None:
    """R7-R8 (D5 b): la de mejor clave (a 6 decimales). Si empatan varias
    de descripcion distinta, None; si todas se llaman igual, la de codigo
    menor (y, a igual codigo, la de menor `ide`)."""
    if not puntuadas:
        return None
    claves = [tuple(round(x, 6) for x in clave) for clave, _ in puntuadas]
    mejor = max(claves)
    empatadas = [m for clave, (_, m) in zip(claves, puntuadas, strict=True)
                 if clave == mejor]
    if len({tm.normalize(m.partida.res) for m in empatadas}) > 1:
        return None
    return min(empatadas, key=lambda m: (clave_orden_codigo(m.partida.cod),
                                         m.partida.ide))


def match_partida(
    categoria: str | None,
    nombre: str | None,
    candidatas: list[PartidaNodo],
    *,
    umbral: float = UMBRAL_ROL,
) -> PartidaMatch | None:
    """Mejor partida para (categoria, nombre) entre ``candidatas``. ``None``
    si nada casa o si empatan hojas distintas. Ver prioridades en el
    docstring del modulo. F-084 (R2, D3 a): la pasada fonetica, solo si en
    la exacta ninguna hoja casa por nombre."""
    puntuadas = _puntuadas(categoria, nombre, candidatas, umbral,
                           exacto=True)
    if not any(m.metodo == "auto_nombre" for _, m in puntuadas):
        puntuadas = _puntuadas(categoria, nombre, candidatas, umbral,
                               exacto=False)
    mejor = _ganadora(puntuadas)
    if mejor is None or mejor.score < 0.50:
        return None
    return mejor


# Categorias de mando/indirectas que SIEMPRE van a CI.
_MANDO_CI = {
    "encargado", "encargada", "capataz", "gruista", "jefe", "grupo",
    "produccion", "administrativo", "administrativa", "topografo",
    "responsable", "tecnico", "tecnica", "ingeniero", "ingeniera",
    "maquinista", "vigilante", "gerencia", "gerente", "delineante",
    "calidad", "prevencion", "seguridad", "bim", "leed", "encargado/a",
}
# Categorias de produccion que pueden ir a CI o a CD (varia).
_VARIABLE = {
    "oficial", "peon", "peones", "ayudante", "ayudantes", "albanil",
    "encofrador", "ferralla", "ferrallista", "especialista", "conductor",
    "pintor", "fontanero", "electricista", "carpintero", "yesero",
    "solador", "gruero", "operario",
}


def ambito_categoria(categoria: str | None) -> set[str]:
    """Capitulos donde buscar la partida segun la categoria del trabajador:
    {'CI'} para mando/indirectos; {'CI','CD'} para oficiales/peones (varia) y
    para categorias desconocidas (mas recall). F-084 (R6): con las
    abreviaturas enteras ("ING. INSTALACIONES" y "ADMVO OBRA", solo CI)."""
    toks = set(_tokens_categoria(categoria))
    if toks & _VARIABLE:
        return {"CI", "CD"}
    if toks & _MANDO_CI:
        return {"CI"}
    return {"CI", "CD"}
