<!-- progress/review_F-088.md -->
Revisión incremental desde 3288f90 (pasada 3) · review principal · HEAD revisado `b783b38`

# F-088 · Review principal, pasada 3

- **Veredicto:** APPROVED
- **Rigor:** `estandar` (declarado): C1-C5, fase RED, cobertura ≥ 80 % y
  mutación informativa (no bloquea; sus totales se miran y se anotan).
- **Pasadas anteriores** (detalle en el historial de este fichero):
  - Pasada 1 (`b8fd24f`, informe en `c152dd0`): CHANGES_REQUESTED por los
    dobles de las `CI*` sin la forma que publica el transfer (verde falso en
    R13), `features.json` y `current.md`.
  - Pasada 2 (`ba1ce1d`, informe en `3288f90`): APPROVED. Los tres cambios
    hechos (T12 con la guarda `ast` de la forma publicada; `features.json`;
    M1 en `current.md`), contraste con la serialización real del transfer y
    dos observaciones: la línea de 111 caracteres y la Parte vacía en
    «Incidencias» (para el humano).
- **Alcance del delta** (`3288f90..b783b38`, 6 commits): producción, solo
  `application/envio_registro.py` (`_fila_accion` recibe `parte`; una línea
  partida); tests, solo `test_f088_envio_registro.py` (3 nuevos); spec
  (enmienda de R16 extendida a R18, T15-T16), informe de mutación (`.md` y
  `.json`), `impl_F-088.md` y `current.md`. `_fila_accion` es privada: no
  cambia ninguna firma pública, ni mueve ficheros, ni el alcance de la
  campaña. Lo aprobado en `3288f90` se da por bueno.

## Las observaciones de la pasada 2 (ninguna quedó en «anotado»)

1. [x] **Línea de 111** (T16, `793ef59`): partida como las demás llamadas a
   `FilaIncidencia`, antes de lanzar la campaña (que midió `793ef59`).
2. [x] **Parte en «Incidencias»**: el humano dijo «Sí, también ahí»; el
   líder enmendó R16 con fecha y frase (`443cc02`) y el implementer lo hizo
   en T15 (`033741f`).

## T15 contra la spec enmendada

- **R16/R18:** «Parte de una acción de trabajador = `cod` de `obra.partes`,
  sin repetir y con « · », en las dos hojas». `_incidencias_obra` calcula
  `_partes_obra(o)` una vez por obra (la misma función que usa «Se envía a
  registrar», `envio_registro.py:451`) y la pasa a `_fila_accion` para las
  «Omitida» y «Aviso» de trabajador (`:558-562`); los vinculados siguen con
  su `parte_cod` (`:563-567`), igual que en la otra hoja (`:470`). Cumple.
- **Forma real, no dobles inventados** (el fallo de la pasada 1): lo he
  comprobado en el código del transfer. `AccionLinea`
  (`registro_models.py:314-383`) no tiene `parte_cod` (el de la línea 352 es
  un comentario); `AccionVinculado` sí (`:414`); `_respuesta_preflight`
  publica `"partes": [asdict(x) for x in pf.partes]` (`app.py:375`). El test
  nuevo usa `_accion`, `_vinculado` y `_parte`, los tres atados a esos
  dataclasses por `test_f088_r20_los_dobles_tienen_la_forma_que_publica_…`.
- **El test** `test_f088_r18_parte_de_las_acciones_desde_obra_partes` fija:
  repetido fuera (`PT/0001` dos veces), parte sin `cod` (`existe=False`)
  fuera, el de postventa dentro, el vinculado con lo suyo (`PT/7`) y la obra
  sin partes con Parte vacía. RED real en `impl_F-088.md` (Ronda 3).
- **Mutación a mano** en una copia del scratchpad (borrada; árbol de trabajo
  intacto): con `_fila_accion(..., "", "", nombres)` en `:560`, el test cae.

## Campaña de mutación (informativa en `estandar`)

`progress/mutacion_F-088.md`: 212 generados, 124 candidatos, 20 evaluados
(semilla `20260820`), **17 muertos, 3 supervivientes, 0 timeouts, 0 sin
veredicto**; ficheros sin mutantes (`errors.py`, `deps.py`, `routes.py`)
declarados, ninguno en `PENDIENTE`.
- **Contra qué se midió:** `793ef59`. Después solo entran tests
  (`8493a63`) e informes: `git diff 793ef59 HEAD` no toca ningún fichero del
  alcance. Vale para HEAD.
- **Tiempos coherentes:** líneas base 256-257 s ×4 workers; media 88,2 s =
  1764,9 / 20; media con suite entera 232,7 s < línea base, normal con `-x`
  y 17 de 20 muertos.
- **Supervivientes 1 y 2, huecos reales cerrados con test** (`8493a63`, sin
  tocar producción). Los he reproducido en la copia del scratchpad:
  `if not pf:` en `:128` ⇒ cae `test_f088_r10_preflight_vacio_vale`;
  `round(..., 3)` en `:191` ⇒ cae
  `test_f088_r17_e_porcentaje_que_redondea_a_entero`. Las líneas citadas
  coinciden con el código.
- **Superviviente 3, equivalente, justificación correcta:** `:291`
  (`vinculado is None` → `not vinculado`). `_conflictos_de` se llama con
  `None` (`:459`) o con un `v` que pasó el filtro
  `x.get("registro_id") == rid` con `rid is not None` (`:462-463`, `:472`):
  un `v` falsy (`{}`) no llega nunca. RM5 no se exige en `estandar`.

## Checkpoints

- **C1** [x] `bash harness/init.sh` en el worktree (tal cual, lo pedido por
  el líder), en `b783b38`: exit 0, «ENTORNO LISTO», cero `[KO]`, sin
  flakies. Raíz `2344 passed, 47 skipped` (47:56); api `2032 passed`
  (ejecutada); front y transfer en verde por caché (el delta no los toca).
  `PUERTA COBERTURA` 100,0 % (415/415); `PUERTA TAMAÑO` OK (requirements
  150/150, design 244/250, impl 219/220, review 134/140). [x] Ficheros base.
- **C2** [x] Una activa (`F-088`, `in_review`; el estado lo mueve el líder).
  [x] Rama `feature/F-088-incidencias-registro-excel`. [x] `current.md` dice
  ronda 3 y campaña hechas, «falta la review corta del delta», y conserva la
  M1 con su comando exacto. [x] No toca ninguna `done`.
- **C3** [x] Hexagonal: el cambio sigue en `application/`. [x] Primera línea
  con la ruta. [x] Sin `print`, TODO ni secretos. Estilo: observación 1.
- **C3 bis** N/A (no toca `docs/referencia/`). **C3 ter** [x] La enmienda
  lleva quién, cuándo y la frase («Sí, también ahí», humano, 2026-12-10).
- **C3 quater** [x] El delta no cambia lo que se expone ni lo que se
  consume: `azure-apps` `9528210` (sin push) sigue valiendo.
- **C4** [x] Todos los requisitos con test, en verde (tabla). [x] Sin red ni
  BBDD. [x] MANUAL M1 con su comando exacto en `current.md`. [x] Dobles
  comparados con el original por máquina.
- **C4 bis** [x] Rigor declarado. [x] Fase RED de T15 con salida real.
  [x] `PUERTA COBERTURA` en `init.sh` (ver C1). [x] «Evidencias» con los
  cuatro números, la mutación y la fila «Capa e2e». Mutación: informativa
  por nivel, revisada arriba. Capa e2e: N/A (`CAPA E2E: N/A`). C4 ter: N/A
  (sin `rutas_sensibles.json`).
- **C5** [x] `tasks.md`: T1-T8 y T10-T16 `[x]`; T9 es la MANUAL del humano.
  [x] Commits `F-088 T15/T16: …`. [x] Árbol limpio. [x] `features.json`
  coherente (`in_review`, `rigor: estandar`, `branch`, `spec_aprobada`).
  [x] `requirements.md` en 150 líneas, en el tope.

## Cobertura requisito → test (`test_f088_…`; lo nuevo, en negrita)

| R | Test(s) |
|---|---|
| R1-R7 (front) | `r1_r2_…`, `r3_*` … `r7_*` (sin cambios) |
| R8-R10 (ruta) | `r8_*`, `r9_…`, `r10_*`, **`r10_preflight_vacio_vale`** |
| R11-R15 | `r11_*`, `r12`, `r13_*`, `r14_*`, `r15_*` |
| R16 | `r16_columnas_en_orden`, `r16_parte_de_las_acciones_desde_obra_partes`, `r13_incidencias_agrupadas…` |
| R17-R18 | `r17_a…j`, **`r17_e_porcentaje_que_redondea_a_entero`**, `r18_*`, **`r18_parte_de_las_acciones_desde_obra_partes`** |
| R19-R24 | `r19_*`, `r20_*` (con la forma publicada), `r21_*`, `r22_*`, R23 por el diff, `r24_…` |

## Observaciones (no bloquean; que no se queden en «anotado»)

1. **La verificación de T16 en `tasks.md` dice más de lo que es**: «ninguna
   línea de `envio_registro.py` pasa de 79», y quedan dos de 81 y 80
   (`application/envio_registro.py:139` y `:621`, de `0fd64b3`, aprobadas en
   la pasada 1). El implementer las declara en su informe («sin tocar»), así
   que no hay engaño; pero o se parten (dos líneas, sin cambiar
   comportamiento) o se corrige el texto de la verificación de T16. Lo
   decide el líder; cualquiera de las dos cierra la observación.
2. **La M1 (T9) del humano** debería mirar también la Parte de una
   «Omitida» de trabajador en la hoja «Incidencias», que es lo nuevo de esta
   ronda: basta con añadirlo al paso (3) de la M1 en `current.md`.

**Automejora (propuesta, no aplicada):** la de la pasada 1 sigue en pie (en
`docs/CONVENTIONS.md`, «Tests»: el doble se toma de lo que **publica** el
adaptador del productor, no del `asdict` de su dataclass; la guarda con
`ast` de T12 como ejemplo).
