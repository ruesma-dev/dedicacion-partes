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
`[periodo] cerrado 11/2026 por <usuario>`. Quién cerró no sale en ninguna
respuesta (D6). El cuadrante trae `puede_cerrar_periodo` del que pregunta, y
`app.js` solo enseña los dos botones con un `true` (`false`, `null` o la clave
ausente los ocultan). El 403 sale por el toast de siempre. El proxy del front
y el transfer no se tocan.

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

- api: `domain/permisos.py` (nuevo), `domain/errors.py` (`SinPermisoPeriodo`),
  `domain/ports.py` (`cambiar_estado(..., usuario)`), `config/settings.py`
  (`usuarios_cierre_periodo: str = ""`), `.env.example`,
  `application/use_cases.py` (`CambiarEstadoPeriodo`),
  `infrastructure/db/orm_models.py`, `infrastructure/db/repositories.py`,
  `interface_adapters/api/{app,routes,schemas}.py`.
- front: `static/js/app.js` (`state.puedeCerrarPeriodo`, `aplicarCuadrante`,
  `renderCabecera`). `index.html` y el proxy, sin tocar.
- infra: `00_vars_dedicacion.ps1`, `create_api_dedicacion.ps1` (UTF-8 con BOM,
  CRLF, ASCII, como estaban), `README_dedicacion.md` (§3 ter).
- docs: `ARCHITECTURE.md` (regla 25 `#regla-cierre` y endpoints),
  `INTEGRACION.md` (§3, §5, cadena de identidad y una fila en §7).
- Tests nuevos: `services/dedicacion-api/tests/test_f046_permiso_cierre_api.py`
  (99), `services/dedicacion-front/tests/test_f046_permiso_cierre_front.py`
  (19, en node), `tests/test_f046_docs_infra.py` (25, uno de ellos ejecuta en
  PowerShell el bloque real de `create_api`).
- Test cambiado (lista CERRADA de requirements §6, sin otro):
  `services/dedicacion-api/tests/test_f034_rutas.py`, `CAMPOS_CUADRANTE` +
  `"puede_cerrar_periodo"`. Ningún otro test anterior se tocó ni se puso rojo.

## Decisiones y desviaciones

1. **`.env.example` con `USUARIOS_CIERRE_PERIODO=local`**, como dicen R3 y
   design §4. El encargo del líder decía «vacía en `.env.example` e
   `infra/00_vars_dedicacion.ps1`». Sigo la spec aprobada: `local` no es una
   cuenta ni un dato personal, y con la variable vacía el M1 del humano no
   podría cerrar en local (D7). En `infra/` sí va vacía. Si el líder prefiere
   vacía también en el ejemplo, es una línea más el test de R3.
2. **T10 la hice yo** (la tarea dice «el líder»). Lo pedían `implementer.md`
   («Documento del ecosistema»: la frontera es «sí» y `CLAUDE.md` declara
   `azure-apps`) y el encargo. Hice `pull --rebase` antes (sin conflicto, ya
   estaba al día), toqué solo `dedicacion.md`, en un commit aparte y sin push.
   Lo marqué «sin desplegar a 2026-11-28», como hizo F-078.
3. **RED de T7 y T8 con `git stash`**: en T7 escribí los scripts antes que el
   test. La fase RED la demostré ejecutando los tests contra el árbol sin esos
   cambios (`git stash push -- infra/` o `-- docs/`, pytest, `git stash pop`).
   Las trazas están abajo.
4. **R18 con el mes abierto**: `#btn-reabrir` no lleva `oculto` (design §8:
   `oculto` solo si `!puede`), pero está dentro de `#aviso-cerrado`, que sí lo
   lleva, así que no se ve. El test lo dice así.
5. **R19 sin código nuevo** (design §8): el test pasa desde el principio y fija
   que el 403 llega al toast de error, por el `api()` real con un `fetch`
   doble, sin `cargarPeriodo`.
6. `#regla-cierre` va como punto 25 de «Semántica de dominio». No la añadí a
   la lista de anclas de la cabecera: esa lista es la de las reglas que vigila
   `test_f002_fuente_unica.py` del transfer.
7. En `INTEGRACION.md` añadí una fila a §7 («vaciar o quitar la variable»).
   R21 no la pide, pero es lo que se rompe; también está en `azure-apps`.
8. `create_api` **no aborta** si la variable falta o está vacía: un
   `Write-Warning` que nombra la variable y el README, 3 ter. La variable no
   entra en la lista de obligatorias del `foreach`.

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

## Tests por requisito

R1-R2 `test_f046_r1_*`, `r2_*` · R3 `r3_*` (api y raíz) · R4-R10 `r4_*` … `r10_*` ·
R11-R13 `r11_*`, `r12_*`, `r13_*` (este, con `esquema.alters_faltantes`) · R14
`r14_*` · R15 `r15_*` · R16 `r16_*` (8 casos × mes abierto y cerrado) ·
R17-R20 `test_f046_permiso_cierre_front.py` · R21-R22 `test_f046_docs_infra.py` ·
R23 revisión del reviewer (`azure-apps` `05fc07a`) · R24 MANUAL M1.

## Salida de `init.sh`

PENDIENTE_INIT

## Pendiente

- MANUAL T11 (M1, local) y T12 (M2, Azure: `az containerapp update` **antes**
  de desplegar la api, y después api y luego front). Los comandos exactos, sin
  valores reales, están en «⚠ Lo que espera al humano» de `progress/current.md`
  y en `infra/README_dedicacion.md`, 3 ter. Ni el implementer ni el líder
  ejecutan nada contra Azure.
- Push del humano: la rama de la feature (tras el cierre) y `azure-apps`
  `05fc07a`.
- La campaña de mutación (exigida en `critico`), en la pasada de campaña,
  tras el APPROVED del reviewer principal.

## Evidencias

PENDIENTE_EVIDENCIAS
