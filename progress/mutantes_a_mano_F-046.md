<!-- progress/mutantes_a_mano_F-046.md -->
# F-046 · Mutantes a mano sobre la autorización (texto exacto)

Copiado por el líder el 2026-11-28 desde el scratchpad de la sesión (O-E1 de
`progress/review_evidencias_F-046.md`), para que la campaña a mano siga siendo
reproducible cuando el scratchpad se borre. Resultado: **19 de 19 muertos**
(tabla en `progress/mutacion_F-046.md`). Uso: guardar el bloque como `.py`
fuera del repo y ejecutarlo con la ruta del worktree como argumento; aplica cada
mutante, corre los tests de F-046 de su servicio y restaura con `git checkout --`.

```python
"""Mutantes a mano de F-046 sobre la autorización (como en F-078).

Cada mutante: se aplica, se corren los tests de F-046 de su servicio, se
anota el veredicto y se restaura el fichero con `git checkout --`.
Se ejecuta desde la raíz del worktree.
"""
import subprocess
import sys
from pathlib import Path

RAIZ = Path(sys.argv[1])
API = "services/dedicacion-api"
FRONT = "services/dedicacion-front"
UC = f"{API}/application/use_cases.py"
PER = f"{API}/domain/permisos.py"
RUT = f"{API}/interface_adapters/api/routes.py"
REP = f"{API}/infrastructure/db/repositories.py"
JS = f"{FRONT}/static/js/app.js"

CHECK = ("        if not puede_cerrar_periodo(usuario, autorizados):\n"
         "            raise SinPermisoPeriodo(\n"
         "                \"Cerrar y reabrir el periodo está reservado a los usuarios \"\n"
         "                f\"autorizados; «{usuario}» no lo está.\")\n"
         "        _periodo_o_error(uow, anio, mes)\n")
CHECK_DESPUES = ("        _periodo_o_error(uow, anio, mes)\n"
                 "        if not puede_cerrar_periodo(usuario, autorizados):\n"
                 "            raise SinPermisoPeriodo(\n"
                 "                \"Cerrar y reabrir el periodo está reservado a los usuarios \"\n"
                 "                f\"autorizados; «{usuario}» no lo está.\")\n")

MUTANTES = [
    ("A1 sin comprobar el permiso", UC,
     "        if not puede_cerrar_periodo(usuario, autorizados):\n",
     "        if False:\n"),
    ("A2 permiso DESPUÉS de leer el periodo", UC, CHECK, CHECK_DESPUES),
    ("A3 commit antes del permiso", UC,
     "        if not puede_cerrar_periodo(usuario, autorizados):\n",
     "        uow.commit()\n        if not puede_cerrar_periodo(usuario, autorizados):\n"),
    ("A4 solo coma como separador", PER,
     're.compile(r"[,;]")', 're.compile(r",")'),
    ("A5 la lista sin normalizar", PER,
     "clave_usuario(cuenta) for cuenta", "cuenta.strip() for cuenta"),
    ("A6 el usuario sin normalizar", PER,
     "return clave_usuario(usuario) in autorizados",
     "return usuario in autorizados"),
    ("A7 lista vacía = todos", PER,
     "return clave_usuario(usuario) in autorizados",
     "return not autorizados or clave_usuario(usuario) in autorizados"),
    ("A8 casa por subcadena", PER,
     "return clave_usuario(usuario) in autorizados",
     "return any(clave_usuario(usuario) in a for a in autorizados)"),
    ("A9 conserva entradas vacías", PER,
     "return frozenset(c for c in claves if c)", "return frozenset(claves)"),
    ("A10 cuadrante siempre puede", RUT,
     "puede_cerrar_periodo=puede_cerrar_periodo(\n            usuario, _autorizados(contenedor)),",
     "puede_cerrar_periodo=True,"),
    ("A11 lista vacía cae en local", RUT,
     "return autorizados_de(contenedor.settings.usuarios_cierre_periodo)",
     'return autorizados_de(contenedor.settings.usuarios_cierre_periodo or "local")'),
    ("A12 cerrar comprueba local y no el usuario", RUT,
     "EstadoPeriodo.CERRADO, usuario,", 'EstadoPeriodo.CERRADO, "local",'),
    ("A13 reabrir no borra cerrado_por", REP,
     "orm.cerrado_en, orm.cerrado_por = None, None", "orm.cerrado_en = None"),
    ("A14 cerrado_por normalizado", REP,
     "orm.cerrado_en, orm.cerrado_por = ahora, usuario",
     "orm.cerrado_en, orm.cerrado_por = ahora, usuario.lower()"),
    ("J1 permiso salvo false explícito", JS,
     "datos.puede_cerrar_periodo === true", "datos.puede_cerrar_periodo !== false"),
    ("J2 permiso por veracidad", JS,
     "datos.puede_cerrar_periodo === true", "Boolean(datos.puede_cerrar_periodo)"),
    ("J3 Cerrar sin mirar el permiso", JS,
     '"oculto", !abierto || !puede)', '"oculto", !abierto)'),
    ("J4 Reabrir sin mirar el permiso", JS,
     '  $("#btn-reabrir").classList.toggle("oculto", !puede);\n', ""),
    ("J5 nace con permiso", JS,
     "  puedeCerrarPeriodo: false,\n", "  puedeCerrarPeriodo: true,\n"),
]


def tests_de(fichero: str) -> tuple[str, list[str]]:
    if fichero.startswith(FRONT):
        return FRONT, ["tests/test_f046_permiso_cierre_front.py"]
    return API, ["tests/test_f046_permiso_cierre_api.py"]


resultados = []
for nombre, fichero, viejo, nuevo in MUTANTES:
    ruta = RAIZ / fichero
    texto = ruta.read_text(encoding="utf-8")
    assert texto.count(viejo) == 1, (nombre, texto.count(viejo))
    ruta.write_text(texto.replace(viejo, nuevo), encoding="utf-8", newline="")
    try:
        carpeta, tests = tests_de(fichero)
        r = subprocess.run(
            [str(RAIZ / carpeta / ".venv/Scripts/python.exe"), "-m", "pytest",
             *tests, "-q", "-p", "no:cacheprovider", "--tb=no"],
            cwd=RAIZ / carpeta, capture_output=True, text=True,
            encoding="utf-8", timeout=600, check=False)
        resumen = (r.stdout.strip().splitlines() or ["?"])[-1]
        veredicto = "muerto" if r.returncode != 0 else "SUPERVIVIENTE"
    finally:
        subprocess.run(["git", "checkout", "--", fichero], cwd=RAIZ,
                       check=True)
    resultados.append((nombre, fichero, veredicto, resumen))
    print(f"{veredicto:13} {nombre} ({fichero.split('/')[-1]}): {resumen}",
          flush=True)

estado = subprocess.run(["git", "status", "--short"], cwd=RAIZ,
                        capture_output=True, text=True, check=True).stdout
print("git status tras restaurar:", repr(estado))
```
