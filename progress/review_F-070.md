<!-- progress/review_F-070.md -->
Revisión incremental desde 61ec02e (pasada 2) · delta `61ec02e..836c5cf`; pasada 1 completa sobre `0043f57..f703c34`

# F-070 · Review principal (`estandar`; sin capa e2e; mutación informativa)

**Veredicto: APPROVED.** Pasada 1 (`61ec02e`): CHANGES_REQUESTED solo por el rastro (M1 fuera de «⚠» de `current.md`;
D3-D6 «pendientes» en la spec); código, tests y fase RED ya estaban bien. Ciclo 1 de 2.

**Nivel de rigor:** `estandar`, declarado en `harness/features.json` (sin capa local `rigor.local.json`). Exige C1-C3,
C3 bis/ter si aplican, C5, tests trazables (C4), **fase RED** de los requisitos centrales y **cobertura** de las líneas
cambiadas; la mutación es informativa (`informativas: ["mutacion", "e2e"]`).

## Pasada 2: el delta `836c5cf` (solo rastro, ninguna línea de código ni de tests)

- `git diff --stat 61ec02e..836c5cf`: `current.md`, `manual_F-070.md`, la spec (3 ficheros), `features.json` y
  `BACKLOG.md` (regenerado). Nada de `services/`: lo aprobado del código sigue valiendo.
- **Cambio 1 hecho.** «⚠ Lo que espera al humano» trae F-070 · M1 (T10): worktree, `python main.py` de api (8090),
  front (8080) y transfer (8006), `curl -s http://localhost:8006/health` con `"modo_pruebas": true` (comprobado: la
  clave existe en `interface_adapters/api/app.py` l. 444), Ctrl+F5, mes Abril 2028, pasos, «Cancelar, nunca
  Registrar», «sin Traer» y destino del resultado. La l. 4 dice el estado real (pasada 1 rechazada, pasada 2 lanzada).
- **Cambio 2 hecho.** `requirements.md` l. 10-12, título de `design.md` §5 (y §7 como «opciones no elegidas») y
  `tasks.md` l. 3 dan D3-D6 por decididas el 2026-12-04, como §12. `grep -rn -i "pendiente de\|si el humano elige\|
  pendientes)" specs/F-070-cabecera-fija/`: vacío.
- **Observaciones con dueño** (en «⚠»): O1 N/A en el cierre; O2 aceptada; O3 arreglada (`manual_F-070.md`: Abril 2028
  y el comando del transfer con su `curl`); O4 descartada con motivo; O5 arreglada (`features.json` sin «por aclarar»).
- `python -m harness.tamano --feature F-070`: dentro de topes (requirements 150/150, review ≤ 140).
- `ARNES_SIN_CACHE=1 bash harness/init.sh` (pasada 2, entero y sin caché): **exit 0, sin `[KO]`**, «ENTORNO LISTO»;
  raíz 2344 passed / 47 skipped (961 s), api 1947, front 823, transfer 2119 passed; `PUERTA TAMAÑO` y `COBERTURA` en OK.

## Pasada 1: lo verificado por mí (no copiado del informe)

- `ARNES_SIN_CACHE=1 bash harness/init.sh` desde el worktree, sin caché: raíz 2344 passed / 47 skipped (1001 s); api
  1947, **front 823**, transfer 2119 passed; `PUERTA COBERTURA: N/A` con motivo; `CAPA E2E: N/A`. Su único `[KO]` fue
  `PUERTA TAMAÑO` por **este mismo informe** (borrador de 145 líneas escrito mientras corría); recortado, `python -m
  harness.tamano --feature F-070` sale en verde (abajo). Nada de la feature en rojo.
- **Fase RED reproducida.** En una copia de `0043f57` en mi scratchpad (front, `docs/` y las fuentes de api/transfer
  que importan los tests vecinos) más el `test_f070_cabecera_fija.py` de HEAD: **29 failed, 4 passed**, exactamente los
  29 nombres del informe; verdes solo R6, R12 «cuelgan de body», R14 y R18 (fijan lo de hoy, R21 los exime).
- `pytest tests/test_f070_cabecera_fija.py tests/test_f054_traer_front.py -rs` en el worktree: 110 passed, **ningún
  skip** (`node` v24.14.1): los tests de lógica corren de verdad, como exige R21.
- **R21, tests existentes tocados:** `git diff 0043f57..HEAD -- '*tests*'` toca solo `test_f054_traer_front.py`, y en él
  solo la aserción de `test_f054_r48_solo_dos_reglas_sticky` (a la lista de R19). Cuadra con el impl: ningún doble tocado.
- **Sin lógica de negocio en el front:** el diff de `app.js` es medir un alto, desplazar un contenedor, envolver HTML ya
  pintado en un `div` y conservar un `scrollTop`. Nada decide qué se registra ni calcula porcentajes.
- **Nada tapado ni recortado** (leído en CSS y JS, no solo en los tests):
  - `.sugerencias` (z 30) y `.panel-partida` (z 70) cuelgan de `<body>` con `position: fixed`: el `overflow` de la
    zona no las recorta y pintan sobre la cabecera sticky (z 10), igual que `.topbar` (20), toasts (50) y overlay (60);
    recolocan con `scroll` en captura. En el cuerpo no hay nada posicionado con `z-index` > 10 (el único `absolute` es
    la manija `.col-resize`, dentro del `th`). `#cabecera-tabla` es un nodo fijo (`renderCabeceraTabla` solo vacía su
    `innerHTML`): el `ResizeObserver` no observa un nodo muerto.
  - Editor (`tr.fila-editor`) y cursor (↑/↓) usan `scrollIntoView({block: "nearest"})`, que respeta el
    `scroll-padding-top` de la zona: la fila queda bajo la cabecera. Nada depende ya del scroll de la página (`grep`
    de `scrollY`, `pageYOffset`, `scrollTo`, `innerHeight`: vacío). Los otros hijos de `body` son `fixed`, y
    `.container` tiene `width` explícito: la columna flexible no lo encoge.
- **Teclas de página (R10, R11):** `#modal-registro` es el único overlay de la app (todas las ventanas pasan por
  `abrirModal`), así que la guarda de «ventana abierta» es completa. La rama va al final de `teclas` (desviación D-a
  del impl, justificada por `test_f029_r5_…`): queda detrás de los `return` del editor y de `enInput`; mismo efecto.
- **Regresión de «Sincronizar Sigrid»:** sus cinco reglas de F-054 R48 y `pintarTraerSigrid` sin cambios (diff vacío
  en ellas); las de `.zona-registro` son reglas aparte con su propio selector. `test_f054_traer_front.py` entero en
  verde con la sola enmienda de R19; «Completar» (`.modal`, `.completar-candidatas`) intacto (R18).
- **Rayas (R13):** `#cuerpo tr:has(+ tr.subfila) > td:not([rowspan])` (1,2,3) gana a `.table tbody td`; con
  `separate`, entre subfilas queda solo el `border-top` discontinuo y entre trabajadores el `border-bottom` sólido.
  Entre la fila de títulos y la de filtros sigue habiendo una sola raya (la de filtros no lleva `border-top`).

## Checkpoints

**C1** [x] `init.sh` sin caché, exit 0 en la pasada 2 (arriba; en la pasada 1 su único `[KO]` fue el tope de este
informe). [x] Ficheros base presentes.

**C2** [x] Una sola activa (F-070 `in_review`; F-053 en `spec_ready`, no activa). [x] Por prioridad (`todo` comprometida
por el humano el 2026-12-04). [x] Rama `feature/F-070-cabecera-fija`. [x] `current.md` l. 4 describe la sesión activa
(el resto son pendientes del humano ya aceptados en reviews anteriores). [x] Las `done` siguen en `history.md`.

**C3** [x] Hexagonal: N/A en la práctica (solo CSS/JS de presentación del front, sin capas). [x] Primera línea con ruta
en el fichero nuevo. [x] Sin `console.log`, `debugger`, `print`, TODO ni secretos en el diff; sin dependencias nuevas.
[x] Trampas del proyecto: ni escala del %, ni postventa, ni escritura en Sigrid (el modal de registro solo se reordena;
el botón «Registrar» y su `onclick` no cambian).

**C3 bis:** N/A, no toca `docs/referencia/`.
**C3 ter** [x] Las decisiones del humano llevan fecha y cita, separadas de las recomendaciones; D3-D6 ya constan
decididas en requirements, design y tasks (pasada 1: `[ ]`, arreglado en `836c5cf`).
**C3 quater:** N/A, la spec dice «No» a cruzar la frontera (design §11); `azure-apps` no se toca.

**C4** [x] R1-R21 con test trazable `test_f070_rN_*`, en verde (tabla). [x] Sin red ni BBDD: CSS estático, HTML y
`node` sobre el `app.js` real. [x] M1 (T10) en «⚠» de `current.md` con arranque,
`curl`, mes, pasos y destino (pasada 1: `[ ]`, arreglado en `836c5cf`).
[x] Dobles: ninguna clase Python imitada; los dobles JS (`$`, `ResizeObserver`, `classList`) llaman a lo que llama el
código real, que se ejecuta entero en `node`.

**C4 bis** [x] Nivel declarado (`estandar`). [x] **Fase RED**: traza real en el impl (comando, 29 FAILED con sus `E`),
reproducida por mí (arriba). [x] **Cobertura**: `PUERTA COBERTURA: N/A` con su motivo impreso por `init.sh` (no cambia
líneas Python de producción; CSS y JS sin medidor en el arnés). [x] «Evidencias» con tests, cobertura, mutación y
tiempos, y la fila «Capa e2e». Mutación: N/A por nivel (informativa) y, además, sin alcance Python que mutar; la pasada
de campaña: el líder la da N/A en el cierre (O1). Capa e2e: `CAPA E2E: N/A` (ningún servicio
la declara). RM1-RM7 y supervivientes: N/A por nivel (`estandar`, mutación informativa). [x] Ningún N/A sin motivo.

**C4 ter:** N/A (sin `harness/rutas_sensibles.json` que señale rutas tocadas).

**C5** [x] T1-T9 y T11 `[x]` con commits `F-070 Tn:`; T3, T5 y T7 entraron con el commit de T1 (tests escritos de una
vez antes del código, D-d del impl: aceptable, la RED cubre a todos); T10 es la MANUAL del humano, pendiente por
definición. [x] Sin artefactos: solo las tres *junctions* de entorno a los venv, sin versionar (D-f del impl).
[x] `features.json` en `in_review`.

## Cobertura: requisito → test

| R | Test(s) en `services/dedicacion-front/tests/test_f070_cabecera_fija.py` |
|---|---|
| R1, R2 | `r1_la_pagina_es_una_columna_…`, `r1_el_bloque_superior_…`, `r2_la_columna_llega_…`, `r2_la_zona_ocupa_…` |
| R3, R4 | `r3_el_alto_lo_ajusta_css_…` (+ M1 5b), `r4_la_cabecera_fija_y_opaca_…`, `r4_…_dentro_de_la_zona_…` (+ M1 2, 5) |
| R5, R6 | `r5_con_la_ventana_baja_…` (+ M1 9), `r6_la_topbar_y_el_html_no_cambian` |
| R7, R8 | `r7_publica_el_alto_…`, `r7_un_resize_observer_vigila_la_cabecera`, `r8_sin_nodo_no_falla_…` |
| R9 | `r9_la_fila_queda_bajo_la_cabecera_fija` (+ M1 3) |
| R10, R11 | `r10_avpag_y_repag_…`, `r10_inicio_y_fin_…`, `r10_sin_cabecera_…`, `r11_…` (campo, editor, ventana) |
| R12 | `r12_los_paneles_flotantes_por_encima_…`, `r12_cuelgan_de_body_y_siguen_…` |
| R13 | `r13_una_sola_raya_entre_subfilas_y_entre_trabajadores` (+ M1 6) |
| R14 | `r14_lo_que_no_cambia_de_la_tabla` + la suite del front entera sin aserciones cambiadas |
| R15 | `r15_en_ventanas_bajas_mas_alto_para_la_zona` |
| R16, R17 | `r16_las_reglas_…`, `r16_titulo_arriba_…`, `r16_sin_paquete_…`, `r16_la_zona_es_hija_…`; `r17_repintar_…`, `r17_un_preflight_nuevo_…` |
| R18, R19 | `r18_sincronizar_y_completar_no_cambian` + `test_f054_traer_front.py`; `r19_lista_cerrada_…` + la enmienda de F-054 |
| R20 | `r20_la_arquitectura_lo_cuenta` |
| R21 | el propio fichero (nombres, sin red ni BBDD, RED reproducida, 0 skips) |

## Observaciones

Las O1-O5 de la pasada 1 tienen dueño y resolución en «⚠» de `current.md` (arriba). Ninguna nueva.

## Automejora (propuesta, no aplicada)

Que `init.sh` avise si la feature activa tiene una `T` MANUAL sin marcar que «⚠ Lo que espera al humano» no nombra.
