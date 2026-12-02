<!-- progress/review_evidencias_F-079.md -->
Revisión de evidencias desde da2ba39

# F-079 · Review de evidencias (`critico`)

**Veredicto: APROBADO** (APPROVED) sobre HEAD `f828683`. Pasada principal: APROBADA sobre `da2ba39`
(`progress/review_F-079.md`), sin cambios requeridos y con O1-O5 para esta pasada.
**Condición de cierre (no la cumple el arnés, sino el humano):** los 7 supervivientes de la herramienta y E3, E5 y E6
de la campaña a mano son equivalentes por mi juicio, pero en `critico` necesitan la **aceptación escrita del humano**
antes de `done` (en `human_review`, en `progress/`). Si el humano no la da, se matan o se reabre la feature.

## Delta revisado (`git diff da2ba39..HEAD`)

- **Producción, intacta:** en `services/` solo cambian `tests/test_f079_pipeline.py` y `tests/test_f079_posiciones.py`.
  Nada más fuera de `progress/`, `BACKLOG.md`, `features.json` (`spec_aprobada`) y `tasks.md` (T11 `[x]`).
- **Tests nuevos, leídos:** `r2_el_titular_va_antes_aunque_su_registro_id_sea_mayor` (E1, `registro_id` 99999999),
  `r2_las_incidencias_antes_que_el_cierre_de_la_persona` (E2, cierre de octubre detrás de incidencias de noviembre),
  `r16_lectura_que_falla_en_la_fase_v_no_escribe_vinculados` (O1), `r8_bloque_y_posicion_son_inmutables` (los dos
  `frozen=True`) y `lecturas_pos == [[777]]` en `r6_el_vinculado_al_cero…`. Aserciones concretas, sin debilitar nada.

## Lo verificado por mí

- **`ARNES_SIN_CACHE=1 bash harness/init.sh`** (worktree, sin pipes, solo): código 0, `ENTORNO LISTO`, ningún `[KO]`.
  Raíz `2344 passed, 47 skipped`, api `1947`, front `790`, transfer `2119`. `COBERTURA [OK] 100.0% (145/145)`,
  `TAMAÑO`, `CARRIL` N/A y `CAPA E2E` N/A. `test_f059_r9`, verde a la primera. Avisos: F-071 `blocked`, ruff 441.
  `git status` limpio después.
- **Recálculo puro** (`harness.alcance.alcance_de_feature` + `harness.mutacion.generar_mutantes`, script en mi
  scratchpad): 343 líneas en alcance, **91 mutantes**, 49 líneas con mutante (= 49 candidatos, uno por línea), fichero a
  fichero igual que el informe (101/23, 52/4, 139/55, 14/1, 37/8). 49 ≤ tope 100 del nivel: sin muestreo, correcto.
- **Los 7 supervivientes existen** como mutantes reales con el mismo operador y el mismo texto original → mutado (los
  siete, no una muestra). El `.json` cuadra: 49 entradas, 42 `muerto` y 7 `superviviente`, `fiable: true`.
- **Campaña no reejecutada:** 354,0 s (incremental) y 811,7 s (1.ª, en `33936ec:progress/mutacion_F-079.md`), ambas
  > 60 s. Vale el recálculo más RM1-RM7 y las reproducciones de abajo.

## C4 bis (puntos pendientes de la principal)

- [x] **Totales reales y verificados:** 91 generados, 49 evaluados, 42 muertos, 7 supervivientes, 0 timeouts,
  0 indeterminados (recálculo arriba).
- [x] **Incremental** (fila «Modo»): reutiliza de `f750ea0`, que **es antepasado** de `33936ec` (`merge-base
  --is-ancestor`); entre ambos solo cambian `test_f079_posiciones.py` y `progress/`, así que los muertos reutilizados
  siguen muertos. Control: 5 muertos de antes, reevaluados; salen muertos (42 = 35 reutilizados + 5 de control + 2
  `frozen` que mueren ahora; los 7 supervivientes son 7 de los 9 de antes).
- [x] **Coste por mutante:** 1.ª, 811,7 × 4 ÷ 49 = 66 s; incremental, 354 × 4 ÷ 14 = 101 s. Muy por encima de 1 s.
- [x] **Sin «⚠ CAMPAÑA NO VÁLIDA»** y «Sin veredicto (base rota)» = 0; corrió la línea base (4 workers, 64 s).
- [x] **RM1:** SHA medido `33936ec…` (completo). De ahí a HEAD solo cambian `progress/` y `tasks.md`: ningún fichero
  del alcance ni de tests. La campaña vale para HEAD.
- [x] **RM2:** incremental, línea base 64 s y media 25,3 s (0,4×; 354/14 = 25,3, cuadra); con la suite entera 58,7 s.
  1.ª: base 66-98 s y media 16,6 s (0,25×; 811,7/49 = 16,6), con `-x` y 40 de 49 muertos. Sin salto de orden.
- [x] **RM3:** ningún mutante que yo juzgue equivalente sale muerto. Los dos `frozen=True → False` (posiciones l. 35,
  modelo l. 276) **no** son equivalentes: los mata un test que afirma `FrozenInstanceError`, comportamiento observable.
- [x] **RM5** (una muestra elegida por mí): **S4** `registro_pipeline.py:1508` `and → or`, aplicado en una copia
  `git archive` en mi scratchpad, suite entera del transfer: **código 0, 2115 passed, 4 skipped**. Sobrevive de verdad.
- [x] **RM6:** el delta no toca producción: ninguna guarda quitada. Las guardas de R8/R14/R15 siguen y las vigilan
  RM6a, RM6b, B6, C1, C2 y C3 de la campaña a mano.
- [x] **RM7**, en la copia, sin `-x` y **solo con los tests de F-079** (`test_f079_pipeline/posiciones/sql`):
  - **T:** la lectura de posiciones de la fase T, por debajo de su `escribir` (lee `{}` antes, la lectura real
    después): **11 failed**, entre ellos `r16_lectura_que_falla_no_escribe_nada_de_la_fase`.
  - **V:** lo mismo en `EscrituraVinculados`: **10 failed**, entre ellos `r16_…_fase_v_no_escribe_vinculados` (O1).
  - El RM7 de `mutantes_a_mano` caía primero en `test_f044_mutacion` (otra feature); con esta repetición caen tests
    propios de F-079 en las dos fases: la feature ve el orden por sí misma.
- [x] **Campaña manual** (`progress/mutantes_a_mano_F-079.md`): una fila por mutante con el texto exacto
  original → mutado, script, salida y `git status` limpio. **Reproducidas al pie de la letra dos filas** en la copia,
  suite entera con `-x`: **A4** muere en `test_f079_r2_incidencias_por_fecha_y_el_inicio_antes_que_el_fin` y **B5**
  en `test_f079_r7_vinculado_de_titular_editado_con_synckey_ajena`, los mismos tests que declara.
- [x] **Supervivientes con análisis completo**, ninguno en `PENDIENTE`, cada uno reproducido en serie (código 0).
- [x] **PODADO:** selección de tests apagada, «Podados» n/d: nada se dio por muerto sin ejecutarse.
- [x] **«Evidencias»** con la fila de mutación (herramienta y a mano) y la capa e2e N/A. Workers: 4, en «Pasada de
  campaña» y en el informe de mutación (ver O-E1).
- [x] **Capa e2e:** N/A (`CAPA E2E: N/A`, ningún requisito `(capa: e2e)`): nada que reejecutar.

## Juicio de las equivalencias (código leído, no el informe)

| Superviviente | Juicio | Por qué |
|---|---|---|
| 1 `pipeline:1384` `is not None` → truthy | Equivalente | Único origen: `rachas.py` l. 432, `inicio.hmoide` (identidad de Sigrid, > 0). Línea de `dev`, movida |
| 2 `pipeline:1400` cierres `2 → 3` (E3) | Equivalente | El suborden solo se compara dentro del bloque de una persona (`_posiciones_fase_t`): 0 < 1 < 3 |
| 3 `pipeline:1505` `or 0 → or 1` (E6) | Equivalente | `reglas_porcentajes` omite `not recurso_ide` (None y 0) y `reglas_vinculados` omite sus vinculados |
| 4 `pipeline:1508` `and → or` | Equivalente | En `pf.acciones`, `hmores_ide` solo se asigna en l. 862 junto a `ya_registrado` (`base` no lo lleva). RM5 |
| 5 `vinculados:696` `(None, 0) → (None, 1)` (E5) | Equivalente en la práctica | Solo cambia frente a un titular sin nombre con `recurso_ide` 0 o 1, y solo si falta en `orden_persona` |
| 6 `posiciones:108` `not siguiente` | Equivalente | `siguiente` > `ancla` ≥ 0 (negativas y None salen en l. 105): nunca 0 |
| 7 `posiciones:134` `not nuevas` | Equivalente | `_en_hueco` da None o `len(pesos)` ≥ 1 elementos (bloques vacíos saltan en l. 130) |

Ninguna hay que llevarla al humano como «no equivalente» ni matarla. Todas, a su aceptación escrita (condición arriba).

## O1-O5 de la principal: recogidas

- **O1** [x] `lecturas_pos == [[777]]` en `r6_el_vinculado_al_cero…` y `r16_…_fase_v` nuevo; C3 de la campaña a mano
  muere ahora, y RM7-V cae en `r16_…_fase_v`.
- **O2** [x] E1 y E2 muertos con test (los dos de arriba); E3, E5 y E6, equivalentes (tabla).
- **O3** [x] `spec_aprobada: "2026-12-02"` en `features.json` y `BACKLOG.md` («reviewer», en QA) versionado
  (`3722346`); `init.sh` no deja nada sin commit.
- **O4** [x] MANUAL T8-T10 en «⚠ Lo que espera al humano» de `current.md`, con el `curl …/health`, el `estado` y T12.
- **O5** [x] `ruff check` de los dos tests de F-079: limpio. El impl corrige el dato (439 en `dev`, 441 en HEAD: los
  2 UP045 de `registro_models.py`); `init.sh` da 441.

## Cambios requeridos: ninguno

## Observaciones (no bloquean)

- **O-E1:** la tabla «Evidencias» no dice los workers (están en «Pasada de campaña» y en el informe de mutación: 4).
  Añadirlos a la fila de mutación si se vuelve a tocar el impl.
- **O-E2 (cierre):** antes de `done`, en `progress/`: aceptación escrita del humano de los 7 + 3 equivalentes, MANUAL
  T8-T10 con resultado real (`progress/manual_F-079.md`) y T12 con su SHA de `azure-apps` (C3 quater).

## Automejora (para `reviewer.md`, no aplicada)

- RM7 manda «bajar la puerta un paso», pero no cómo hacerlo sin cambiar también el valor que la puerta produce. Lo que
  ha funcionado aquí: dejar la lectura **real** por debajo del `escribir` y usar un resultado vacío arriba; y comprobar
  en la lista de fallos que cae el test que afirma el orden (aquí `r16_*`), no solo tests de valores.
