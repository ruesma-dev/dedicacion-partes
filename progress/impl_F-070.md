# F-070 · Informe del implementer (rigor `estandar`)

Rama `feature/F-070-cabecera-fija`, worktree
`C:\Users\pgris\PycharmProjects\porcentajes-f070`. Base: `0043f57` (spec
aprobada). Solo cambia el front; api y transfer, nada.

## Hecho

La página deja de desplazarse: `body` es una columna flexible del alto de la
ventana, el bloque superior toma su alto natural y la zona de trabajadores
(`.panel-tabla`) se queda con el resto, con scroll propio en los dos ejes y
la cabecera de la tabla `sticky` en lo alto (R1-R6, R9, R12, R13). `app.js`
publica el alto de la cabecera en `--alto-cabecera-tabla`, con un
`ResizeObserver` (R7, R8). AvPág/RePág/Inicio/Fin mueven la zona sin mover el
cursor (R10, R11). Con 800 px de alto o menos, sin línea de atajos y con
márgenes apretados (R15). «Registrar en Sigrid» va en tres zonas
(`.zona-registro`) y su repintado conserva el `scrollTop` (R16, R17). La lista
cerrada de reglas sticky gana las dos nuevas (R19). `ARCHITECTURE.md` al día
(R20).

## Commits (uno por tarea)

| Commit | Tarea |
|---|---|
| `0c652ff` | T1 (y T3, T5, T7): `test_f070_cabecera_fija.py` entero, escrito antes del código |
| `2d18816` | T2: reglas de página y zona en `styles.css` |
| `a897eef` | T4: `medirCabeceraTabla`, su `ResizeObserver`, `paginarZona`, teclas de página; comentario de `montarAutocompletado` |
| `e67b613` | T5-T6: `.zona-registro`, `scrollTop` en `repreflightPartida`, sus reglas CSS y la enmienda de R19 |
| `5a066b2`, `d100869` | T8: `ARCHITECTURE.md` y ajuste de la frase que busca el test de R20 |

## Ficheros

- `services/dedicacion-front/static/css/styles.css`: `body` (flex, `height:
  100vh`), `.page-shell` (relleno inferior 16 px, flex), tres reglas nuevas
  `.page-shell > .container…`, `.panel-tabla` (`overflow: auto`,
  `scroll-padding-top`), `.panel-tabla thead` (sticky, z 10), `#tabla`
  (`separate`), `#cuerpo tr:has(+ tr.subfila) > td:not([rowspan])`,
  `@media (max-height: 800px)`, y las cinco reglas de `.zona-registro` tras
  `.zona-traer .tabla-reg` (y por tanto tras `.modal .tabla-reg`).
- `services/dedicacion-front/static/js/app.js`: `medirCabeceraTabla` (tras
  `sincronizarAnchoTabla`), observador en `enlazarEventos`, rama de teclas de
  página en `teclas`, `paginarZona` (entre `teclas` y `moverSeleccion`),
  zona en `pintarModalPreflight`, `scrollTop` en `repreflightPartida`,
  comentario de `montarAutocompletado`.
- `services/dedicacion-front/tests/test_f070_cabecera_fija.py`: nuevo, 33
  tests `test_f070_rN_*`.
- `services/dedicacion-front/tests/test_f054_traer_front.py`: **solo**
  `test_f054_r48_solo_dos_reglas_sticky`, a la lista de R19 (enmienda
  declarada).
- `docs/ARCHITECTURE.md`: párrafo «Página quieta y cabecera fija (F-070)».
- `specs/F-070-cabecera-fija/tasks.md`: T1-T9 y T11 marcadas; T10 no.
- `progress/manual_F-070.md`: M1 con los pasos para el humano.

## Tests existentes tocados (R21, para contrastar con el diff de `tests/`)

1. `test_f054_traer_front.py::test_f054_r48_solo_dos_reglas_sticky`: la
   aserción de la lista pasa de `[.topbar, .zona-traer thead]` a `[.topbar,
   .panel-tabla thead, .zona-traer thead, .zona-registro thead]` (orden del
   fichero). Es la única.
2. **Dobles de tests existentes: ninguno.** El de `enlazarEventos` de
   `test_f050_t15e_sombreado.py` ya devolvía un nodo para cualquier selector y
   su `ResizeObserver` acepta cualquier `observe`; los arneses del modal de
   registro (F-049, F-050, F-054, F-062, F-064, F-078) siguen en verde sin
   tocar: `repreflightPartida` protege `$("#registro-zona")` con un `if`.

## Decisiones y desviaciones (justificadas)

- **D-a. La rama de teclas de página va al FINAL de `teclas`** (último `else
  if`, tras la de «C»), no «justo tras `if (enInput) return;`» como dice
  design §5.2. Motivo: `test_f029_r5_las_ramas_de_teclas_de_antes_siguen_literalmente`
  exige que el texto de `teclas` empiece igual hasta su rama de Ctrl+Z, y
  poner la rama en medio rompería esa aserción (prohibido: R14). El
  comportamiento es el mismo: las ramas son excluyentes por tecla y la nueva
  sigue detrás de los dos `return` (editor abierto y foco en campo).
- **D-b. La guarda de «ventana abierta»** es `#modal-registro` con `oculto`:
  ese contenedor aloja todas las ventanas de `abrirModal` (registro,
  sincronizar, completar).
- **D-c. `paginarZona`** lee el alto de la cabecera de `#cabecera-tabla`
  (`offsetHeight`, 0 sin nodo) y no limita el paso por debajo de 0; Fin pone
  `scrollHeight` (el navegador lo recorta).
- **D-d. Orden de los commits.** Escribí de una vez los tests de T1, T3, T5,
  T7 y R20, y la fase RED de todos se capturó en un único pase contra `0043f57`
  (abajo); por eso T3, T5 y T7 no tienen commit propio: sus tests entraron en
  `0c652ff`. T7 (R14, R18) no tiene RED: fija lo de hoy.
- **D-e. Tres fallos de los propios tests nuevos, corregidos** (sin tocar
  código de producción para que pasaran): el de R12 buscaba el `appendChild`
  en `abrirSelectorPartida` (vive en `montarSelectorPartida`); el doble del
  modal de R16 no tenía `registroEjecutar`; R16 contaba dos veces la cabecera
  de una sola obra; R20 buscaba la frase en minúscula. Además, R14 comprobaba
  `"scroll-padding" not in JS` y el comentario nuevo de `medirCabeceraTabla`
  lo nombra: pasó a `scrollPadding` (la propiedad de estilo en JS).
- **D-f. Entorno.** El worktree no traía los `.venv` de los servicios e
  `init.sh` daba `[KO]` en `harness/servicios.json`. Los enlacé con
  *junction* a los de la copia principal, como en F-063/F-064/F-065/F-067
  (sin versionar). **Antes de quitar este worktree hay que borrar las tres
  junctions con `rmdir`** (no `worktree remove --force`: vació el venv de la
  api en F-076).
- No toqué `progress/current.md` (design §8) ni `harness/features.json`.

## Comprobación en navegador real (mía, no sustituye a M1)

Página de prueba en el scratchpad con el `styles.css` de la rama, 80
trabajadores con subfila, en Edge headless (`--dump-dom`) a tres altos, con
`scrollTop = 400` en la zona:

| Ventana (alto útil) | Scroll de la página | Alto de la zona | `thead` fijo |
|---|---|---|---|
| 808 px | 0 | 504 px | sí (`top` del `thead` = `top` de la zona + 1) |
| 548 px | 0 | 309 px | sí |
| 358 px | 119 px (R5: vuelve el de la página) | 238 px | sí |

Matiz de R5 (no es fallo, conviene saberlo para M1): con `body { height:
100vh }`, en el modo de respaldo la `.topbar` sticky se mantiene mientras el
desplazamiento de la página no pase de su propio alto de ventana; como el
desborde es pequeño (119 px en una ventana de 358), no se nota.

## Fase RED (comando y salida reales, contra `0043f57`)

```
cd services/dedicacion-front
.venv/Scripts/python.exe -m pytest tests/test_f070_cabecera_fija.py -q -p no:cacheprovider -rf
```

Resumen literal de la salida (29 en rojo, 4 en verde: R6, R12 «cuelgan de
body», R14, R18, que fijan lo de hoy):

```
FAILED ...::test_f070_r1_la_pagina_es_una_columna_del_alto_de_la_ventana
FAILED ...::test_f070_r1_el_bloque_superior_toma_su_alto_natural
FAILED ...::test_f070_r2_la_columna_llega_hasta_la_zona
FAILED ...::test_f070_r2_la_zona_ocupa_el_alto_libre_y_se_desplaza_en_los_dos_ejes
FAILED ...::test_f070_r3_el_alto_lo_ajusta_css_sin_medirlo_en_js
FAILED ...::test_f070_r4_la_cabecera_fija_y_opaca_en_lo_alto_de_la_zona
FAILED ...::test_f070_r4_la_cabecera_va_dentro_de_la_zona_con_sus_columnas
FAILED ...::test_f070_r5_con_la_ventana_baja_vuelve_el_scroll_de_la_pagina
FAILED ...::test_f070_r7_publica_el_alto_de_la_cabecera_en_la_variable
FAILED ...::test_f070_r7_un_resize_observer_vigila_la_cabecera
FAILED ...::test_f070_r8_sin_nodo_no_falla_y_la_regla_vale_0px
FAILED ...::test_f070_r9_la_fila_queda_bajo_la_cabecera_fija
FAILED ...::test_f070_r10_avpag_y_repag_mueven_la_zona_una_pagina
FAILED ...::test_f070_r10_inicio_y_fin_llevan_al_principio_y_al_final
FAILED ...::test_f070_r10_sin_cabecera_la_pagina_es_el_alto_visible
FAILED ...::test_f070_r11_con_el_foco_en_un_campo_no_se_interceptan
FAILED ...::test_f070_r11_con_el_editor_abierto_no_se_interceptan
FAILED ...::test_f070_r11_con_una_ventana_abierta_no_se_interceptan
FAILED ...::test_f070_r12_los_paneles_flotantes_por_encima_de_la_cabecera
FAILED ...::test_f070_r13_una_sola_raya_entre_subfilas_y_entre_trabajadores
FAILED ...::test_f070_r15_en_ventanas_bajas_mas_alto_para_la_zona
FAILED ...::test_f070_r16_las_reglas_de_las_tres_zonas_del_registro
FAILED ...::test_f070_r16_titulo_arriba_obras_en_la_zona_y_pie_abajo
FAILED ...::test_f070_r16_sin_paquete_ni_obras_la_zona_vacia_y_el_pie
FAILED ...::test_f070_r16_la_zona_es_hija_directa_del_modal
FAILED ...::test_f070_r17_repintar_tras_cambiar_una_partida_conserva_el_scroll
FAILED ...::test_f070_r17_un_preflight_nuevo_empieza_arriba
FAILED ...::test_f070_r19_lista_cerrada_de_reglas_sticky
FAILED ...::test_f070_r20_la_arquitectura_lo_cuenta
29 failed, 4 passed in 3.81s
```

Motivo de cada fallo central (líneas `E` de la misma salida):

- R1: `{'display': None, 'flex-direction': None, 'height': None} != {'display': 'flex', 'flex-direction': 'column', 'height': '100vh'}`
- R2: `{'padding': 'clamp(22px, 3vw, 34px) 0 48px'} != {'padding': 'clamp(22px, 3vw, 34px) 0 16px'}` y `falta (o sobra) la regla «.page-shell > .container > .panel-tabla»`
- R4/R12: `falta (o sobra) la regla «.panel-tabla thead»`; R13: `falta (o sobra) la regla «#tabla»`
- R7: `no existe la función medirCabeceraTabla en app.js` y `{'observados': ['#tabla (su panel)']} != {'observados': ['#tabla (su panel)', '#cabecera-tabla']}`, `{'medidas': 0} != {'medidas': 1}`
- R8/R9: `KeyError: 'scroll-padding-top'`
- R10/R11: `no existe la función paginarZona en app.js`
- R15: `falta (o sobra) el @media (max-height: 800px)`
- R16: `falta (o sobra) la regla «.modal:has(> .zona-registro)»` y `AssertionError: la zona, una vez`
- R17: node termina con `TypeError: Cannot set properties of null (setting 'scrollTop')` (no hay zona que conservar) → `CalledProcessError`
- R19: `At index 1 diff: ['.zona-traer thead'] != ['.panel-tabla thead']`
- R20: `AssertionError: F-070` (el documento no lo nombra)

Nota: la primera ejecución RED tuvo además el fallo de arnés de D-e (R16 sin
`registroEjecutar`) y R12 buscando en la función equivocada; la salida de
arriba es la de después de corregir el arnés, todavía sin código.

Después del código (verde):

```
.venv/Scripts/python.exe -m pytest tests/test_f070_cabecera_fija.py -q -p no:cacheprovider
33 passed in 2.62s
.venv/Scripts/python.exe -m pytest tests -q -p no:cacheprovider   (suite del front, T9)
823 passed, 19 warnings in 122.34s (0:02:02)
```

## Verificaciones MANUAL pendientes

- **T10 / M1 (humano)**: `progress/manual_F-070.md`, con la preparación y los
  pasos exactos (incluye «Cancelar, nunca Registrar» y «sin Traer»).

## Fuera de alcance / pendiente

- Lo de requirements §7 (rueda sobre el bloque superior, panel de
  sugerencias cuando su campo sale de la zona). api, transfer, datos: nada.
- `azure-apps`: no aplica (design §11, no cruza la frontera).
- Campaña de mutación: no se lanza ahora (la pasada de campaña la pide el
  líder tras el APPROVED). Además F-070 no cambia líneas Python de
  producción, así que la mutación de Python no tiene sobre qué actuar.

## Evidencias

`bash harness/init.sh` desde el worktree (2026-12-04, sin otra suite a la
vez): **sin `[KO]`**, «ENTORNO LISTO. Puedes trabajar.», salida 0.

| Evidencia | Valor real |
|---|---|
| Tests (raíz) | 2344 passed, 47 skipped en 874,91 s |
| Tests por servicio | api 1947 passed (174,47 s); **front 823 passed** (156,88 s); transfer 2119 passed (53,36 s) |
| Tests de F-070 | 33 passed (29 con RED, 4 de no regresión) |
| Cobertura de líneas cambiadas | `PUERTA COBERTURA: N/A (F-070 no cambia líneas Python de producción frente a dev)`: el cambio es CSS y JS, sin medidor de cobertura en el arnés |
| Mutación | N/A en Python (ninguna línea Python de producción); no hay mutación de JS en el arnés. La lanza el líder en la pasada de campaña si lo pide |
| Capa e2e | `CAPA E2E: N/A (ningún servicio declara el bloque e2e)` |
| Otras puertas | `PUERTA TAMAÑO` dentro de topes (impl 215/220); `PUERTA CARRIL: N/A` |
| Segundo `init.sh` (tras el arreglo de ruff y el commit del informe) | sin `[KO]`, «ENTORNO LISTO», raíz 2344 passed / 47 skipped (920,08 s), front 823 passed (135,49 s), ruff 441 avisos (la deuda previa, ninguno nuevo) |
| Avisos | features `blocked` (F-071, ajena); ruff 442 avisos: el nuevo era de `test_f070_cabecera_fija.py` (C402) y ya está corregido (`ruff check` del fichero: «All checks passed!») |
