<!-- progress/review_evidencias_F-090.md -->
Revisión de evidencias desde 7f88407 (pasada 2; delta `7f88407..5e06588`)

# F-090 · Review de evidencias (`critico`)

**Veredicto: APROBADO** (APPROVED) sobre HEAD `5e06588`. **0 bloqueos, 3 observaciones** (ninguna se recoge antes de
cerrar). La principal (`progress/review_F-090.md`): APROBADA sobre `7f88407`, 0 bloqueos, O1-O5.

## Nivel de rigor

`critico`, declarado en `features.json`. Exige fase RED (verificada en la principal), cobertura ≥ 90 %, mutación
exigida con 0 supervivientes sin aceptación escrita (campaña completa si hay ≤ 100 candidatos), RM1-RM7 y MANUAL con
su comando exacto. Capa e2e informativa (N/A). `harness/rigor.local.json` no existe y el delta no lo toca.

## El delta

Desde `7f88407` no cambia **ninguna línea de código ni de tests** (`git diff --stat 0f42e34..HEAD`: solo
`docs/ARCHITECTURE.md`, `docs/INTEGRACION.md`, `progress/` y la casilla T5 de `tasks.md`). Lo aprobado en la
principal sigue valiendo: nada invalida el alcance medido.

## Lo verificado por mí (no copiado de los informes)

- **`ARNES_SIN_CACHE=1 bash harness/init.sh`** en el worktree, solo (ninguna otra suite a la vez): código 0, `ENTORNO
  LISTO`, ningún `[KO]`. Raíz 2344 passed / 47 skipped (1829 s); api 2054; front 850; transfer **2397 passed**
  (57,5 s). `PUERTA COBERTURA` `[OK]` 100 % (1/1); `TAMAÑO` (impl 214/220), `CARRIL` y `CAPA E2E` N/A con su motivo.
  Avisos previos: F-071 `blocked` y 464 de `ruff`. Árbol limpio antes y después.
- **Recálculo puro** (`harness.alcance.alcance_de_feature` + `harness.mutacion.generar_mutantes`, sin ejecutar
  nada): origen `rama`, `1dca6897…`..rama, **11 líneas** de `registro_pipeline.py` (1959-1963, 1985-1986,
  1992-1995), **1 mutante**: l. 1992, col 45, operador `comparacion`, `ancla=(None if hmoide in delegacion` →
  `ancla=(None if hmoide not in delegacion`. Coincide con `mutacion_F-090.md` y con el `.json`, fila a fila.
- **No es un «cero»**: hay 1 mutante. Prueba de control igualmente: sin la exclusión de alcance, los dos tests nuevos
  dan 17 y 529 mutantes, así que el generador funciona; el único fichero de producción da 1.
- **Los 7 mutantes a mano (M1-M7), reproducidos TODOS** al pie de la letra desde la tabla del impl, en una copia
  `git archive HEAD` del scratchpad (nunca en el árbol), con la suite entera del transfer y con
  `test_f090_orden_delegacion.py` solo. Original: 2393 passed + 4 skipped (los 4 de `test_f037_copias_partes.py`, que buscan el repositorio `partes` junto a la raíz; en
  el worktree son los 2397) y 29/29 de F-090.

  | | Mutación aplicada | Suite (mía) | De F-090 (mía) | Impl |
  |---|---|---|---|---|
  | M1 | `C` → `ancla=(None if False` | 16 failed | 16 | 16 / 16 |
  | M2 | `C` → `… if hmoide not in delegacion` | 27 failed | 21 | 27 / 21 |
  | M3 | `C` → `ancla=(None if True` | 12 failed | 6 | 12 / 6 |
  | M4 | `D` → `… if not p.delegacion}` | 27 failed | 21 | 27 / 21 |
  | M5 | `D` → `delegacion = {p.ide for p in pf.partes}` | 12 failed | 6 | 12 / 6 |
  | M6 | `D` → `delegacion = set()` | 16 failed | 16 | 16 / 16 |
  | M7 | conjunto calculado antes del «Paso 9» (l. 1631) y leído en `_posiciones_fase_t` | 1 failed | 1: `r4_el_parte_que_otro_crea_a_la_vez_tambien_al_final` | 1 / 1 |

  Los 14 números coinciden exactamente. M2 es el mutante de la herramienta: muere también aquí.

## Mutación: C4 bis y RM1-RM7

- [x] **Informe generado por la herramienta**, sin «⚠ CAMPAÑA NO VÁLIDA» y con «Sin veredicto (base rota)» = 0;
  corrió la línea base (74,2 s). Campaña **completa** (1 candidato ≤ tope 100), uno por línea, sin poda ni selección.
- [x] **Totales**: 1 generado, 1 evaluado, 1 muerto, 0 supervivientes, 0 timeouts. Recalculados (arriba).
- [x] **Reejecución de la campaña: no hecha**, porque el «Tiempo total» declarado es 163 s (> 60 s). En su lugar,
  el recálculo puro y la reproducción de M2 (el mismo mutante) con la suite entera: 27 fallos.
- [x] **RM1**: SHA medido `0f42e3450869…`; de ahí a HEAD no cambia ningún fichero del alcance (solo docs y
  `progress/`). La campaña vale para HEAD.
- [x] **RM2**: línea base 74,2 s, el mutante juzgado en 44,2 s (muere con `-x` antes de acabar la suite: el caso
  legítimo de F-038) y total 163 s ≥ base + mutante. Sin saltos de orden de magnitud. Ver O2.
- [x] **RM3**: ningún mutante declarado equivalente; los 8 (1 + 7) cambian el comportamiento y mueren.
- [x] **RM4**: aplicada de hecho: los 7 de a mano, en copia del scratchpad.
- **RM5** N/A: no hay ningún «equivalente» declarado del que reproducir la demostración.
- [x] **RM6**: no se ha quitado ninguna guarda; el delta no toca código.
- [x] **RM7**: F-090 no pone una puerta delante de un colaborador; el único orden es alta del parte → conjunto
  `delegacion`, y M7 lo caza un test de la propia feature (`r4_el_parte_que_otro_crea…`), no una suite vecina.
- [x] **Supervivientes**: ninguno; nada que analizar ni que aceptar.
- [x] **Fila de mutación de «Evidencias»** del impl: 1/1 muerto + 7 a mano, coherente con lo anterior.

## Las observaciones de la principal, comprobadas

- **O1** [x] Recogida (`0f42e34`): `current.md` «⚠ Lo que espera al humano» l. 523-525 trae F-090 con **T8**
  (ESCRIBE en la 0404, año 2100, `OBRA_PRUEBAS_FORZAR=true`, desde la copia principal, `$rama`/`$m` y las fases
  `estado`, `mes1`, `mes2` ×2, `vinculado`, `obra`, la comprobación `codigo F-090` y limpieza solo con OK) y **T9**
  (tras desplegar, los dos delegados en la misma tanda, solo mirar). Cotejado con `progress/manual_F-090.md`
  l. 15-16, 93, 105-168 y 174: mismos comandos y mismo orden.
- **O2** [x] Recogida: la l. 519 dice ahora «Hoy (2026-12-11): F-090 en review…; F-077 aparcada…». La l. 4 está al
  día (`7badbb9`, review principal aprobada, mutación hecha, evidencias lanzada).
- **O3** [x] Recogida: en `INTEGRACION.md` §1 (`7b569b6`) y en `azure-apps/dedicacion.md` (`7badbb9`) la frase de
  F-090 va ahora detrás de la de F-053, en los dos a la vez. `7badbb9` toca solo `dedicacion.md`, commit aparte,
  sin push (como `49cdd0e`).
- **O4** [x] Recogida (`6ad0f37`): el resumen de `POST /api/registro/ejecutar` nombra la excepción y remite a
  `#regla-orden` (F-079 y F-090).
- **O5** [x] Recogida (`dfac327`): la campaña solo generó el mutante de la comparación, y la tabla del impl trae el
  texto exacto original → mutado y el número de fallos de cada uno; reproducida entera (arriba).

## Checkpoints (solo lo que quedó pendiente o cambió en el delta)

- **C1** [x] `init.sh` sin caché, código 0 (arriba).
- **C2** [x] Una sola activa (F-090, `in_review`), rama correcta, `current.md` al día (O1, O2).
- **C3** [x] El delta son docs y `progress/`: primera línea con la ruta, sin secretos ni datos sensibles.
- **C3 quater** [x] `azure-apps` `49cdd0e` y `7badbb9`: solo `dedicacion.md`, commits aparte, sin push.
- **C4** [x] MANUAL T8 y T9 con su comando exacto en «⚠» (O1). T8 y T9 siguen sin lanzar: escriben en Sigrid o
  piden despliegue, por diseño.
- **C4 bis** [x] Mutación completa con 0 supervivientes, recalculada y reproducida; RM1-RM7 arriba. Los demás
  puntos, ya `[x]` en la principal.
- **C5** [x] T5 en `[x]` con su commit `F-090 T5:` (`dfac327`). T8 y T9 `[ ]`: MANUAL pendientes por diseño. Sin
  ficheros sin trackear.

## Cambios requeridos

Ninguno.

## Observaciones (no bloquean)

1. **E1 · T8 antes de integrar.** La spec y `current.md` piden T8 **antes** de integrar la rama, y escribe en la
   0404. Qué hacer: el líder no integra ni da la PARADA 2 por cerrada sin el resultado de T8 en
   `progress/manual_F-090.md`, o sin la decisión expresa del humano de integrar sin ella. T9, después de desplegar.
2. **E2 · Lectura de RM2 en el informe de mutación (arnés).** Con un mutante, «Media por mutante evaluado (s)» sale
   163,0 = el «Tiempo total», que incluye la línea base (74,2) y ~45 s más que el informe no desglosa, mientras el
   juicio real del mutante fueron 44,2 s («Media por mutante juzgado con la suite entera»). No hace daño aquí, pero
   confunde al aplicar RM2. Qué hacer: proponer al humano, para `arnes-base`, que la media excluya la línea base
   (o que el informe desglose base / mutantes / resto). No se aplica en esta feature.
3. **E3 · Nombre del informe de evidencias.** `reviewer.md` dice que la pasada de evidencias **reescribe**
   `progress/review_F-XXX.md`; aquí el líder pidió un fichero aparte, que `PUERTA TAMAÑO` no mide. Qué hacer:
   decidir en `leader.md`/`reviewer.md` (y en `arnes-base` si vale para todos) cuál de los dos es la norma; si se
   queda el fichero aparte, que la puerta de tamaño lo mida también. Sin acción en F-090.

Automejora: E2 y E3, como propuestas para el humano.
