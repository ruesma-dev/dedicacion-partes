# F-046 · Informe del implementer (`critico`)

Rama `feature/F-046-permiso-cerrar-periodo` (worktree `porcentajes-f046`).
Spec aprobada por el humano el 2026-11-28 (D1-D8 en la (a), «ok»).

## Hecho

«Cerrar periodo» y «Reabrir» quedan reservados a las cuentas de la variable
`USUARIOS_CIERRE_PERIODO` de la api (comas o puntos y coma; vacía = nadie,
`local` incluido). La regla vive en un solo sitio, `domain/permisos.py`, y
compara con la `clave_usuario` de deshacer (F-027), que se reutiliza sin
copiarla. `CambiarEstadoPeriodo` comprueba el permiso **antes** de leer el
periodo: un no autorizado recibe 403 (`SinPermisoPeriodo`) también para un mes
que no existe, sin cambiar nada ni hacer `commit`; uno autorizado, el 404 de
siempre. Al cerrar se guardan `cerrado_en` y `cerrado_por`; al reabrir,
`reabierto_en` y `reabierto_por` y el cierre a nulo (tres columnas nulables
nuevas en `PeriodoORM`, que `esquema.py` añade al arrancar). Hay un log INFO
`[periodo] cerrado 11/2026 por <usuario>`; quién cerró no sale en ninguna
respuesta (D6). El cuadrante trae `puede_cerrar_periodo` y `app.js` enseña los
dos botones solo con `true`. Proxy del front y transfer, sin tocar.

## Tareas y commits

| Tarea | Commit |
|---|---|
| T1 `domain/permisos.py` (R1, R2), RED | `20c3c82` |
| T2 ajuste y `.env.example` (R3), RED | `81091a2` |
| T3 permiso, 403 antes del 404, rutas con `Usuario`, log (R4-R10, R14), RED | `85d6454` |
| T4 columnas, puerto y repositorio con el usuario (R11-R13, R15), RED | `ad40152` |
| T5 `puede_cerrar_periodo` en el cuadrante + `CAMPOS_CUADRANTE` (R16), RED | `d98ee36` |
| T6 front `app.js` (R17-R20), RED en R17 | `5930b55` |
| T7 infra: variable vacía, `create_api` y README 3 ter (R3, R22), RED con `git stash` | `b15abb3` |
| T8 docs `ARCHITECTURE.md` e `INTEGRACION.md` (R21), RED con `git stash` | `bcc63b7` |
| T9 este informe (trazas RED y tests cambiados) | commit de cierre |
| T10 `azure-apps/dedicacion.md` (R23) | `azure-apps` `05fc07a` (sin push) |
| T11, T12 MANUAL M1 y M2 | **sin marcar, del humano** («⚠» de `current.md`) |
| T13 `bash harness/init.sh` en verde | ver «Salida de `init.sh`» |

## Ficheros

- api: `domain/permisos.py` (nuevo), `domain/{errors,ports}.py`, `config/settings.py`,
  `.env.example`, `application/use_cases.py`, `infrastructure/db/{orm_models,repositories}.py`,
  `interface_adapters/api/{app,routes,schemas}.py`. front: `static/js/app.js`.
- infra: `00_vars_dedicacion.ps1`, `create_api_dedicacion.ps1` (BOM, CRLF y ASCII, como
  estaban), `README_dedicacion.md` (§3 ter). docs: `ARCHITECTURE.md` (regla 25), `INTEGRACION.md`.
- Tests nuevos: `test_f046_permiso_cierre_api.py` (99), `test_f046_permiso_cierre_front.py`
  (19, node), `tests/test_f046_docs_infra.py` (25; uno ejecuta en PowerShell el bloque real).
- Test cambiado (lista CERRADA, requirements §6): `test_f034_rutas.py`, `CAMPOS_CUADRANTE`.

## Decisiones y desviaciones

1. **`.env.example` con `USUARIOS_CIERRE_PERIODO=local`**, como R3 y design §4 (el encargo
   decía vacía): `local` no es una cuenta, y vacía impediría el M1 en local (D7). En `infra/`, vacía.
2. **T10 la hice yo** (la tarea dice «el líder»), como piden `implementer.md` y el encargo:
   `pull --rebase` antes, solo `dedicacion.md`, commit aparte, sin push, «sin desplegar».
3. **RED de T7 y T8 con `git stash`**: en T7 escribí los scripts antes que el test; la RED,
   con los tests contra el árbol sin esos cambios (`git stash push -- infra/` o `-- docs/`).
4. **R18, mes abierto**: `#btn-reabrir` sin `oculto` (design §8), dentro de `#aviso-cerrado`.
5. **R19 sin código nuevo** (design §8): el test fija el 403 en el toast con el `api()` real.
6. `#regla-cierre`, punto 25; fila nueva en §7 de `INTEGRACION.md` (y `azure-apps`);
   `create_api` no aborta sin la variable (`Write-Warning` que remite al README, 3 ter).

## Fase RED (trazas reales)

T1, antes de `domain/permisos.py`:

```
$ .venv/Scripts/python -m pytest tests/test_f046_permiso_cierre_api.py -k "r1 or r2" -q -p no:cacheprovider --tb=line
     26 E   ImportError: cannot import name 'permisos' from 'domain' (...\dedicacion-api\domain\__init__.py)
26 errors in 0.26s
```

T2, antes del ajuste y del `.env.example`:

```
$ .venv/Scripts/python -m pytest tests/test_f046_permiso_cierre_api.py -k r3 -q -p no:cacheprovider --tb=line
...pydantic\main.py:1110: AttributeError: 'Settings' object has no attribute 'usuarios_cierre_periodo'
FAILED tests/test_f046_permiso_cierre_api.py::test_f046_r3_env_example_declara_local_y_ninguna_cuenta
FAILED tests/test_f046_permiso_cierre_api.py::test_f046_r3_ajuste_ausente_es_ninguna_cuenta
FAILED tests/test_f046_permiso_cierre_api.py::test_f046_r3_ajuste_se_lee_del_entorno
3 failed, 26 deselected in 1.46s
```

T3, «hoy cualquiera cierra». Pasaban los 9 que ya describían lo de hoy para un
autorizado (R4, R5, R8 404, R9 con `local` en la lista, R10, mensaje):

```
$ .venv/Scripts/python -m pytest tests/test_f046_permiso_cierre_api.py -k "r4 or r5 or r6 or r7 or r8 or r9 or r10 or r14" -q -p no:cacheprovider --tb=line
     14 E   AssertionError: {"anio":2026,"mes":11,"estado":"CERRADO"}      (assert 200 == 403)
     14 E   AssertionError: {"anio":2026,"mes":11,"estado":"ABIERTO"}
      2 E   AssertionError: {"error":"Periodo 02/2031 no existe"}          (R8: 404 y no 403)
      1 E   AssertionError: assert [] == ['[periodo] c...Beto@ejemplo']
      ... ImportError: cannot import name 'SinPermisoPeriodo' from 'domain.errors'
35 failed, 9 passed, 29 deselected, 1 warning in 14.51s
```

T4, antes de las columnas y del usuario en el repositorio (pasaban los 2 de
R15, que fijan lo de hoy):

```
$ .venv/Scripts/python -m pytest tests/test_f046_permiso_cierre_api.py -k "r11 or r12 or r13 or r15" -q -p no:cacheprovider --tb=line
E   TypeError: PgPeriodoRepository.cambiar_estado() takes 4 positional arguments but 5 were given
E   AssertionError: assert [(2026, 11, 'CERRADO')] == [(2026, 11, '...eto@Ejemplo')]
E   TypeError: 'cerrado_por' is an invalid keyword argument for PeriodoORM
E   TypeError: 'reabierto_en' is an invalid keyword argument for PeriodoORM
E   AssertionError: assert [(2026, 11, 'ABIERTO')] == [(2026, 11, '...rez@ejemplo')]
E   KeyError: 'cerrado_por'
E   AssertionError: assert [] == ['ALTER TABLE...rto_por TEXT']
7 failed, 2 passed, 73 deselected, 1 warning in 5.30s
```

T5, R16 y el `CAMPOS_CUADRANTE` ya cambiado:

```
$ .venv/Scripts/python -m pytest tests/test_f046_permiso_cierre_api.py -k r16 -q -p no:cacheprovider --tb=line
     17 E   KeyError: 'puede_cerrar_periodo'
17 failed, 91 deselected, 1 warning in 7.83s
$ .venv/Scripts/python -m pytest tests/test_f034_rutas.py -q -p no:cacheprovider --tb=line
      4 E   AssertionError: assert {'empresa', '...trabajadores'} == {'empresa', '...resumen', ...}
4 failed, 5 passed, 1 warning in 6.57s
```

T6, front, «hoy los botones salen sin permiso». Pasaban R18, R19 y R20 (lo de
hoy, que no debe cambiar):

```
$ .venv/Scripts/python -m pytest tests/test_f046_permiso_cierre_front.py -q -p no:cacheprovider -rA --tb=short
E     {'#btn-cerrar': True} != {'#btn-cerrar': False}
E     {'#btn-reabrir': True} != {'#btn-reabrir': False}
E     {'puede': 'sin tocar'} != {'puede': True}
FAILED test_f046_r17_sin_permiso_mes_abierto_ningun_boton[False]   (y [None])
FAILED test_f046_r17_sin_permiso_mes_cerrado_aviso_sin_reabrir[False]   (y [None])
FAILED test_f046_r17_aplicar_cuadrante_solo_true_da_permiso[datos0-True] ... [datos5-False]
FAILED test_f046_r17_al_arrancar_sin_permiso
FAILED test_f046_r19_app_js_no_guarda_ninguna_lista_de_usuarios
FAILED test_f046_r20_registrar_y_exportar_no_dependen_del_permiso
13 failed, 6 passed in 5.53s
```

T7, con `git stash push -q -- infra/`:

```
$ python -m pytest tests/test_f046_docs_infra.py -q -p no:cacheprovider --tb=line
E   AssertionError: no está el bloque de F-046 en create_api_dedicacion.ps1   (x5)
E   assert [] == ['$Global:USU...PERIODO = ""']
E   ValueError: substring not found
E   AssertionError: no está la sección 3 ter de F-046 en README_dedicacion.md
```

T8, con `git stash push -q -- docs/`:

```
$ python -m pytest tests/test_f046_docs_infra.py -k r21 -q -p no:cacheprovider --tb=line
     13 E   AssertionError: no está `#regla-cierre` en docs/ARCHITECTURE.md
      1 E   AssertionError: assert 'Desde F-046' in '## 5 · Qué exponemos ...'
      1 E   ValueError: not enough values to unpack (expected 1, got 0)
      1 E   assert '<a id="regla-cierre"></a>' in '## Semántica de dominio imprescindible ...'
16 failed, 9 deselected in 0.23s
```

## Pasada de campaña (tras el APPROVED de la review principal)

- **Observaciones**: O1, README 3 ter: «En Azure, nunca `local` ni `desconocido`», fijado en
  `test_f046_r22_readme_lleva_el_paso_manual` (RED con `git stash` del README: 1 failed).
  O4, el doble `_PeriodosMem.cambiar_estado(self, anio, mes, estado, usuario)`, con la firma
  del original. O5, ruff a 0 en los tres ficheros de test, con el ruff de la raíz y con el
  de cada servicio (los dos clasifican distinto los imports del servicio: van en su propio
  bloque). Commit `b950d9c`; los tres ficheros, 99 + 19 + 25 `passed`.
- **Mutación** (`python -m harness.mutacion --feature F-046`, sobre `b950d9c`): **7
  generados, 7 muertos, 0 supervivientes**, 0 timeouts, 384,9 s, 4 workers, campaña completa
  (7 ≤ 100). Las cuatro declaraciones de ficheros sin mutantes (`settings`, `errors`,
  `ports`, `routes`) están escritas en `progress/mutacion_F-046.md`.
- **Mutantes a mano sobre la autorización** (7 eran pocos para el riesgo, como en F-078):
  **19 de 19 muertos**: quitar el permiso, comprobarlo después de leer, `commit` antes,
  separadores, normalización de lista y de usuario, vacía = todos, subcadena, entradas
  vacías, cuadrante siempre `true`, vacía = `local`, comprobar `local` en vez del usuario,
  quién/cuándo, y cinco en `app.js`. Tabla en `progress/mutacion_F-046.md`. Ninguno
  destapó un fallo de producción.
- **`init.sh` final** (sobre `141169a`), **sin `[KO]`**, `exit=0`: raíz 2344 passed, 47
  skipped (827,9 s); api 1947 passed (108,1 s); front 790 passed (112,1 s); transfer en verde
  (caché); PUERTA COBERTURA 100,0 % (33/33); PUERTA TAMAÑO impl 211/220; CAPA E2E N/A.

## Salida de `init.sh`

Primera pasada: **un `[KO]`**, mío: `test_f019_r22_ningun_test_lanza_subprocesos_con_timeout_literal`
cazó el `timeout=120` literal del test de PowerShell. Lo escalé con
`escalar_timeout` (`f7806e9`; el guardián no se toca). Segunda pasada, **sin `[KO]`**, `exit=0`:

```
[OK] pytest en verde (con medición de cobertura)      2344 passed, 47 skipped in 1247.07s
[OK] servicio api / front / transfer: pytest en verde (caché del verde de las 12:55-12:59)
[OK] PUERTA COBERTURA: 100.0% de 33 líneas cambiadas cubiertas (33/33, umbral 90% (del nivel critico)...)
[OK] PUERTA TAMAÑO: F-046 dentro de los topes (requirements 141/150, design 220/250, impl 214/220)
[OK] PUERTA CARRIL: N/A (F-046 es de nivel critico: no declara límites)
[OK] CAPA E2E: N/A (ningún servicio declara el bloque e2e)
```

## Pendiente

- MANUAL T11 (M1, local) y T12 (M2, Azure: `az containerapp update` **antes**
  de desplegar la api; después, api y luego front). Los comandos exactos, sin
  valores reales, están en «⚠» de `progress/current.md` y en
  `infra/README_dedicacion.md`, 3 ter. Nadie del arnés ejecuta nada en Azure.
- Push del humano: la rama (tras el cierre) y `azure-apps` `05fc07a`.

## Evidencias

| Evidencia | Valor real |
|---|---|
| Tests | api 1947 passed (177,6 s); front 790 passed (174,2 s); transfer 2021 passed (47,8 s); raíz 2344 passed, 47 skipped (1247 s). Los 19 del front, `passed` con node |
| Cobertura de líneas cambiadas | 100,0 % (33/33), umbral 90 % |
| Mutación | herramienta 7/7 muertos, 0 supervivientes (384,9 s); a mano 19/19 muertos |
| Capa e2e | N/A (`CAPA E2E` de `init.sh`) |
| JS y PowerShell | sin cobertura ni mutación de Python; cubiertos con node (código real de `app.js`) y PowerShell (bloque real de `create_api`) |
