<!-- progress/mutantes_a_mano_F-079.md -->
# F-079 · Mutantes a mano (pasada de campaña, 2026-12-02)

Campaña a mano sobre el código aprobado (HEAD `500c5aa`), además de la de
`python -m harness.mutacion` (`progress/mutacion_F-079.md`). Recoge las rupturas
A1-A10, B1-B6 y C1-C4 de `progress/review_F-079.md`, lo de «Para la pasada de
campaña» (RM6: las guardas; RM7: la lectura de la V tras su `escribir`) y las
etiquetas del suborden de O2 (E1-E6; E4 no existe en la review).

**Resultado: 25 de 28 muertos.** Sobreviven E3, E5 y E6, que son equivalentes
(razonado en `progress/impl_F-079.md`, «Pasada de campaña»). `git status`, limpio
al terminar.

Uso: guardar el bloque como `.py` fuera del repositorio y ejecutarlo así:
`python mutantes_a_mano_F079.py <raíz del worktree>`. Cada mutante (uno o varios
reemplazos de texto exacto, cada uno único en su fichero) se aplica, se corre la
suite ENTERA del transfer con `-x` y se restaura con `git checkout --`.

```python
"""Mutantes a mano de F-079 (pasada de campaña, como en F-078/F-046).

Cada mutante: se aplica (uno o varios reemplazos de texto exacto, cada uno
único en su fichero), se corre la suite ENTERA del transfer con `-x`, se
anota el veredicto y se restaura con `git checkout --`. Uso:
    python mutantes_a_mano_F079.py <raíz del worktree>
"""
import subprocess
import sys
from pathlib import Path

RAIZ = Path(sys.argv[1])
SRV = RAIZ / "services/dedicacion-transfer"
PY = SRV / ".venv/Scripts/python.exe"
P = "application/pipelines/registro_pipeline.py"
V = "application/pipelines/registro_vinculados.py"
S = "application/services/posiciones.py"
C = "infrastructure/sigrid/sigrid_write_client.py"

MUTANTES = [
    # --- Rupturas A de la review (fase T y V, en los pipelines) ---
    ("A1 fase T sin reserva (R6)", [(P,
        "reserva={sk: reserva[sk] for _, sk in suyas\n"
        "                                if sk in reserva})",
        "reserva={})")]),
    ("A2 la reserva cuenta el vinculado al 0 %", [(P,
        'if v.accion == "escribir" and not v.linea_cero:',
        'if v.accion == "escribir":')]),
    ("A3 fase T sin nombre (R3)", [(P,
        "Bloque(orden=clave_persona(nombres.get(recurso), recurso),",
        "Bloque(orden=clave_persona(None, recurso),")]),
    ("A4 incidencias por id, no por fecha (R2)", [(P,
        '(1, a.fecha_int, a.rol != "ini", a.id)',
        '(1, a.id, a.rol != "ini", a.fecha_int)')]),
    ("A5 fase T sin ancla (R4)", [(P,
        "ancla=ancla_persona(", "ancla=None and ancla_persona(")]),
    ("A6 titular_ide sin las escritas (R7)", [(P,
        '                **{e["registro_id"]: int(e["hmores_ide"])\n'
        '                   for e in res.escritas if e.get("hmores_ide")}},',
        "                },")]),
    ("A7 titular_ide sin las ya registradas", [(P,
        'if a.accion == "ya_registrado" and a.hmores_ide},',
        "if False},")]),
    ("A8 fase V sin la persona (R3)", [(V,
        "orden=(*self._orden_persona.get(", "orden=(*{}.get(")]),
    ("A9 vinculados de un titular al revés (R2)", [(V,
        "for rec in sorted(recursos)))",
        "for rec in sorted(recursos, reverse=True)))")]),
    ("A10 ancla T sin sus vinculados (R4)", [(S,
        "        return sk.startswith(vinculados)\n",
        "        return False\n")]),
    # --- Rupturas B (colocar y anclas) ---
    ("B1 lo asignado no ocupa (R8)", [(S,
        "        ocupadas.extend(nuevas)\n", "        pass\n")]),
    ("B2 el final no avanza", [(S,
        "            fin = nuevas[-1]\n", "            pass\n")]),
    ("B3 hueco sin los pesos de reserva (R6)", [(S,
        "// (sum(pesos) + 1))", "// (len(pesos) + 1))")]),
    ("B4 bloques en orden de llegada (R3)", [(S,
        "for b in sorted(bloques, key=lambda x: x.orden):",
        "for b in bloques:")]),
    ("B5 ancla V sin el ide (R7, synckey ajena)", [(S,
        "if l.ide == titular_ide or l.synckey == propia",
        "if l.synckey == propia")]),
    ("B6 ancla negativa como ancla (R8)", [(S,
        "if ancla is None or ancla < 0:", "if ancla is None:")]),
    # --- Rupturas C (lecturas y bloque) ---
    ("C1 el parte 0 se lee (R14)", [(C,
        "partes = sorted({int(h) for h in hmoides if h})\n"
        "        out: dict[int, list[PosicionLinea]]",
        "partes = sorted({int(h or 0) for h in hmoides})\n"
        "        out: dict[int, list[PosicionLinea]]")]),
    ("C2 fase T lee sin inserciones (R15)", [(P,
        "        if not elementos:\n            return {}\n        nombres",
        "        nombres")]),
    ("C3 fase V lee sin inserciones (R15)", [(V,
        "        if not destinos:\n            return {}\n        por_parte",
        "        por_parte")]),
    ("C4 incidencia fuera de su bloque", [(P,
        "*((hmoide, int(a.recurso_ide),\n               (1,",
        "*((hmoide, -int(a.recurso_ide),\n               (1,")]),
    # --- RM6: las guardas que defienden R8, R14 y R15 ---
    ("RM6a sin la guarda recurso_ide is None (fase T)", [(P,
        "            if a.recurso_ide is None:\n                continue\n"
        "            registros.setdefault",
        "            registros.setdefault")]),
    ("RM6b sin la guarda if not b.claves", [(S,
        "        if not b.claves:\n            continue\n", "")]),
    # --- RM7: la lectura de la V, después de su escribir ---
    ("RM7 lectura de la fase V tras su escribir", [
        (V, "        pos = self._posiciones([(int(p.ide), av) for av, _, p in destinos])\n",
            "        self._pendiente = [(int(p.ide), av) for av, _, p in destinos]\n"
            "        import collections\n"
            "        pos = collections.defaultdict(int)\n"),
        (V, "        afectadas = self._cli.escribir(statements)\n",
            "        afectadas = self._cli.escribir(statements)\n"
            "        self._posiciones(getattr(self, '_pendiente', []))\n")]),
    # --- O2: etiquetas enteras del suborden (mutador +1) ---
    ("E1 titular (0, ...) -> 1", [(P,
        "(0, a.registro_id)", "(1, a.registro_id)")]),
    ("E2 incidencias (1, ...) -> 2", [(P,
        '(1, a.fecha_int, a.rol != "ini"', '(2, a.fecha_int, a.rol != "ini"')]),
    ("E3 cierres (2, ...) -> 3", [(P,
        "(2, c.fecha_int, c.synckey)", "(3, c.fecha_int, c.synckey)")]),
    ("E5 clave_persona(None, 0) -> 1 (fase V)", [(V,
        "clave_persona(None, 0)", "clave_persona(None, 1)")]),
    ("E6 recurso_ide or 0 -> 1 (orden_persona)", [(P,
        "a.nombre, int(a.recurso_ide or 0))",
        "a.nombre, int(a.recurso_ide or 1))")]),
]


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(RAIZ), *args], check=True,
                          capture_output=True, text=True).stdout


def main() -> None:
    assert git("status", "--porcelain", "--untracked-files=no").strip() == "", "árbol sucio"
    muertos = 0
    for nombre, cambios in MUTANTES:
        try:
            for fichero, viejo, nuevo in cambios:
                ruta = SRV / fichero
                texto = ruta.read_text(encoding="utf-8")
                assert texto.count(viejo) == 1, (nombre, fichero, texto.count(viejo))
                ruta.write_text(texto.replace(viejo, nuevo, 1),
                                encoding="utf-8", newline="")
            r = subprocess.run([str(PY), "-m", "pytest", "tests", "-q", "-x",
                                "-p", "no:cacheprovider"], cwd=SRV,
                               capture_output=True, text=True)
        finally:
            for fichero, _, _ in cambios:
                git("checkout", "--", f"services/dedicacion-transfer/{fichero}")
        fallo = [l for l in r.stdout.splitlines() if l.startswith("FAILED")]
        cierre = [l for l in r.stdout.splitlines()
                  if " passed" in l or " failed" in l or " error" in l]
        veredicto = "MUERE" if r.returncode else "SOBREVIVE"
        muertos += r.returncode != 0
        print(f"{nombre}: {veredicto}")
        for l in (fallo[:1] + cierre[-1:]):
            print(f"    {l[:150]}")
    print(f"TOTAL: {muertos} de {len(MUTANTES)} muertos")
    print("git status:", git("status", "--porcelain", "--untracked-files=no").strip() or "limpio")


if __name__ == "__main__":
    main()
```

## Salida real

```
A1 fase T sin reserva (R6): MUERE
    FAILED tests/test_f079_pipeline.py::test_f079_r6_reserva_los_vinculados_del_titular_en_el_hueco
    1 failed, 2022 passed, 1 warning in 21.92s
A2 la reserva cuenta el vinculado al 0 %: MUERE
    FAILED tests/test_f079_pipeline.py::test_f079_r6_el_vinculado_al_cero_no_reserva
    1 failed, 2023 passed, 1 warning in 19.80s
A3 fase T sin nombre (R3): MUERE
    FAILED tests/test_f079_pipeline.py::test_f079_r1_r3_tres_trabajadores_en_bloques_y_por_nombre
    1 failed, 2013 passed, 1 warning in 22.10s
A4 incidencias por id, no por fecha (R2): MUERE
    FAILED tests/test_f079_pipeline.py::test_f079_r2_incidencias_por_fecha_y_el_inicio_antes_que_el_fin
    1 failed, 2015 passed, 1 warning in 25.53s
A5 fase T sin ancla (R4): MUERE
    FAILED tests/test_f079_pipeline.py::test_f079_r4_persona_ya_en_el_parte_va_detras_de_su_ancla
    1 failed, 2019 passed, 1 warning in 20.43s
A6 titular_ide sin las escritas (R7): MUERE
    FAILED tests/test_f079_pipeline.py::test_f079_r7_vinculado_de_titular_editado_con_synckey_ajena
    1 failed, 2030 passed, 1 warning in 21.41s
A7 titular_ide sin las ya registradas: MUERE
    FAILED tests/test_f079_pipeline.py::test_f079_r7_vinculado_de_titular_ya_registrado_por_su_ide
    1 failed, 2031 passed, 1 warning in 21.67s
A8 fase V sin la persona (R3): MUERE
    FAILED tests/test_f079_pipeline.py::test_f079_r3_vinculados_al_final_por_la_persona_de_su_titular
    1 failed, 2034 passed, 1 warning in 18.85s
A9 vinculados de un titular al revés (R2): MUERE
    FAILED tests/test_f079_pipeline.py::test_f079_r2_titular_vinculados_e_incidencias_de_cada_persona
    1 failed, 2014 passed, 1 warning in 22.08s
A10 ancla T sin sus vinculados (R4): MUERE
    FAILED tests/test_f079_pipeline.py::test_f079_r4_ancla_por_su_vinculado_del_mismo_registro
    1 failed, 2020 passed, 1 warning in 21.16s
B1 lo asignado no ocupa (R8): MUERE
    FAILED tests/test_f079_posiciones.py::test_f079_r1_lo_asignado_cuenta_como_ocupado_para_el_siguiente
    1 failed, 2088 passed, 1 warning in 21.22s
B2 el final no avanza: MUERE
    FAILED tests/test_f030_pipeline_incidencias.py::test_f030_r2_ejecutar_las_lineas_se_escriben_igual
    1 failed, 413 passed, 1 warning in 4.43s
B3 hueco sin los pesos de reserva (R6): MUERE
    FAILED tests/test_f079_pipeline.py::test_f079_r6_reserva_los_vinculados_del_titular_en_el_hueco
    1 failed, 2022 passed, 1 warning in 21.42s
B4 bloques en orden de llegada (R3): MUERE
    FAILED tests/test_f079_pipeline.py::test_f079_r1_r3_tres_trabajadores_en_bloques_y_por_nombre
    1 failed, 2013 passed, 1 warning in 21.94s
B5 ancla V sin el ide (R7, synckey ajena): MUERE
    FAILED tests/test_f079_pipeline.py::test_f079_r7_vinculado_de_titular_editado_con_synckey_ajena
    1 failed, 2030 passed, 1 warning in 21.87s
B6 ancla negativa como ancla (R8): MUERE
    FAILED tests/test_f079_posiciones.py::test_f079_r8_ancla_negativa_va_al_final
    1 failed, 2094 passed, 1 warning in 21.01s
C1 el parte 0 se lee (R14): MUERE
    FAILED tests/test_f079_sql.py::test_f079_r14_un_in_con_los_partes_parametrizados
    1 failed, 2096 passed, 1 warning in 20.56s
C2 fase T lee sin inserciones (R15): MUERE
    FAILED tests/test_f051_pipeline_cero.py::test_f051_r8_si_todas_editan_no_se_crea_parte_ni_se_lee_pos
    1 failed, 1078 passed, 1 warning in 7.22s
C3 fase V lee sin inserciones (R15): MUERE
    FAILED tests/test_f079_pipeline.py::test_f079_r6_el_vinculado_al_cero_no_reserva
    1 failed, 2023 passed, 1 warning in 20.21s
C4 incidencia fuera de su bloque: MUERE
    FAILED tests/test_f030_pipeline_incidencias.py::test_f030_r2_ejecutar_las_lineas_se_escriben_igual
    1 failed, 413 passed, 1 warning in 5.04s
RM6a sin la guarda recurso_ide is None (fase T): MUERE
    FAILED tests/test_f079_pipeline.py::test_f079_r3_la_linea_sin_recurso_no_es_una_persona
    1 failed, 2042 passed, 1 warning in 20.57s
RM6b sin la guarda if not b.claves: MUERE
    FAILED tests/test_f079_posiciones.py::test_f079_r1_bloque_vacio_no_mueve_el_final
    1 failed, 2091 passed, 1 warning in 24.35s
RM7 lectura de la fase V tras su escribir: MUERE
    FAILED tests/test_f044_mutacion.py::test_f044_r24_insertar_en_el_parte_de_su_periodo_tras_el_maximo
    1 failed, 798 passed, 1 warning in 6.43s
E1 titular (0, ...) -> 1: MUERE
    FAILED tests/test_f079_pipeline.py::test_f079_r2_el_titular_va_antes_aunque_su_registro_id_sea_mayor
    1 failed, 2016 passed, 1 warning in 21.39s
E2 incidencias (1, ...) -> 2: MUERE
    FAILED tests/test_f079_pipeline.py::test_f079_r2_las_incidencias_antes_que_el_cierre_de_la_persona
    1 failed, 2017 passed, 1 warning in 19.05s
E3 cierres (2, ...) -> 3: SOBREVIVE
    2119 passed, 2 warnings in 27.04s
E5 clave_persona(None, 0) -> 1 (fase V): SOBREVIVE
    2119 passed, 2 warnings in 28.96s
E6 recurso_ide or 0 -> 1 (orden_persona): SOBREVIVE
    2119 passed, 2 warnings in 29.02s
TOTAL: 25 de 28 muertos
git status: limpio
```

## Reproducción EN SERIE de los supervivientes de la herramienta

Los cuatro supervivientes de `progress/mutacion_F-079.md` que no estaban arriba, con el mismo mecanismo (se importa el script de arriba como módulo y se sustituye `MUTANTES`). Uso: `python serie_F079.py <raíz del worktree> <ruta de mutantes_a_mano_F079.py>`.

```python
"""Reproducción EN SERIE de los supervivientes de la herramienta que no
estaban en la campaña a mano (mismo mecanismo: aplicar, suite entera del
transfer con -x, `git checkout --`)."""
import importlib.util
import sys

spec = importlib.util.spec_from_file_location(
    "m", sys.argv[2])
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
P, S = m.P, m.S
m.MUTANTES = [
    ("S1 registro_pipeline.py:1384 hmoide_destino is not None -> veracidad", [(P,
        "            if a.hmoide_destino is not None:\n                d, hmoide",
        "            if a.hmoide_destino:\n                d, hmoide")]),
    ("S4 registro_pipeline.py:1508 and -> or", [(P,
        'if a.accion == "ya_registrado" and a.hmores_ide},',
        'if a.accion == "ya_registrado" or a.hmores_ide},')]),
    ("S6 posiciones.py:108 siguiente is None -> not siguiente", [(S,
        "if siguiente is None:", "if not siguiente:")]),
    ("S7 posiciones.py:134 nuevas is None -> not nuevas", [(S,
        "if nuevas is None:", "if not nuevas:")]),
]
m.main()
```

```
S1 registro_pipeline.py:1384 hmoide_destino is not None -> veracidad: SOBREVIVE
    2119 passed, 2 warnings in 32.25s
S4 registro_pipeline.py:1508 and -> or: SOBREVIVE
    2119 passed, 2 warnings in 28.98s
S6 posiciones.py:108 siguiente is None -> not siguiente: SOBREVIVE
    2119 passed, 2 warnings in 37.22s
S7 posiciones.py:134 nuevas is None -> not nuevas: SOBREVIVE
    2119 passed, 2 warnings in 34.58s
TOTAL: 0 de 4 muertos
git status: limpio
```
