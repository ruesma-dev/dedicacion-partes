# F-070 · Diseño: la cabecera del cuadrante se queda fija al hacer scroll

**Rigor: `estandar`** (el de `harness/features.json`). No cumple ningún
disparador de `critico` (`CHECKPOINTS.md`, «Niveles de rigor»): no toca
dinero, no escribe en producción ni en nada compartido (es CSS y pintura del
front), no toca seguridad ni datos personales y no cambia ningún contrato
público (endpoint, esquema, formato).

**Rehecho el 2026-12-04** con D1 y D2 decididas (§12): todo el bloque
superior queda fijo; la página deja de desplazarse y solo se desplaza la zona
de trabajadores.

## 1. Servicio y límite

| Servicio | Qué cambia | Por qué ahí |
|---|---|---|
| front | `styles.css`, `app.js` (medida, teclas de página, zonas del modal), tests, doc | es solo presentación |
| api | **nada** | — |
| transfer | **nada** | — |

No hay lógica de negocio: nada decide qué se registra (`docs/CONVENTIONS.md`,
«El front no calcula reglas de negocio»).

## 2. Lo que hay hoy (leído el 2026-12-04)

- `body` con `min-height: 100vh`; la página entera se desplaza. `.topbar`:
  `position: sticky; top: 0; z-index: 20`, 61 px.
- `main.page-shell` (relleno `clamp(22px, 3vw, 34px) 0 48px`) > `.container`
  > `.page-header`, `#aviso-cerrado`, `.toolbar`, `.panel.panel-tabla`
  (`#tabla`) y `.pie-ayuda` (atajos; ya oculta por debajo de 980 px de ancho).
- `.panel { overflow: hidden }` y `.panel-tabla { overflow-x: auto }`: el
  panel ya es contenedor de desplazamiento, pero sin tope de alto, así que un
  `thead` sticky nunca se quedaría fijo. Con un alto acotado, sí.
- `sincronizarAnchoTabla` (F-050 M2, T15f) ajusta los anchos al
  `clientWidth` del panel; un `ResizeObserver` sobre el panel la relanza.
- `.table` con `border-collapse: collapse`: los bordes colapsados no viajan
  con un `thead` fijo (lección de F-054, retoque del 2026-11-06). Entre dos
  subfilas se cruzan el `border-bottom` sólido de una y el `border-top`
  discontinuo de `tr.fila.subfila td`; gana el sólido.
- `abrirEditor` y `moverSeleccion` usan `scrollIntoView({ block: "nearest" })`.
- `teclas` (en `document`): ↑/↓, Enter, `/`, R, C, Esc, Ctrl+Z, F7, F8. Ni
  AvPág, RePág, Inicio ni Fin. Sale pronto si el foco está en un campo o el
  editor está abierto; no mira si hay ventana abierta.
- Paneles flotantes: `.sugerencias` (z 30) y `.panel-partida` (z 70) cuelgan
  de `<body>` con `position: fixed` y se recolocan con `scroll` en captura,
  que también recibe el `scroll` del panel (test F-042 R2). El único
  `position: absolute` de la tabla es la manija `.col-resize` del `th`.
- «Sincronizar Sigrid» ya tiene cabecera fija (F-054 R48, `.zona-traer`).
  «Registrar en Sigrid» (`pintarModalPreflight`) se desplaza entera y su
  repintado vuelve arriba.
- `test_f054_r48_solo_dos_reglas_sticky` fija la lista cerrada de reglas
  sticky: se enmienda (R19).

## 3. Ficheros a crear

- `services/dedicacion-front/tests/test_f070_cabecera_fija.py` (R1-R21). La
  raíz ya tiene `tests/test_f070_*.py` (otra F-070, la del arnés): el nombre
  distinto evita choque de módulos.

## 4. Ficheros a modificar

- `services/dedicacion-front/static/css/styles.css`: §5.1.
- `services/dedicacion-front/static/js/app.js`: §5.2, y el comentario de
  `montarAutocompletado` que cita `.panel-tabla { overflow-x: auto }`.
- `services/dedicacion-front/tests/test_f054_traer_front.py`: **solo**
  `test_f054_r48_solo_dos_reglas_sticky`, a la lista de R19.
- Dobles de tests existentes que ejecuten `enlazarEventos` o `teclas` y no
  tengan los nodos nuevos: añadirlos. **Sin cambiar aserciones**; si alguna
  más se rompe, **PARA** y `blocked`.
- `docs/ARCHITECTURE.md`, sección `dedicacion-front`: un párrafo (R20).

## 5. Diseño (D1-D6 decididas el 2026-12-04; D3-D6 en (a))

### 5.1 `styles.css`

La página pasa a ser una columna flexible del alto de la ventana: el bloque
superior toma su alto natural y la zona, el resto. El navegador recalcula
solo al cambiar la ventana o el bloque (R3): no hay alto medido en JS.

| Regla | Declaraciones | R |
|---|---|---|
| `body` (modificada) | añade `display: flex; flex-direction: column; height: 100vh` | R1, R3 |
| `.page-shell` (modificada) | relleno inferior 48 → `16px`; añade `flex: 1 1 auto; display: flex; flex-direction: column` | R2 |
| `.page-shell > .container` (nueva) | `flex: 1 1 auto; display: flex; flex-direction: column` | R2 |
| `.page-shell > .container > *` (nueva) | `flex: none` | R1 |
| `.page-shell > .container > .panel-tabla` (nueva) | `flex: 1 1 0; min-height: 240px` | R2, R5 |
| `.panel-tabla` (modificada) | `overflow: auto` (sustituye a `overflow-x: auto`); `scroll-padding-top: var(--alto-cabecera-tabla, 0px)` | R2, R4, R9 |
| `.panel-tabla thead` (nueva) | `position: sticky; top: 0; z-index: 10; background: var(--paper)` | R4, R12 |
| `#tabla` (nueva) | `border-collapse: separate; border-spacing: 0` | R4, R13 |
| `#cuerpo tr:has(+ tr.subfila) > td:not([rowspan])` (nueva) | `border-bottom: none` | R13 |
| `@media (max-height: 800px)` (nueva) | `.pie-ayuda { display: none }`; `.page-shell { padding-top: 12px }`; `.page-header { margin-bottom: 10px }`; `.toolbar { margin-bottom: 10px }` | R15 |
| `.modal:has(> .zona-registro)` | `display: flex; flex-direction: column; overflow: hidden` | R16 |
| `.modal:has(> .zona-registro) > *` | `flex: none` | R16 |
| `.modal:has(> .zona-registro) > .zona-registro` | `flex: 0 1 auto; min-height: 0; overflow: auto` | R16 |
| `.zona-registro thead` | `position: sticky; top: 0; z-index: 2; background: var(--paper)` | R16 |
| `.zona-registro .tabla-reg` (tras `.modal .tabla-reg`) | `border-collapse: separate; border-spacing: 0` | R16 |

- **Fallback (R5)**: `.page-shell` y `.container` no llevan `min-height: 0`
  a propósito: su mínimo es el contenido (bloque + 240 px de zona). Con una
  ventana más baja, `body` se desborda y la página se desplaza entera, con la
  `.topbar` sticky de siempre.
- **Horizontal (R4)**: la tabla y su `thead` están dentro del mismo
  contenedor; al desplazarlo en horizontal la cabecera va con sus columnas.
  `sticky` solo fija el eje vertical.
- **Cabecera dentro y no fuera de la zona**: fuera exigiría una segunda
  tabla con anchos y desplazamiento copiados por JS y dos juegos de filtros.
  Dentro, una regla CSS; es el patrón de F-054.
- **R13**: con `separate`, la raya entre subfilas saldría doble. Se quita el
  `border-bottom` de las celdas por línea de la fila que precede a una
  subfila; queda el `border-top` discontinuo de `tr.fila.subfila td` (lo
  exige `test_f050_r22_css_de_las_subfilas`). Efecto: esa raya pasa de
  sólida (hoy, por el colapso) a discontinua, como declaró F-050 R22. Lo
  mira M1; si se prefiere sólida, se cambia el estilo de esa regla.
- Las reglas de `.zona-registro` copian las de F-054 R48 con otro nombre: los
  tests de F-054 exigen sus selectores exactos.
- Ninguna regla nueva de `th`/`td` de `.tabla-reg`, `.filterable` o
  `.filter-row` pone borde arriba ni a la izquierda
  (`test_f054_r48_los_bordes_viajan_con_la_cabecera_sin_dobles`).

### 5.2 `app.js`

- `medirCabeceraTabla()` (nueva, junto a `sincronizarAnchoTabla`): escribe el
  `offsetHeight` de `#cabecera-tabla` en `--alto-cabecera-tabla` con
  `document.documentElement.style.setProperty`; sin nodo, no hace nada (R8).
- `enlazarEventos`: `new ResizeObserver(() => medirCabeceraTabla())` sobre
  `#cabecera-tabla`, junto al de `sincronizarAnchoTabla` (R7). Salta al
  observar y en cada cambio de alto (repintado, filtros que se parten).
- `paginarZona(tecla)` (nueva): sobre `.panel-tabla`; AvPág/RePág suman o
  restan `clientHeight − alto de la cabecera` a `scrollTop` (mínimo 0);
  Inicio pone 0; Fin, `scrollHeight` (R10).
- `teclas`: tras `if (enInput) return;` (el editor ya salió antes), si la
  tecla es una de página y `#modal-registro` está `oculto`: `preventDefault`
  y `paginarZona`. Con ventana abierta, nada: la ventana se desplaza con sus
  teclas como hoy (R11).
- `abrirEditor` y `moverSeleccion` no cambian: `scrollIntoView` mueve la zona
  (la página no tiene a dónde) y respeta su `scroll-padding-top` (R9).
- `sincronizarAnchoTabla` no cambia: mide el `clientWidth` de la zona, ya sin
  la barra vertical de 8 px; su `ResizeObserver` lo vuelve a lanzar.
- `pintarModalPreflight`: título y detalle del paquete; luego `<div
  class="zona-registro" id="registro-zona">` con todo lo de las obras, «No
  coincide» y sobrantes; el pie, fuera (R16). El orden interior no cambia.
- `repreflightPartida`: guarda `$("#registro-zona").scrollTop` antes de
  `pintarModalPreflight` y lo repone en la zona nueva (R17).

## 6. Alto disponible: el riesgo del portátil

Estimación (a medir en M1) con 1366×768, Edge maximizado: barra de tareas
48 px y marco del navegador ~80 ⇒ **~640 px** de ventana.

| Concepto | Sin D6 | Con D6 (a) |
|---|---|---|
| Barra superior | 61 | 61 |
| Relleno arriba + título y botones + margen | 34 + 86 + 20 | 12 + 86 + 10 |
| Buscador y fichas + margen | 38 + 18 | 38 + 10 |
| Cabecera de la tabla (títulos y filtros) | 84 | 84 |
| Abajo: margen del panel + atajos + relleno | 14 + 44 + 16 | 14 + 0 + 16 |
| **Fijo total** | **415 (65 %)** | **331 (52 %)** |
| **Alto para filas** | **~225 px ≈ 5 trabajadores** | **~309 px ≈ 7 trabajadores** |

Peor caso: aviso de periodo cerrado (~70 px) y fichas en dos líneas (~48) ⇒
con D6 (a) quedan ~190 px (≈ 4 trabajadores), y un editor abierto con
vinculados (120-250 px) puede ocupar la zona entera. Con 1920×1080 (~950 px)
quedan ~535 px (≈ 12). Por debajo de 240 px de zona, la página vuelve a
desplazarse entera (R5).

## 7. Lo que cambiaría con las opciones no elegidas (descartadas el 2026-12-04)

- **D3 (b)**: fuera R16, R17 y `.zona-registro` de R19. **D3 (c)**: descartada
  en F-054 (`c9611c3`): «se subía al borde».
- **D4 (b)**: fuera R17.
- **D5 (b)**: `paginarZona` mueve además el cursor al primer trabajador
  visible tras desplazar (y Inicio/Fin al primero/último). **D5 (c)**: fuera
  R10, R11 y `paginarZona`; las teclas dependen de dónde haya hecho clic el
  usuario (el navegador las manda al último contenedor pulsado).
- **D6 (b)**: fuera R15 y su `@media`. **D6 (c)**: además oculta
  `.page-eyebrow` («Portal Ruesma · Recursos por obra», ~35 px).

## 8. Ficheros que NO se tocan

- `services/dedicacion-api/**`, `services/dedicacion-transfer/**`.
- `templates/index.html`.
- Las reglas de F-054 R48 y `pintarTraerSigrid`.
- `posicionSugerencias`, `colocarSugerencias`, `abrirSelectorPartida`,
  `abrirEditor`, `moverSeleccion`, `sincronizarAnchoTabla`,
  `renderCabeceraTabla` y `construirFila`.
- `harness/`, `progress/current.md`, `harness/features.json`.

## 9. Verificación MANUAL (humano) — M1

Front y api en local (Chrome o Edge actuales), un mes con ≥ 30 trabajadores,
alguno con varias obras, una incidencia y vinculados. Sin registrar nada.

1. 1920×1080 y portátil (o ventana de ~640 px de alto): la página no se
   mueve; solo la zona. Anotar cuántos trabajadores se ven (§6).
2. Rueda sobre la tabla: baja la zona; sobre el bloque superior, nada. La
   cabecera, fija y sin franjas. Ordenar, filtrar, «Limpiar», mover y
   redimensionar columnas, desmarcar «Recursos vinculados», abajo del todo.
3. ↑/↓ hasta salir por arriba y por abajo; abrir el editor del último: la
   fila queda bajo la cabecera. Sugerencias de obra y selector de partida
   enteros, por encima de la cabecera y siguiendo a su campo al desplazar.
4. AvPág, RePág, Inicio y Fin sin editor; dentro del buscador, como siempre.
5. Ventana estrecha (~900 px) o zoom 150 %: scroll horizontal dentro de la
   zona, con la cabecera alineada. Reabrir/cerrar periodo: la zona se ajusta.
6. Rayas: entre subfilas, una sola; entre trabajadores, una sola.
7. «Registrar en Sigrid» con varias obras: título y pie quietos, cabeceras
   fijas; cambiar una partida de abajo no vuelve arriba. **Cancelar, nunca
   «Registrar»** (preflight solo lectura; transfer local en modo pruebas).
8. «Sincronizar Sigrid»: su ventana, igual; cerrarla **sin «Traer»**.

Resultado en `progress/manual_F-070.md`.

## 10. Riesgos y alternativas descartadas

- **Alto en portátil**: §6. Mitigado por D6 y por el fallback de R5.
- **La rueda sobre el bloque superior no hace nada**: es lo esperable con la
  página quieta; M1 lo enseña.
- **`border-collapse: separate`**: con `table-layout: fixed` y `box-sizing:
  border-box` los anchos no cambian más de 1 px. M1 punto 6.
- **`:has()`** ya se usa en `styles.css` (F-054); navegadores actuales.
- **Descartado**: cabecera clonada fuera de la zona con JS (duplica filtros
  y estado; más fallos que una regla CSS).
- **Descartado**: medir el bloque superior en JS y poner `max-height` a la
  zona: el `flex` hace lo mismo sin código y sin carreras con las fuentes.
- El panel de sugerencias sigue a su campo aunque este salga de la parte
  visible de la zona (como hoy con la ventana). Fuera de alcance.

## 11. Frontera y encaje

**¿Cruza la frontera del proyecto? No.** Solo cambia la presentación del
front: ningún endpoint, tabla, variable de entorno, base ni recurso
compartido; no se toca `azure-apps/`. `dedicacion-front` sigue siendo
«captura, nada más» (`docs/ARCHITECTURE.md`): CSS y `app.js`, sin
dependencias nuevas. El modal de registro adopta las tres zonas de F-054 R48.

## 12. Decisiones

| Decisión | Opciones | Recomendado | Decidido |
|---|---|---|---|
| D1 Qué queda fijo en la página al bajar | (a) solo la cabecera de la tabla; (b) además el bloque del título, los botones y el buscador; (c) además una franja compacta de botones | (a) | (b), con la página quieta y scroll solo en la zona de trabajadores. Humano, 2026-12-04: «f70 d1 todo el paquete superior. es poner un scroll dentro del paquete donde estan los nombres y que baje eso» |
| D2 Pantalla estrecha (la tabla no cabe a lo ancho) | (a) scroll interno solo si no cabe; (b) como hoy; (c) scroll interno siempre | (a) | (c): la zona se desplaza con scroll propio en cualquier ancho, y el horizontal va en el mismo contenedor. Se deriva de la respuesta a D1 (2026-12-04, misma cita) |
| D3 Ventana «Registrar en Sigrid» | (a) tres zonas como «Sincronizar Sigrid» (F-054): título y pie con «Registrar» quietos, obras en medio con cabeceras fijas; (b) no tocarla; (c) `thead` fijo sin zonas (descartado en F-054) | (a): patrón ya aprobado y «Registrar» siempre a la vista | 2026-12-04, humano: «ok» a la recomendación → (a) |
| D4 Repintado del registro tras cambiar una partida | (a) conserva el desplazamiento; (b) vuelve arriba, como hoy | (a): dos líneas; con muchas obras hoy obliga a buscar otra vez la línea | 2026-12-04, humano: «ok» a la recomendación → (a) |
| D5 AvPág, RePág, Inicio y Fin (la página ya no se desplaza y el navegador no sabe a qué contenedor mandarlas) | (a) desplazan la zona una página / al principio / al final, sin mover el cursor; (b) además mueven el cursor al primer trabajador visible; (c) nada propio | (a): lo que el usuario espera de esas teclas, sin tocar la selección | 2026-12-04, humano: «ok» a la recomendación → (a) |
| D6 Ventanas bajas (≤ 800 px de alto, el portátil) | (a) ocultar la línea de atajos y apretar márgenes (+84 px de zona, §6); (b) como en pantalla grande; (c) (a) y además ocultar la etiqueta «Portal Ruesma · Recursos por obra» (+35 px) | (a): de 5 a 7 trabajadores a la vista en un portátil sin quitar nada de uso | 2026-12-04, humano: «ok» a la recomendación → (a) |
