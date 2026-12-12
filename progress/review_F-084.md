<!-- progress/review_F-084.md -->
Revisión incremental desde 662faa6 (pasada 2)

# F-084 · Review principal (`critico`; queda la pasada de evidencias por la mutación exigida)

**Veredicto: APROBADO** (APPROVED) sobre HEAD `62c7f45` (delta `662faa6..62c7f45`).

La pasada 1 (`56c9123`, sobre `662faa6`, feature entera) fue RECHAZADA por B1 y B2, ninguno en el código de producción.
Los dos están resueltos. No había un SHA aprobado: parto del revisado, y lo que allí quedó sin objeción se da por bueno
porque el delta **no toca producción** (solo `test_f084_casado.py`, documentos, spec y rastro). Sin bloqueos; quedan 3
observaciones menores.

## Nivel de rigor

`critico`, declarado en `features.json`; disparador 2 (design §0). Exige fase RED, cobertura ≥ 90 %, mutación con 0
supervivientes sin test o aceptación escrita del humano, y MANUAL. La e2e es informativa. No hay `rigor.local.json`.

## Los puntos de la pasada 1

| Punto | Estado | Qué he comprobado |
|---|---|---|
| **B1**, `viaje` sin documentar | **Resuelto** | `docs/INTEGRACION.md` §5 (l. 564-568) y §7 (l. 824), y `azure-apps/dedicacion.md` l. 790-794 y 1008. Lo que dicen es lo que hace el código (abajo). Premisa corregida en design §7, `tasks.md` l. 4, `current.md` l. 4 e impl; no quedan restos del «no aplica» |
| **B2**, m2 y m3 sin test | **Resuelto** | Tests nuevos `r7_el_empate_exacto_no_se_repite_con_la_fonetica` y `r8_sin_descripcion_cuentan_como_iguales` (2 casos). Repetidos mis 13 mutantes en una copia de `62c7f45`: m2 cae con 1 fallo, m3 con 2, y los otros 11 siguen muriendo |
| **O1**, hojas sin `res` | Cerrada | R8 a la letra («o ninguna la tiene»), fijada con test. La medida (4 de 45.076 partidas) la aporta el líder; no la he repetido. Ver O1 de abajo |
| **O2**, viaje «la del trabajador» | Cerrada | Riesgo en design §9 y aviso en «⚠» de `current.md`, antes de vincular los `VIAJE` |
| **O3**, rastro en `current.md` | Cerrada | Entrada de F-084 en «⚠» con M1-M2, T12, equivalentes, push y despliegue; la línea «Hoy» es del 2026-12-12 |
| **O4**, «copia» en `CLAUDE.md` | Anotada | En «⚠», para proponerla al cerrar |

**Lo que afirman los documentos, contra el código.** Los tres `origen` son los de `reglas_vinculados.py`. «Son seis»:
`METODOS_PROPUESTA_PROPIA` tiene seis. Transfer nuevo con api vieja: la api de `dev` no tiene `viaje` en
`METODOS_PROPUESTA_VINCULADO`, así que no lo guarda, y sin guardada `partida_definida_del_vinculado` devuelve «sin
partida», a confirmar; nunca propone otra. `capitulo_ci4` no sale en ningún otro documento de contrato: no falta lista.

**`azure-apps`.** Dos commits en `main`, solo `dedicacion.md`, con las dos líneas de atribución y sin push (`ahead 14`).

## Verificado en esta pasada

- **`ARNES_SIN_CACHE=1 bash harness/init.sh`** sobre `62c7f45`: código 0, `ENTORNO LISTO`, ningún `[KO]`, sin caché.
  Raíz 2344 passed / 47 skipped (1567,48 s); api 2059; front 851; transfer 2554 (los 3 casos nuevos).
  `PUERTA COBERTURA` 100 % (87/87); `TAMAÑO` en los topes (design 250/250, requirements 150/150).
- **`test_f059_ejecucion.py`** pasó a la primera en las dos pasadas. Corrijo la pasada 1: dije «sin otra suite a la
  vez» y solo era cierto de las nuestras. En las dos había una campaña de otro repositorio en la misma máquina, así que
  que pase con esa carga no confirma que sus fallos sean por la carga; tampoco lo descarta.
- **MANUAL M1-M2 (T11, R22), contra las salidas crudas del líder**, sin lanzar nada: M1, 453 de 466 y 19 de las 24
  líneas de los dos recursos en `CD`, con `18.65` y `02.01.31`; M2, 457 de 466, 24 de 24 en `CI*` (`CI.01.16` y
  `CI.1.17`) y 0 fuera de CI. Es lo que dice `manual_F-084.md` y lo que se esperaba.
- **Atribución**: los 6 commits del delta llevan las dos líneas. Árbol limpio antes y después.

### De la pasada 1, sigue vigente (producción sin cambios)

- **RED** reproducida en T1 (24 failed / 4 passed), T3 (36 / 33) y T5 (40 / 11); la de T7 y T8, solo leída.
- **Casador contra un oráculo propio** escrito desde `requirements.md`: 4.000 casos, 0 diferencias y ninguna dependencia
  del orden de las hojas. R11 igual que `dev`, puntuación incluida. R20, exacta por comparación con `ast`. R19, huellas.
- **Mutantes a mano**, fallos con los tests de hoy: m1 fonética solo sin exactas, 3; m2, 1; m3, 2; m4 la última solo
  entre hojas, 1; m5 y m6 `propuesta_partida.py:110` con `//` y `-`, 2 y 2; m7 origen con todas las del mes, 1; m8 viaje
  sin historial, 1; m9 titular antes que viajes, 11; m10 vehículos antes que titular, 1; m11 varias de viajes ⇒ titular,
  3; m12 `reglas_vinculados.py:314` `is not None`, 9; m13 «VEHICULOS» como palabra suelta, 7.

### Los 5 mutantes propuestos como equivalentes: las cinco demostraciones se sostienen

Ejecutadas las cinco en la pasada 1. **La aceptación es del humano, en la PARADA 2**; esto es solo mi comprobación.

1. `partida_matcher.py:205`, `strict`: `claves` sale de `puntuadas` sin filtro; miden siempre lo mismo.
2. `propuesta_partida.py:110`, `* 101`: mismo orden y sin claves repetidas con meses 0-12. Vale porque `mes` es un mes.
3. `reglas_vinculados.py:314`, `not n`: `PartidaNodo` no define `__bool__` ni `__len__`.
4. E1: con rol exacto, toda palabra de la categoría está en el rol y `_score_rol` da 1,0. Además, 60.000 presupuestos
   al azar con el casador entero: 0 diferencias.
5. E21: `ci` se llama una vez, dentro de `partida_del_vinculado`, y nadie la guarda.

## Cambios requeridos

Ninguno.

## Observaciones (no bloquean; se comprueban en la pasada de evidencias)

1. **O1 · `requirements.md` l. 72 (R8) y `current.md` l. 4 y 525-531.** R8 ganó «o ninguna la tiene» después de
   aprobarse la spec. El líder me dice que informó al humano de esto y de B1, pero no consta en ningún fichero. Qué
   hacer: una línea en «⚠» de `current.md` con la fecha en que se le dijo, y las dos cosas en el resumen de la PARADA 2
   (la premisa de design §7 que aprobó era falsa, y R8 con las hojas sin descripción corta).
2. **O2 · `azure-apps/dedicacion.md` l. 12-14.** El aviso de F-090 dice «aún sin unir a `dev`», y `dev` ya la contiene
   (`f1040c7`). No es de F-084, pero está justo debajo del aviso nuevo. Qué hacer: corregirlo en el próximo commit a
   ese documento, por ejemplo al unir F-084, cuya frase igual (l. 7) habrá que cambiar entonces.
3. **O3 · `azure-apps`, commit `a2364cf`.** El último `fetch` es de las 16:36, antes de `fae53d0`; el segundo commit, de
   las 17:07, salió sin otro `pull --rebase`. Qué hacer: nada ahora; basta el `pull --rebase` que ya está anotado para
   el humano antes de su push.

## Checkpoints

- **C1** [x] Código 0, sin caché. [x] Existen los siete ficheros.
- **C2** [x] Una sola activa. [x] Comprometida por el humano (2026-12-09). [x] Rama correcta. [x] `current.md` describe
  la sesión. [x] Las `done`, con su resumen.
- **C3** [x] Hexagonal. [x] Primera línea con la ruta. [x] Sin `print`, TODO, secretos ni dependencias; el delta no
  añade ningún dato personal. [x] Las tres trampas: ni escala, ni postventa a su obra, ni escritura nueva.
- **C3 bis** N/A: no toca `docs/referencia/`. **C3 ter** [x] Lo atribuido al humano lleva fecha y origen (design §8).
- **C3 quater** [x] `INTEGRACION.md` y `azure-apps/dedicacion.md` al día en el mismo trabajo, en commit aparte y con su
  SHA en el impl; el push, del humano.
- **C4** [x] Cada requisito con su test en verde (tabla); R22, MANUAL hecha. [x] Sin red ni BBDD. [x] MANUAL con comando
  exacto y resultado real. [x] Dobles con la firma del cliente real.
- **C4 bis** [x] Nivel declarado. [x] Fase RED. [x] Cobertura. [x] «Evidencias» completa. [x] Mutantes a mano: todos
  mueren. [x] e2e N/A con motivo impreso. **Pendiente: pasada de evidencias**, el resto de la mutación (informe,
  supervivientes, RM1-RM7). Adelanto de la pasada 1, sin cambios: alcance y número recalculados, iguales (244 líneas, 65
  generados, 38 candidatos); desde `d8a6ea4`, el SHA medido, no cambia producción; tiempos coherentes; campaña no
  reejecutada (814,8 s según el informe).
- **C4 ter** N/A: no existe `harness/rutas_sensibles.json`.
- **C5** [x] T1-T11 y T13-T15 en `[x]`; T12 es del líder, al cerrar. [x] Sin ficheros sin trackear. [x] `in_review`.

## Cobertura (requisito → test `test_f084_…`)

| Req. | Test | Req. | Test |
|---|---|---|---|
| R1-R3 | `r1_*` (6), `r2_*` (3), `r3_*` (2) | R16, R17 | `r16_*` (5), `r17_*` (4) |
| R4-R6 | `r4_*` (4), `r5_*` (5), `r6_*` (2) | R18 | `r18_*` en transfer, api y front |
| R7-R10 | `r7_*` (7), `r8_*` (5), `r9_*`, `r10_*` | R19, R20 | `r19_*`; comparación con `ast` y suites |
| R11 | `r11_*` (3) | R21 | `r21_*` (5) |
| R12-R15 | `r12_*` (6), `r13_*` (3), `r14_*` (2), `r15_*` (3) | R22; R24-R28 | MANUAL, hecha; `r24_*` a `r28_*` |

**Automejora:** la de la pasada 1 (citar la búsqueda cuando la spec diga «no» a la frontera) ya está en «⚠» para el humano.
