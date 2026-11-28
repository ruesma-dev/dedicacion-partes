<!-- progress/review_evidencias_F-046.md -->
Revisión de evidencias desde 201ef89 (pasada 2; HEAD `d0fc4b1bb352eb760c8419a2f79e922d09e7aba3`)

# F-046 · Review de evidencias (`critico`)

**Veredicto: APPROVED** sobre HEAD `d0fc4b1`. Principal: APPROVED sobre `201ef89` (`progress/review_F-046.md`, que
está en su tope de 140 líneas: por eso esta sección va en fichero aparte).

## Nivel de rigor

`critico`, declarado en `features.json` (D1). Puertas: RED, cobertura ≥ 90 %, **mutación exigida** (uno por línea,
60 % en [100, 300], 0 supervivientes sin aceptación escrita), RM1-RM7, MANUAL con comando exacto; e2e informativa
(N/A: `CAPA E2E: N/A`, ningún requisito `(capa: e2e)`). El delta no toca `harness/rigor.local.json` (no existe).

## Delta revisado (`git diff 201ef89..HEAD`)

- **Producción: idéntica a la aprobada.** `git diff --quiet 201ef89 HEAD` sobre `application`, `domain`,
  `infrastructure`, `interface_adapters`, `config` de la api y `static` + `interface_adapters` del front: sin cambios.
  En `services/` solo cambian los dos ficheros de test de F-046. Lo demás: `infra/README_dedicacion.md`,
  `tests/test_f046_docs_infra.py`, `features.json`, `BACKLOG.md` y `progress/`.
- `use_cases.py:790-797` no se toca: el RM7 adelantado por la principal (R8 con O1-O3) vale, y lo he repetido (abajo).

## Lo verificado por mí

- **`ARNES_SIN_CACHE=1 bash harness/init.sh`** en el worktree, sin pipes: código 0, `ENTORNO LISTO`, ningún `[KO]`, suites sin caché. Raíz `2344 passed, 47 skipped`
  (13:16), api `1947 passed`, front `790 passed`, transfer `2021 passed`. `COBERTURA [OK] 100.0% (33/33)`; `TAMAÑO` OK
  (review 140/140, impl 214/220).
- **Tests de F-046** con el `.venv` de cada servicio, en el worktree: api `test_f046_permiso_cierre_api.py` +
  `test_f027_deshacer_propio.py` **125 passed**; front `test_f046_permiso_cierre_front.py` **19 passed** (node, sin
  skip); raíz `test_f046_docs_infra.py` + `test_f008_infra_sin_secretos.py` **78 passed**. `git status` limpio.

## C4 bis · campaña (lo pendiente de la principal)

- [x] **Informe generado por la herramienta**, sin «⚠ CAMPAÑA NO VÁLIDA», `Sin veredicto (base rota)` = 0, línea base
  declarada (133 s en los 4 workers). `.json` (`fiable: true`, `sha` = `b950d9c`, 7 generados, 7 candidatos, 7
  evaluados, los 7 `muerto`) cuadra fila a fila con la tabla del `.md`.
- [x] **Recálculo independiente** (`alcance_de_feature` + `generar_mutantes`, puro, guion en mi scratchpad):
  diff `633b90b..feature/F-046-permiso-cerrar-periodo`, **10 ficheros, 114 líneas, 7 mutantes**, en las mismas líneas
  (`use_cases` 790 y 798, `permisos` 35, `orm_models` 139, `repositories` 456, `app` 43, `schemas` 311). Coincide.
- [x] **Campaña no reejecutada: 384,9 s según el informe** (> 60 s): recálculo puro + RM1-RM6 + muestra reproducida.
- [x] **RM1:** medida en `b950d9c`; de ahí a HEAD solo cambian `progress/` (`git diff --stat b950d9c..HEAD`), y la
  producción de `b950d9c` es la de `201ef89`. El alcance medido es el aprobado.
- [x] **RM2:** media 55,0 s frente a línea base 133 s (41 %, no un salto de orden de magnitud; legítimo con `-x` y
  7/7 muertos). `7 × 55,0 = 385` ≈ «Tiempo total» 384,9 s: coherente.
- [x] **RM3:** ningún muerto es equivalente. El dudoso, `use_cases:798` `==`→`!=`, solo cambia el texto del log;
  lo caza `test_f046_r14_*` (caplog: «cerrado»/«reabierto»), y en mi copia da **2 failed**. `orm_models:139`
  `timezone=False` cambia el tipo de la columna (`TIMESTAMP WITH TIME ZONE`), lo fija `r13_columnas_nulables_*`.
- [x] **RM5:** no se declara ningún equivalente. **RM6:** ninguna guarda quitada (el delta no toca producción).
- [x] **Supervivientes: 0**, ninguno en PENDIENTE. **Poda:** no hay mapa ni selección (filas n/d): todo con la suite
  entera.
- [x] **Ficheros sin mutantes** (`settings`, `errors`, `ports`, `routes`): las cuatro declaraciones están escritas,
  ninguna en PENDIENTE. **Prueba de control** (`generar_mutantes` sobre el fichero entero, sin exclusión de alcance):
  `settings` 9, `ports` 1, `routes` 53 → el generador funciona y el cero del alcance es legítimo (una cadena vacía por
  defecto, una firma, llamadas y argumentos). `errors` da 0 también entero: solo hay clases con docstring, sin
  operadores; legítimo (su 403 lo mató `app.py:43`, y A1/J* cubren el resto).
- [x] **Muestra reproducida** sobre una COPIA (`git archive HEAD` en mi scratchpad, nunca el árbol), solo con los
  tests de F-046, control sin mutar `99 passed` (api) y `19 passed` (front). Automáticos: `use_cases:790` `not` →
  **44 failed**; `permisos:35` `in`→`not in` → **74 failed**; `use_cases:798` → **2 failed**. Todos muertos.
- [x] «Evidencias» con la fila de mutación (7/7, 384,9 s, 19/19 a mano) y los 4 workers (`impl_F-046.md` l. 170).

## Mutantes a mano sobre la autorización (19)

El texto exacto original → mutado de los 19 está en `mutantes_a_mano.py` (scratchpad de la sesión, fuera del repo);
lo he leído y he reproducido al pie de la letra **7 de ellos** sobre la copia, con resultado **idéntico al informe**:

| Mutante | Camino para saltarse el permiso | Informe | Mío |
|---|---|---|---|
| A2 permiso tras `_periodo_o_error` | orden (R8) | 3 failed | 3 failed |
| A7 `not autorizados or …` | lista vacía = todos | 23 | 23 |
| A8 `any(clave in a for a …)` | subcadena | 7 | 7 |
| A11 `… or "local"` en `_autorizados` | `local` por defecto | 6 | 6 |
| J1 `!== false` | front: permiso salvo `false` | 5 | 5 |
| J3 «Cerrar» sin `!puede` | front: botón sin permiso | 2 | 2 |
| J5 `puedeCerrarPeriodo: true` al nacer | front: estado inicial | 1 | 1 |

Y tres propios, no del informe, para los huecos que veía: **X1** reabrir pasa `"local"` en vez del usuario → 11
failed; **X2** `uow.commit()` antes de `_periodo_o_error` (tras el permiso) → 7 failed; **X3** normalización a medias
(`usuario.lower()` sin `strip`) → 3 failed. Muertos los tres.

Cobertura de los caminos que pidió el líder: **lista vacía** (A7, A9, A11), **normalización** (A5, A6, X3; separador
A4), **subcadena** (A8), **`local`** (A11, A12, X1), **orden de comprobación** (A1, A2) y **commit** (A3, X2). El
front no decide (J1-J5 solo prueban que pinta lo que dice la api).

**RM7** (puerta que protege un orden): la puerta baja un paso bajo cada colaborador que dice preceder —leer el
periodo (A2), cambiar el estado y el `commit` (O2 y O3 de la principal; A3)— y la suite de F-046 se pone en rojo en
todos. Lo cazan tests de F-046 (corrí solo su fichero): no hace falta repetir sin `-x`.

## O1, O4 y O5 (observaciones de la principal)

- [x] **O1:** `infra/README_dedicacion.md` l. 190-192: «**En Azure, nunca `local` ni `desconocido`**: … abriría el
  cierre a toda petición sin identidad». Lo fija `tests/test_f046_docs_infra.py` l. 193-196. **RED reproducida**: con
  el README de `201ef89` sobre una copia, `test_f046_r22_readme_lleva_el_paso_manual` → 1 failed; con el de HEAD, 1
  passed.
- [x] **O4:** el doble `_PeriodosMem.cambiar_estado(self, anio, mes, estado, usuario: str)` (api l. 173-174) tiene la
  firma de `PgPeriodoRepository.cambiar_estado` (`repositories.py` l. 443-444); sin `*args`.
- [x] **O5:** `ruff check` a 0 en los tres ficheros de test, con el ruff de la raíz y con el de cada servicio. Los
  cambios no debilitan: `timezone.utc`→`UTC` es el mismo objeto; `check=False` explicita lo que había (se sigue
  afirmando `returncode == 0`); el reordenado de imports y `dialecto = postgresql.dialect()` no cambian ninguna
  aserción; `delenv` sigue antes de construir `Settings`. Producción sin cambios en el delta (mismo ruff que la
  aprobada, que ya igualaba a `dev`).

## O2, O3 y el rastro

- [x] **O2:** `features.json` l. 770 y `BACKLOG.md` l. 131 acaban en «2026-11-28: D1-D8 decididas en la (a) por el
  humano ("ok"); rigor subido a `critico` (D1)».
- [x] **O3:** `current.md` l. 498: «F-078 (cerrada el 2026-11-27, pendiente de desplegar)».
- [x] `current.md` l. 4 dice lo que hay (principal APPROVED, pasada de campaña con sus números, siguiente: esta
  review) y l. 494-497 lo que falta: M1 (local) y M2 (Azure) con comandos exactos, **`az containerapp update
  --set-env-vars` ANTES de desplegar la api** y su comprobación con `az containerapp show`, y el push de
  `azure-apps` `05fc07a` (`pull --rebase` y después `push`).
- [x] **Ninguna cuenta real**: en `git diff dev...HEAD` y en `progress/*F-046*` + `current.md` solo salen dominios
  de ejemplo (`@ejemplo`, `@ejemplo.es`, `@x`, `nombre@dominio`) y marcadores `<cuenta1>`.

## Cambios requeridos: ninguno

## Observaciones (no bloquean; recoger antes del cierre o al pasar a `human_review`)

- **O-E1 · `progress/mutacion_F-046.md`, tabla «Mutantes a mano»:** solo trae nombre, fichero y nº de fallos; el texto
  exacto original → mutado vive en `mutantes_a_mano.py`, en el scratchpad (efímero). Copiar ese guion (o las 19
  sustituciones) a `progress/` para que la campaña a mano quede reproducible cuando el scratchpad se borre.
- **O-E2 · `progress/current.md` l. 4:** al pasar a `human_review`, que liste también el **push pendiente de la
  rama** (o de `dev` tras el merge) junto al de `azure-apps` `05fc07a`, como hace la entrada de F-078 (l. 6).

## Automejora (propuesta, no aplicada)

- `reviewer.md` punto 4 exige el texto original → mutado solo «si la campaña automática se **sustituyó** por una
  MANUAL». En `critico` los mutantes a mano **complementan** la campaña (F-078, F-046) y son la evidencia del riesgo
  central; propongo exigir la misma tabla reproducible (fichero, línea, texto exacto) también cuando complementan.
