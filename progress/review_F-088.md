<!-- progress/review_F-088.md -->
Revisión incremental desde b8fd24f (pasada 2) · review principal · HEAD revisado `ba1ce1d`

# F-088 · Review principal, pasada 2

- **Veredicto:** APPROVED
- **Rigor:** `estandar` (declarado): C1-C5, fase RED, cobertura ≥ 80 % y
  mutación informativa (la lanza el líder después de esta review).
- **Pasada 1** (`b8fd24f`): CHANGES_REQUESTED por los dobles de las `CI*` sin
  la forma que publica el transfer (verde falso en R13), `features.json` y
  `current.md`. Su informe completo está en el historial (`c152dd0`).
- **Alcance del delta** (`b8fd24f..ba1ce1d`, 9 commits): producción, solo
  `application/envio_registro.py`; tests, solo `test_f088_envio_registro.py`;
  spec (enmienda de R16 y T12-T14), `features.json`, `current.md` e informe.
  No cambia ninguna firma pública (`validar_cuerpo` igual; `_ensayar` y
  `_partes_obra` son privadas), ni mueve ficheros, ni el alcance de la
  campaña: lo aprobado en la pasada 1 se da por bueno.

## Cambios requeridos de la pasada 1

1. [x] **Dobles con la forma publicada** (T12, `14c3d64`). `_linea_inc` da
   solo `CLAVES_INCIDENCIA`, más `fec_antes` en `editar` y `ajena` si lo es;
   `_cierre` sin `_CIERRE_PRIVADO`; `_accion` con `clave`; `_conflicto` sin
   `vinculado` nulo. Las dos constantes y los campos de seis dataclasses se
   LEEN del código del transfer con `ast`, y
   `test_f088_r20_los_dobles_tienen_la_forma_que_publica_el_transfer` falla si
   cambian. Contrastado a mano con `app.py:310-384` (igual) y la `clave` del
   doble con `clave_conflicto` real (`14|202610|7|0` y `0|202610|0|0`, igual).
   Las lecturas muertas de `recurso_ide` y `destino` de las `CI*` están
   fuera, y la aserción de R13 dice ahora lo que sale de verdad.
2. [x] **`features.json`** (líder, `ebaeb9b`): `title` y `acceptance[1]`
   con lo aprobado; `BACKLOG.md` regenerado.
3. [x] **`current.md`** (líder): la MANUAL M1 con sus comandos exactos (modo
   pruebas, `prueba_escritura_porcentajes.py estado --ano A --mes M`, qué
   mirar y dónde anotarlo).

## Observaciones de la pasada 1 (ninguna se ha quedado en «anotado»)

1. **Parte vacía:** el humano decidió «Rellenar desde la obra». Enmienda de
   R16 fechada y T13 (`_partes_obra`): los `cod` de `obra.partes`, sin
   repetir, unidos por « · ».
2. **M1, navegador y `revokeObjectURL`:** en el paso (2) de la M1 de
   `current.md`.
3. **500 por tipos raros:** T14 (`_ensayar`, `envio_registro.py:149-160`):
   arma las dos hojas sin nombres ni incidencias del mes antes de abrir la
   `uow` y convierte `TypeError`/`AttributeError` en 422. Seis casos en
   `r10_tipos_raros…` con `aperturas == 0`. Además lo he barrido: 1.386
   cuerpos (cada clave de cada lista del `pf` real cambiada por 9 tipos
   raros) por `validar_cuerpo`, las filas y el libro, con nombres e
   incidencias del mes reales: cero excepciones sin capturar.
4. **`usuario` en la ruta:** descartado con motivo en el informe (no se usa
   en el libro; sería código muerto). Vale.

## Contraste con la serialización real

Rehecho como en la pasada 1: `pf` con los dataclasses reales del transfer y
`_respuesta_preflight(pf, True)`, recortado como `pfParaExportar`, por
`validar_cuerpo`, las filas y el libro de la api (scripts en el scratchpad;
añadidos un parte de postventa y un parte repetido). Sale lo que dice la
spec enmendada:
- Acciones de trabajador: Parte `PT/5 · PV/6` (sin repetir); el vinculado,
  su `PT/5`.
- `CI*` conocida: Trabajador por la incidencia del mes, Destino vacío; `CI*`
  ajena al mes: «incidencia 777», Trabajador y Destino vacíos.
- Cierres, conflictos, rachas, `no_coincide` y sobrantes, como en la
  pasada 1. El libro se genera (7.522 bytes).
También comprobado que `partes` llega al cuerpo: la api reenvía la obra
entera del transfer (`registro_sigrid.py:517` y `:620`) y `CLAVES_PF_OBRA`
del front incluye `partes`.

## Requisitos duros

1. **Excel sin transfer, Sigrid, preflight ni escritura:** sigue. El delta
   solo añade funciones puras sobre el `pf`; la ruta no cambia y
   `_sin_tocar_nada` corre también en los seis casos nuevos.
2. **`ejecutar` igual:** ni el front ni `registro_sigrid.py` cambian en el
   delta; la matriz R4 de la pasada 1 sigue verde.
3. **R23:** el delta de tests solo toca `test_f088_envio_registro.py`.

## Checkpoints

- **C1** [x] `ARNES_SIN_CACHE=1 bash harness/init.sh`: exit 0, cero `[KO]`, sin caché (raíz 2344 passed
  y 47 skipped; api 2029, front 850 y transfer 2364 passed; `PUERTA TAMAÑO`
  OK).
  [x] Existen los ficheros base.
- **C2** [x] Una activa (`F-088`). [x] Cogida por prioridad. [x] Rama
  `feature/F-088-incidencias-registro-excel`. [x] `current.md` con la M1 y
  su comando exacto. [x] No toca ninguna `done`.
- **C3** [x] Hexagonal: lo nuevo sigue en `application/`. [x] Primera línea
  con la ruta. [x] Sin `print`, TODO ni secretos. [x] Las tres trampas, sin
  cambios. Estilo: ver observación 1.
- **C3 bis** N/A (no toca `docs/referencia/`). **C3 ter** [x] La enmienda de
  R16 lleva quién y cuándo (humano, 2026-12-10), y `current.md` las frases
  del humano («Rellenar desde la obra», «Dejarlas vacías»).
- **C3 quater** [x] El delta no cambia lo que se expone ni lo que se
  consume: `9528210` (sin push) sigue valiendo.
- **C4** [x] Todos los requisitos con test, en verde (tabla). [x] Sin red ni
  BBDD (el test lee del disco el código del transfer: no es red ni BBDD).
  [x] MANUAL con su comando exacto en `current.md`. [x] Los dobles se
  comparan con el original por máquina (`r20_los_dobles_tienen_la_forma…`),
  no a ojo.
- **C4 bis** [x] Rigor declarado. [x] Fase RED de la ronda 2 con salidas
  reales de T12, T13 y T14 en `impl_F-088.md`. [x] `PUERTA COBERTURA`:
  OK, 100,0 % (414/414). [x] «Evidencias» con los cuatro números y la fila «Capa
  e2e». Mutación: N/A por nivel (informativa en `estandar`, la lanza el líder
  después). Capa e2e: N/A (`CAPA E2E: N/A`). C4 ter: N/A (sin
  `rutas_sensibles.json`).
- **C5** [x] `tasks.md`: T1-T8 y T10-T14 `[x]`; T9 es la MANUAL del humano.
  [x] Commits `F-088 T12/T13/T14: …`. [x] Árbol limpio. [x] `features.json`
  dice lo aprobado.

## Cobertura requisito → test (`test_f088_…`; lo nuevo, en negrita)

| R | Test(s) |
|---|---|
| R1-R7 (front) | `r1_r2_…`, `r3_*`, `r4_*`, `r5_*`, `r6_*`, `r7_*` (sin cambios) |
| R8-R10 (ruta) | `r8_*`, `r9_…`, `r10_cuerpo_malo…[17]`, **`r10_tipos_raros_dentro_de_un_elemento_422[6]`**, `r10_claves_desconocidas…`, `r10_periodo_inexistente_404` |
| R11-R15 | `r11_*`, `r12`, `r13_*` (R13 reescrito), `r14_*`, `r15_*` |
| R16 | `r16_columnas_en_orden`, **`r16_parte_de_las_acciones_desde_obra_partes`**, **`r13_incidencias_agrupadas…`** (Destino y Trabajador vacíos) |
| R17-R20 | `r17_a…j` (**`r17_f` con la ajena 778**), `r18_*`, `r19_*`, `r20_*` + **`r20_los_dobles_tienen_la_forma…`** |
| R21-R24 | `r21_*`, `r22_*`, R23 por el diff, `r24_…` |

## Observaciones (no bloquean; que no se queden en «anotado»)

1. **`services/dedicacion-api/application/envio_registro.py:578`**: 111
   caracteres (PEP8, `CONVENTIONS.md`), nueva en T12 al quitar el
   `_destino(...)`. Partirla como las demás llamadas a `FilaIncidencia`
   **antes de lanzar la campaña de mutación**, para que mida el HEAD final.
2. **Para el humano:** la enmienda de R16 rellena la Parte solo en «Se envía
   a registrar». En «Incidencias» (R18), las filas «Omitida» y «Aviso» de una
   acción de trabajador siguen con Parte vacía (`_fila_accion` lee
   `a.get("parte_cod")`, línea 546, que `AccionLinea` no trae; para los
   vinculados sí llega). Es lo que dice la spec; si el humano la quiere
   también ahí, es otra enmienda, no un fallo de esta.

**Automejora (propuesta, no aplicada):** la de la pasada 1 sigue en pie (en
`docs/CONVENTIONS.md`, «Tests»: el doble se toma de lo que **publica** el
adaptador del productor, no del `asdict` de su dataclass). La guarda con
`ast` de T12 es un buen patrón para citarlo allí como ejemplo.
