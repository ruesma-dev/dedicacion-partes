# tests/test_f046_docs_infra.py
"""F-046 · La variable `USUARIOS_CIERRE_PERIODO` en `infra/` y en la
documentación.

Trazabilidad con `specs/F-046-permiso-cerrar-periodo/requirements.md`:

  - R3 (parte `infra/`): la variable va vacía en `00_vars_dedicacion.ps1` y
    ningún fichero versionado de `infra/` la escribe con una cuenta (`@`).
  - R22: `create_api_dedicacion.ps1` la pasa a la Container App desde la
    variable de la copia local y avisa sin abortar si viene vacía (el bloque
    REAL del script se ejecuta en PowerShell; sin PowerShell, ese test se
    salta con su motivo); `README_dedicacion.md` lleva el paso MANUAL.
  - R21: `#regla-cierre` en `docs/ARCHITECTURE.md` y la variable, el 403,
    `puede_cerrar_periodo` y la cadena de identidad en `docs/INTEGRACION.md`.

Sin red, sin Azure: el bloque se ejecuta con `$entorno` de mentira y nunca
llama a `az`. Las cuentas son de ejemplo (`@ejemplo`).
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from harness.tiempos import escalar_timeout

RAIZ = Path(__file__).resolve().parents[1]
INFRA = RAIZ / "infra"
VARS = INFRA / "00_vars_dedicacion.ps1"
CREATE_API = INFRA / "create_api_dedicacion.ps1"
README = INFRA / "README_dedicacion.md"

#: El paso MANUAL de design §9, con marcadores y sin valores reales.
UPDATE = ('az containerapp update -n ca-dedicacion-api -g rg-dedicacion-dev '
          '--set-env-vars "USUARIOS_CIERRE_PERIODO=<cuenta1>,<cuenta2>,'
          '<cuenta3>"')
SHOW = ('az containerapp show -n ca-dedicacion-api -g rg-dedicacion-dev '
        '--query "properties.template.containers[0].env[?name==\'USUARIOS_'
        'CIERRE_PERIODO\'].value" -o tsv')


def _texto(ruta: Path) -> str:
    return ruta.read_text(encoding="utf-8-sig")


def _versionados_de_infra() -> list[Path]:
    salida = subprocess.run(["git", "ls-files", "infra"], cwd=RAIZ,
                            capture_output=True, text=True, check=True)
    return [RAIZ / ln for ln in salida.stdout.splitlines() if ln.strip()]


def _bloque_f046() -> str:
    """El bloque de F-046 de `create_api_dedicacion.ps1`, entre sus dos
    marcas, tal cual está en el script."""
    m = re.search(r"^# --- Quien cierra y reabre el periodo \(F-046.*?"
                  r"^# --- fin F-046 ---$", _texto(CREATE_API),
                  re.DOTALL | re.MULTILINE)
    assert m, "no está el bloque de F-046 en create_api_dedicacion.ps1"
    return m.group(0)


# ================================== R3 ================================== #
def test_f046_r3_vars_declara_la_variable_vacia():
    lineas = [ln.strip() for ln in _texto(VARS).splitlines()
              if "USUARIOS_CIERRE_PERIODO" in ln and not ln.strip()
              .startswith("#")]
    assert lineas == ['$Global:USUARIOS_CIERRE_PERIODO = ""']


def test_f046_r3_ningun_fichero_de_infra_la_escribe_con_una_cuenta():
    """Ni en asignaciones ni en comentarios: una `@` en la misma línea que
    la variable delataría una cuenta pegada."""
    versionados = _versionados_de_infra()
    assert VARS in versionados and CREATE_API in versionados
    culpables = []
    for ruta in versionados:
        try:
            texto = ruta.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            continue
        for n, ln in enumerate(texto.splitlines(), 1):
            if "USUARIOS_CIERRE_PERIODO" in ln and "@" in ln:
                culpables.append(f"{ruta.name}:{n}")
    assert culpables == []


def test_f046_r3_create_api_la_toma_de_la_variable_no_de_un_literal():
    bloque = _bloque_f046()
    assert re.findall(r'"USUARIOS_CIERRE_PERIODO=[^"]*"', bloque) == [
        '"USUARIOS_CIERRE_PERIODO=$USUARIOS_CIERRE_PERIODO"']


# ================================== R22 ================================= #
def _powershell() -> str:
    for nombre in ("powershell", "pwsh"):
        ruta = shutil.which(nombre)
        if ruta:
            return ruta
    pytest.skip("PowerShell no está instalado: el bloque de F-046 de "
                "create_api_dedicacion.ps1 no se ejecuta")


#: Los casos del bloque: el valor de `$USUARIOS_CIERRE_PERIODO` (None = sin
#: definir).
CASOS = {"con_valor": "ana@ejemplo,beto@ejemplo", "vacia": "",
         "blancos": "   ", "sin_definir": None}


@pytest.fixture(scope="module")
def bloque_ejecutado(tmp_path_factory) -> dict:
    """Ejecuta el bloque REAL una vez por caso, en UNA sola llamada a
    PowerShell (arrancarla cuesta segundos), con `$entorno` de mentira. Por
    caso: el `$entorno` resultante y los avisos."""
    casos = []
    for nombre, valor in CASOS.items():
        definir = ("" if valor is None
                   else f"$USUARIOS_CIERRE_PERIODO = {json.dumps(valor)}")
        casos.append("\n".join([
            f"$resultados['{nombre}'] = & {{",
            "$entorno = @('API_HOST=0.0.0.0', 'LOG_LEVEL=INFO')",
            definir,
            "$avisos = @()",
            # Punto: en el ámbito del caso, como en el script real.
            ". {", _bloque_f046(),
            "} 3>&1 | ForEach-Object { $avisos += \"$_\" }",
            "@{ entorno = @($entorno); avisos = @($avisos) }",
            "}"]))
    programa = "\n".join([
        "$ErrorActionPreference = 'Stop'", "$resultados = @{}", *casos,
        "$resultados | ConvertTo-Json -Compress -Depth 4"])
    script = tmp_path_factory.mktemp("f046") / "bloque_f046.ps1"
    script.write_text(programa, encoding="utf-8-sig")
    salida = subprocess.run(
        [_powershell(), "-NoProfile", "-NonInteractive",
         "-ExecutionPolicy", "Bypass", "-File", str(script)],
        capture_output=True, text=True, encoding="utf-8",
        timeout=escalar_timeout(120), check=False)
    assert salida.returncode == 0, salida.stderr
    return json.loads(salida.stdout.strip().splitlines()[-1])


def _lista(valor) -> list:
    """`ConvertTo-Json` de PowerShell 5.1 aplana una lista de uno."""
    if valor is None:
        return []
    return valor if isinstance(valor, list) else [valor]


def test_f046_r22_con_valor_la_pasa_a_la_container_app(bloque_ejecutado):
    r = bloque_ejecutado["con_valor"]
    assert _lista(r["entorno"]) == [
        "API_HOST=0.0.0.0", "LOG_LEVEL=INFO",
        "USUARIOS_CIERRE_PERIODO=ana@ejemplo,beto@ejemplo"]
    assert _lista(r["avisos"]) == []


@pytest.mark.parametrize("caso", ["vacia", "blancos", "sin_definir"])
def test_f046_r22_vacia_avisa_y_no_aborta(bloque_ejecutado, caso):
    """Ni la variable en `$entorno` ni un `throw`: un aviso que nombra la
    variable y el paso MANUAL del README."""
    r = bloque_ejecutado[caso]
    assert _lista(r["entorno"]) == ["API_HOST=0.0.0.0", "LOG_LEVEL=INFO"]
    avisos = _lista(r["avisos"])
    assert len(avisos) == 1
    assert "USUARIOS_CIERRE_PERIODO" in avisos[0]
    assert "3 ter" in avisos[0]


def test_f046_r22_el_bloque_va_antes_del_create_y_sin_throw():
    texto = _texto(CREATE_API)
    assert texto.index("# --- fin F-046 ---") < texto.index("$argumentos = @(")
    assert texto.index("$entorno = @(") < texto.index(_bloque_f046())
    assert "throw" not in _bloque_f046()
    # La variable no es obligatoria: no está en la lista que aborta.
    obligatorias = re.search(r"foreach \(\$v in @\((.*?)\)\)", texto).group(1)
    assert "USUARIOS_CIERRE_PERIODO" not in obligatorias


def test_f046_r22_readme_lleva_el_paso_manual():
    texto = README.read_text(encoding="utf-8")
    m = re.search(r"^### 3 ter · F-046.*?(?=^## |^### )", texto,
                  re.DOTALL | re.MULTILINE)
    assert m, "no está la sección 3 ter de F-046 en README_dedicacion.md"
    seccion = m.group(0)
    assert UPDATE in seccion
    assert SHOW in seccion
    assert "redeploy_dedicacion.ps1 -Solo api,front" in seccion
    assert "#regla-cierre" in seccion
    # O1 de la review: en Azure, ni `local` ni `desconocido`.
    plano = " ".join(seccion.split())
    assert ("**En Azure, nunca `local` ni `desconocido`**" in plano
            and "abriría el cierre a toda petición sin identidad" in plano)
    # Sin cuentas: solo los marcadores.
    assert not re.search(r"[\w.-]+@[\w-]+\.\w+", seccion)


# ================================== R21 ================================= #
ARQUITECTURA = RAIZ / "docs" / "ARCHITECTURE.md"
INTEGRACION = RAIZ / "docs" / "INTEGRACION.md"


def _regla_cierre() -> str:
    """El punto `#regla-cierre` de «Semántica de dominio», hasta el
    siguiente punto o sección."""
    texto = ARQUITECTURA.read_text(encoding="utf-8")
    m = re.search(r'^\d+\. <a id="regla-cierre"></a>.*?(?=^\d+\. <a id=|^## )',
                  texto, re.DOTALL | re.MULTILINE)
    assert m, "no está `#regla-cierre` en docs/ARCHITECTURE.md"
    return " ".join(m.group(0).split())


def _seccion(texto: str, titulo: str) -> str:
    m = re.search(rf"^## {re.escape(titulo)}.*?(?=^## )", texto,
                  re.DOTALL | re.MULTILINE)
    assert m, f"no está la sección «{titulo}»"
    return m.group(0)


@pytest.mark.parametrize("pieza", [
    "USUARIOS_CIERRE_PERIODO",                 # quién
    "domain/permisos.py",                      # una sola función
    "#regla-deshacer",                         # cómo se compara
    "sin mayúsculas ni espacios en los extremos",
    "403",                                     # al resto
    "antes** de mirar si existe",
    "cerrado_por", "reabierto_en", "reabierto_por",   # quién y cuándo
    "Lista vacía = nadie",                     # lista vacía
    "puede_cerrar_periodo",
    "F-046",
])
def test_f046_r21_architecture_lleva_la_regla_cierre(pieza):
    assert pieza in _regla_cierre()


def test_f046_r21_architecture_la_regla_va_en_semantica_de_dominio():
    texto = ARQUITECTURA.read_text(encoding="utf-8")
    semantica = _seccion(texto, "Semántica de dominio imprescindible")
    assert '<a id="regla-cierre"></a>' in semantica
    # Y los endpoints de `periodos` remiten a ella.
    endpoints = " ".join(texto[texto.index("Endpoints bajo `/api/v1`"):]
                         .split("\n\n", 1)[0].split())
    assert "[`#regla-cierre`](#regla-cierre)" in endpoints


def test_f046_r21_integracion_variable_en_el_3():
    seccion = _seccion(INTEGRACION.read_text(encoding="utf-8"),
                       "3 · Variables de entorno")
    api = seccion.split("### `dedicacion-front`", 1)[0]
    [fila] = [ln for ln in api.splitlines()
              if ln.startswith("| `USUARIOS_CIERRE_PERIODO` |")]
    assert "nadie" in fila and "nunca" in fila
    assert "#regla-cierre" in fila


def test_f046_r21_integracion_403_y_puede_cerrar_en_el_5():
    seccion = " ".join(_seccion(INTEGRACION.read_text(encoding="utf-8"),
                                "5 · Qué exponemos").split())
    assert "Desde F-046" in seccion
    assert "**403**" in seccion and "puede_cerrar_periodo" in seccion
    assert "quién cierra y reabre (F-046)" in seccion        # el diagrama
    assert "decide además quién cierra y reabre el periodo" in seccion


def test_f046_r21_ninguna_cuenta_en_la_documentacion_de_f046():
    """Ni en la regla ni en lo que F-046 añade a INTEGRACION: solo
    marcadores."""
    texto = INTEGRACION.read_text(encoding="utf-8")
    trozos = [_regla_cierre()] + [
        p for p in texto.split("\n\n") if "F-046" in p]
    for trozo in trozos:
        assert not re.search(r"[\w.-]+@[\w-]+\.\w+", trozo), trozo[:80]
