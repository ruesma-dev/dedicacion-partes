<!-- progress/review_F-046.md -->
Revisión completa (pasada 1)

# F-046 · Review principal (`critico`; habrá pasada de evidencias por la mutación exigida)

**Veredicto: APPROVED** sobre HEAD `201ef897c87a731f9d9d0ca09ea8a04368baabcf` (diff `dev...HEAD`; merge-base
`633b90b` = `dev`). Mutación: «pendiente: pasada de evidencias». Recoge O1-O4 antes de esa pasada; si no, vuelven
como bloqueo.

## Nivel de rigor

`critico`, declarado (D1 a, humano 2026-11-28), por el disparador 3, **autorización**: `cerrar_periodo` y
`reabrir_periodo` deciden quién cambia el periodo, y las cuentas de Entra son dato personal. Exige RED,
cobertura ≥ 90 %, mutación exigida (uno por línea, 60 % en [100, 300], 0 supervivientes sin aceptación escrita) y
MANUAL con comando exacto; e2e informativa. `harness/rigor.local.json` no existe y el diff no lo toca.

## Lo verificado por mí (no copiado del informe)

- **`ARNES_SIN_CACHE=1 bash harness/init.sh`**, sin pipes: código 0, `ENTORNO LISTO`, ningún `[KO]`, ninguna suite
  por caché. Raíz `2344 passed, 47 skipped` (18:13), api `1947` (2:38), front `790` (3:07), transfer `2021` (35 s).
  `COBERTURA [OK] 100.0% (33/33)`, contrastada con `services/dedicacion-api/coverage.json` de esta ejecución: las 33
  del alcance en `executed_lines`, ninguna en `missing_lines`. `TAMAÑO` OK (impl 220/220, en el tope); `CARRIL` y
  `CAPA E2E` N/A. `git status`, limpio después.
- **Tests de la feature y vecinos**, con el `.venv` de cada servicio. api `253 passed`: F-046 (99), `f003_esquema`,
  `f034_rutas`, `f024_rutas_empresa` y `f027_deshacer_propio`. front `30 passed`: F-046 (19) en node sin skip, y
  `f008_identidad`. raíz `78 passed`: `f046_docs_infra` con PowerShell real, y `f008_infra_sin_secretos`.
- **RED reproducida** con el test de HEAD sobre el código de antes de cada tarea (`git archive`, scratchpad): T3 en
  `81091a2`, `35 failed, 9 passed`; T4 en `85d6454`, `7 failed, 2 passed`; T6 en `d98ee36`, `13 failed, 6 passed`.
  Idénticos a las trazas del informe.
- **Sondas a mano** sobre una copia (nunca el árbol), solo con `test_f046_permiso_cierre_api.py`; el control sin
  mutar da `99 passed`. **Todas caen** (entre paréntesis, tests caídos). Orden: la puerta bajo `_periodo_o_error`,
  O1 (3, R8); bajo `cambiar_estado`, O2 (29); bajo `commit`, O3 (31). `permisos`: P1 lista vacía = todos (23), P4
  sin descartar vacías (6), P5 sin `clave_usuario` (12), P6 separador solo `,` (22). Rutas: P2 cuadrante con
  `'local'` (4), P3 reabrir autoriza a quien pide (15), P7 cerrar pasa `'local'` (14). P8 ajuste por defecto
  `"local"` (1, R3); P9 reabrir no borra `cerrado_por` (1); P10 `cerrado_por` en minúsculas (1).

## Cómo saltarse el permiso (lo que pidió el líder)

- **Lista vacía o mal formada**: `""`, `"   "` y `" ; , "` dan `frozenset()`: 403 a todos, `local` incluido (R7,
  P1, P4). Una cabecera con separadores (`carla@x;ana@x`) no se trocea. **Mayúsculas y espacios**: `clave_usuario`
  de F-027, reutilizada; el interior no se toca (`ana` no es `ana.perez@…`). Probado con `\t`, `\n` y NBSP.
- **`local` o `desconocido` en Azure**: solo pasan si alguien los pone en la lista. No hay guarda en código (la spec
  no la pide, D7). Lo avisan `INTEGRACION.md` §5 y §7 y `azure-apps`, pero **no el README 3 ter** (O1).
- **`X-Usuario` de fuera**: el proxy no se toca (el diff de `dedicacion-front/interface_adapters` está vacío). Monta
  sus cabeceras desde cero, solo `x-usuario` y `content-type`, y `test_f008_identidad` sigue en verde.
- **Rutas alternativas**: el único `orm.estado =` es `repositories.py:452`, que solo usan `cerrar` y `reabrir`;
  `POST /periodos` nunca reabre y el transfer no toca `periodo`. **El front no decide**: `app.js` solo lee
  `datos.puede_cerrar_periodo === true` (test R19), y el 403 sale por `toast()`, que usa `textContent`.

## Desviaciones declaradas (juzgadas)

1. **`.env.example` con `USUARIOS_CIERRE_PERIODO=local`: correcta.** Lo piden R3 y design §4, y manda la spec
   aprobada, no el encargo. `local` no es una cuenta. La imagen copia el ejemplo (`COPY . .`), pero pydantic solo lee
   `.env`, que excluye `.dockerignore`, y nada copia el ejemplo a `.env`.
2. **T10 hecha por el implementer: aceptable.** `tasks.md` dice «el líder», pero el encargo y `implementer.md` se lo
   pedían. Protocolo cumplido: `pull --rebase`, solo `dedicacion.md`, commit aparte, sin push.

## Checkpoints

**C1** [x] `init.sh` sin caché, exit 0. [x] Existen los siete ficheros (`CLAUDE.md` … `CONVENTIONS.md`).

**C2** [x] Una sola activa, F-046 `in_review`. F-071 (prioridad 4) está `blocked` por decisión del humano. [x] Orden:
F-046 (5) era la primera `todo`. [x] Rama `feature/F-046-permiso-cerrar-periodo`. [x] `current.md` l. 4 describe la
sesión activa (matiz en O3). [x] Barrido: toda `done` tiene entrada en `history.md`.

**C3** [x] Hexagonal: `domain/permisos.py` solo importa `re` y `domain.deshacer`. `application` recibe los
autorizados como dato y no lee la config; la ruta los lee de `settings`. [x] Primera línea con la ruta en los
ficheros nuevos. [x] Sin `print`, `console.log`, TODO, secretos ni dependencias nuevas. [x] Trampas: **escala** y
**postventa**, el diff no las toca; **escritura**, nada nuevo hacia Sigrid y el transfer, sin cambios. `.env` sin
tocar: los tres de la copia principal siguen con fecha del 2026-08-19 y sin la clave nueva.

**C3 bis** N/A: no se toca `docs/referencia/`. **C4 ter** N/A: no existe `harness/rutas_sensibles.json`.
**C3 ter** [x] Citas con fecha y origen: negocio 2026-11-22, punto 6; «ok» a D1-D8 el 2026-11-28, en `ARCHITECTURE`
regla 25 y en design §13. Matiz en O2. **Cuentas reales**: barrí `[\w.]+@[\w-]+` en lo añadido por el diff, en
`progress/` de la rama y en `05fc07a`. Solo salen `@ejemplo`, `@x` y `nombre@dominio`.

**C3 quater** (design §12: «Sí») [x] `05fc07a` toca solo `dedicacion.md` (+25 −1). [x] Commit aparte; su SHA y su
ruta, en el impl. [x] Sin push (`azure-apps` va 3 por delante de `origin`). [x] Coincide con la Frontera: la variable
en §3 sin valores; el 403, `puede_cerrar_periodo` y las tres columnas de la base propia en §5; la cadena de identidad;
la fila de §7. Marcado «sin desplegar».

**C4** [x] Cada requisito tiene su test, en verde (tabla). [x] Sin red ni BBDD: UoW, sesión y DOM falsos, y
PowerShell sin `az`. [x] M1 y M2 en «⚠» de `current.md`, con su comando exacto. [x] Dobles cruzados a mano, porque el
repositorio no tiene comprobación automática. `_UowMem` casa con `UnitOfWork`, y `_SesionPeriodo.scalars().one()`
con `Session`. La llamada de producción, `cambiar_estado(anio, mes, estado.value, usuario)`, casa con la firma real y
con la del protocolo (`inspect.signature(...).bind`). `_PeriodosMem.cambiar_estado(..., *usuario)` admite
posicionales que el real rechaza, pero no da verde falso: `r11_la_ruta…` y `r12_la_ruta…` fijan la tupla exacta de 4
elementos (O4). Es el único doble de `cambiar_estado` del árbol.

**C4 bis**
- [x] Nivel declarado. [x] Fase RED: trazas de T1-T8 en el impl; T3, T4 y T6, reproducidas. [x] Cobertura `[OK]`,
  100 % (33/33), contrastada.
- **Pendiente: pasada de evidencias:** totales de `mutacion_F-046.md` (recálculo y reejecución si < 60 s), coste por
  mutante, «⚠ CAMPAÑA NO VÁLIDA», RM1, RM2, RM5, RM6, campaña manual, supervivientes y su análisis, PODADO y las
  filas de mutación y workers de «Evidencias».
- **RM7, adelantado:** R8 (el permiso, antes de leer, de cambiar y de `commit`) cae con O1, O2 y O3, siempre con
  tests de F-046. Si el delta no toca `use_cases.py:790-797`, la pasada de evidencias puede darlo por hecho.
- [x] «Evidencias» completa salvo la mutación. Capa e2e N/A: `CAPA E2E: N/A` y ningún requisito `(capa: e2e)`.
  [x] Ningún N/A sin motivo.

**C5** [x] T1-T10 y T13 en `[x]`, cada una con su commit `F-046 Tn:` (T7 en `b15abb3` y `f7806e9`; T10 en
`azure-apps`). T11 y T12 son las MANUAL M1 y M2 del humano y constan en `current.md`. [x] Sin artefactos sin
trackear. [x] `features.json` dice `in_review` con `spec_aprobada`; su descripción, en O2.

## Trazabilidad requisito → test (prefijo `test_f046_`)

| R | Test(s) |
|---|---|
| R1-R3 | api `r1_*`, `r2_*`, `r3_*` (×3); raíz `r3_vars…`, `r3_ningun_fichero…`, `r3_create_api…` |
| R4-R10, R14 | api `r4_*`, `r5_*`, `r6_*` (×16, mensaje y 403), `r7_*` (×18), `r8_*` (×5), `r9_*` (×4), `r10_*`, `r14_*` (×3) |
| R11-R13, R15, R16 | api `r11_*`, `r12_*` (×3), `r13_*` (×2), `r15_*` (×2), `r16_*` (×17); `test_f034_rutas` |
| R17-R20 · R21, R22 | front `r17_*` (×11), `r18_*`, `r19_*`, `r20_*` · raíz `r21_*` (×16), `r22_*` (PowerShell real, README) |
| R23 · R24 | `azure-apps` `05fc07a` (C3 quater) · MANUAL M1 (T11), del humano |

## Cambios requeridos: ninguno

## Observaciones (no bloquean ahora; la pasada de evidencias comprueba que se recogieron)

- **O1 · `infra/README_dedicacion.md` 3 ter (l. 183-220)** no avisa de que `local` y `desconocido` no se ponen en
  Azure, aunque design §11 dice que lo dice el README. Añadir la línea («en Azure, nunca `local` ni `desconocido`:
  abrirían el cierre a toda petición sin identidad») y fijarla en `test_f046_r22_readme_lleva_el_paso_manual`.
- **O2 · `features.json` l. 770** (y `BACKLOG.md`, que se genera de ahí): la descripción de F-046 acaba en «con D1-D8
  ABIERTAS». Añadir «2026-11-28: D1-D8 decididas en la (a), "ok"».
- **O3 · `progress/current.md` l. 498**: «F-078 (`in_review`)», cerrada desde el 2026-11-27 (l. 6). Rastro del líder.
- **O4 · `test_f046_permiso_cierre_api.py` l. 173**: con la RED ya hecha, el doble debe llevar la firma del original,
  `cambiar_estado(self, anio, mes, estado, usuario)` (C4 b).
- **O5 · ruff:** los tests nuevos suman 8 avisos. api: l. 200 y 486 (I001), l. 420, 447 y 460 (UP017). front: l. 79
  (PLW1510) y l. 185 (ISC004). raíz: l. 137 (PLW1510). Los ficheros de producción, con los mismos que en `dev`.
- **Sugerencias, no se exigen.** S1: que `create_api` avise si la lista trae `local` o `desconocido`. S2: reabrir un
  mes abierto (o cerrar uno cerrado) reescribe `reabierto_*`/`cerrado_*`, la semántica de siempre (sin 409).

## Para la pasada de evidencias y automejora

- **Alcance recalculado:** 10 ficheros, 114 líneas, **7 mutantes** (< 100: entran todos): `use_cases` l. 790 `not`
  y l. 798 `==`, `permisos` l. 35 `in`, `orm_models` l. 139 `timezone`, `repositories` l. 456 `==`, `app` l. 43 y
  `schemas` l. 311. Sin mutantes: `routes`, `settings`, `errors` y `ports` (apoyo: P2-P8). **RM6:** ninguna guarda
  `is None`. `app.js` y los `.ps1` no se mutan: los cubren 19 tests node y PowerShell real.
- **Automejora (propuesta para `CHECKPOINTS.md` C4 b, no aplicada):** nombrar el caso `*args`/`**kwargs`. Un doble
  que los pone donde el original tiene parámetros fijos acepta por construcción lo que el original rechaza. Solo vale
  si un test fija la llamada exacta, y entonces se dice en el informe, como en O4.
