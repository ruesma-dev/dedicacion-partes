# F-070 · Diseño: la cabecera del cuadrante se queda fija al hacer scroll

**Rigor: `estandar`** (el de `harness/features.json`). No cumple ningún
disparador de `critico` (`CHECKPOINTS.md`, «Niveles de rigor»): no toca
dinero, no escribe en producción ni en nada compartido (es CSS y pintura del
front), no toca seguridad ni datos personales y no cambia ningún contrato
público (endpoint, esquema, formato).

## 1. Servicio y límite

| Servicio | Qué cambia | Por qué ahí |
|---|---|---|
| front | `styles.css`, `app.js` (medidas, clase `desborda`, zonas del modal), tests, doc | es solo presentación |
| api | **nada** | — |
| transfer | **nada** | — |

No hay lógica de negocio: nada decide qué se registra (`docs/CONVENTIONS.md`,
«El front no calcula reglas de negocio»).

## 2. Lo que hay hoy (leído el 2026-12-04)

- `.topbar`: `position: sticky; top: 0; z-index: 20` (`styles.css`). Mide
  61 px (60 de `.topbar-inner` + 1 de borde), pero puede crecer.
- La tabla vive en `<div class="panel panel-tabla">` (`index.html`).
  `.panel { overflow: hidden }` y `.panel-tabla { overflow-x: auto }`.
  **Esto es lo que rompe `position: sticky`**: `overflow-x: auto` fuerza
  `overflow-y: auto` y el panel pasa a ser contenedor de desplazamiento sin
  tope de alto; un `thead` sticky se pegaría a él, que nunca se desplaza en
  vertical, así que nunca se quedaría fijo al bajar la página.
- `sincronizarAnchoTabla` (F-050 M2 y T15f) encoge columnas hasta su mínimo
  (suma ≈ 980 px); si ni así cabe, scroll horizontal del panel. La llaman
  `renderCabeceraTabla`, la manija, y un `ResizeObserver` sobre el panel.
- `.table` usa `border-collapse: collapse`: un borde colapsado es de la
  rejilla y **no viaja** con un `thead` fijo (lección de F-054, retoque del
  2026-11-06: entre títulos y filtros se veían pasar las filas).
- Con `collapse`, entre dos subfilas se cruzan el `border-bottom` sólido de
  una y el `border-top` discontinuo de `tr.fila.subfila td`: gana el sólido
  (regla de conflicto de CSS), así que hoy se ve una sola raya sólida.
- El editor y el cursor usan `scrollIntoView({ block: "nearest" })`
  (`abrirEditor`, `moverSeleccion`): hoy ya pueden quedar bajo la barra.
- Paneles flotantes: `.sugerencias` (z 30) y `.panel-partida` (z 70), fijos y
  colgados de `<body>`; se recolocan con el `scroll` en captura.
- Ventana «Sincronizar Sigrid»: ya tiene cabecera fija (F-054 R48, tres zonas
  con `.zona-traer`). Ventana «Registrar en Sigrid»
  (`pintarModalPreflight`): se desplaza entera (`.modal`, 86vh), una tabla
  `.tabla-reg` por obra, sin nada fijo; repintarla tras cambiar una partida
  la devuelve arriba.
- `test_f054_r48_solo_dos_reglas_sticky` fija la lista cerrada de reglas
  sticky (`.topbar` y `.zona-traer thead`): esta feature la enmienda (R17).

## 3. Ficheros a crear

- `services/dedicacion-front/tests/test_f070_cabecera_fija.py`: R1-R19. Ojo:
  la raíz ya tiene `tests/test_f070_*.py` (otra F-070, la del arnés); el
  nombre distinto evita choque de módulos.

## 4. Ficheros a modificar

- `services/dedicacion-front/static/css/styles.css`: reglas de §5.1.
- `services/dedicacion-front/static/js/app.js`: §5.2. Y el comentario de
  `montarAutocompletado` que cita `.panel-tabla { overflow-x: auto }`.
- `services/dedicacion-front/tests/test_f054_traer_front.py`: **solo**
  `test_f054_r48_solo_dos_reglas_sticky`, a la lista de R17 (enmienda
  declarada; el resto de F-054 R48, intacto).
- Dobles de tests existentes que ejecutan `sincronizarAnchoTabla` o
  `enlazarEventos` (p. ej. `_sincronizar` de `test_f050_m2_arreglos.py`,
  `test_f050_t15f_total.py`): añadir `classList` al `parentElement` de
  mentira o el nodo que falte. **Sin cambiar ninguna aserción**; si alguna
  aserción más se rompe, **PARA** y `blocked`.
- `docs/ARCHITECTURE.md`, sección `dedicacion-front`: un párrafo (R18).

## 5. Diseño (con D1 (a), D2 (a), D3 (a), D4 (a))

### 5.1 `styles.css`

| Regla | Declaraciones | R |
|---|---|---|
| `.panel-tabla` (modificada) | `overflow: clip` (sustituye a `overflow-x: auto`) | R2 |
| `.panel-tabla thead` (nueva) | `position: sticky; top: var(--alto-topbar, 61px); z-index: 10; background: var(--paper)` | R1, R10 |
| `.panel-tabla.desborda` (nueva) | `overflow: auto; max-height: calc(100vh - var(--alto-topbar, 61px) - 16px); scroll-padding-top: var(--alto-cabecera-tabla, 0px)` | R3, R9 |
| `.panel-tabla.desborda thead` (nueva) | `top: 0` | R3 |
| `html` (nueva) | `scroll-padding-top: calc(var(--alto-topbar, 61px) + var(--alto-cabecera-tabla, 0px))` | R9 |
| `#tabla` (nueva) | `border-collapse: separate; border-spacing: 0` | R1, R11 |
| `#cuerpo tr:has(+ tr.subfila) > td:not([rowspan])` (nueva) | `border-bottom: none` | R11 |
| `.modal:has(> .zona-registro)` | `display: flex; flex-direction: column; overflow: hidden` | R13 |
| `.modal:has(> .zona-registro) > *` | `flex: none` | R13 |
| `.modal:has(> .zona-registro) > .zona-registro` | `flex: 0 1 auto; min-height: 0; overflow: auto` | R13 |
| `.zona-registro thead` | `position: sticky; top: 0; z-index: 2; background: var(--paper)` | R14 |
| `.zona-registro .tabla-reg` (tras `.modal .tabla-reg`) | `border-collapse: separate; border-spacing: 0` | R14 |

- `overflow: clip` recorta (y respeta el `border-radius`) **sin** crear
  contenedor de desplazamiento: el `thead` se pega a la ventana (R2).
- R11: con `separate` la raya entre subfilas sería doble (bottom de una + top
  de la otra). Se quita el `border-bottom` de las celdas por línea de la fila
  que va antes de una subfila; queda el `border-top` discontinuo de
  `tr.fila.subfila td` (que `test_f050_r22_css_de_las_subfilas` exige).
  Efecto visible: esa raya pasa de sólida (hoy, por el colapso) a
  discontinua, que es lo que declaró F-050 R22. Lo mira M1; si el humano la
  prefiere sólida, se cambia el estilo de `tr.fila.subfila td` sin más.
- Las reglas de la zona del registro copian las de F-054 R48 con otro
  nombre: los tests de F-054 exigen sus selectores exactos y que ninguna
  otra regla nombre `.zona-traer`, así que no se fusionan.
- Ninguna regla de `th`/`td` de `.tabla-reg`, `.filterable` o `.filter-row`
  añade borde arriba ni a la izquierda (lo vigila
  `test_f054_r48_los_bordes_viajan_con_la_cabecera_sin_dobles`).

### 5.2 `app.js`

- `medirCabeceraFija()` (nueva, junto a `sincronizarAnchoTabla`): lee
  `offsetHeight` de `.topbar` y de `#cabecera-tabla` y los escribe con
  `document.documentElement.style.setProperty` en `--alto-topbar` y
  `--alto-cabecera-tabla` (`"NNpx"`). Un nodo que no existe se salta (R8).
- `enlazarEventos`: un `ResizeObserver(() => medirCabeceraFija())` que
  observa `.topbar` y `#cabecera-tabla`; salta al observar (primera medida) y
  cada vez que cambian (R7). Junto al de `sincronizarAnchoTabla`.
- `sincronizarAnchoTabla`: al final, `tabla.parentElement.classList.toggle(
  "desborda", suma > disponible)`, con `suma` la de los anchos pintados
  (R3, R4). Lo llaman ya todos los caminos de R4.
- `pintarModalPreflight`: título y detalle del paquete, luego
  `<div class="zona-registro" id="registro-zona">` con todo lo de las obras,
  «No coincide» y sobrantes, y el pie fuera de la zona (R13). El orden
  interior no cambia.
- `repreflightPartida`: guarda `$("#registro-zona").scrollTop` antes de
  `pintarModalPreflight` y lo repone en la zona nueva después (R15).

## 6. Si el humano elige otra opción

- **D1 (b)**: `index.html` envuelve `.page-header`, `#aviso-cerrado` y
  `.toolbar` en `<div class="cabecera-fija">`: sticky en `top:
  var(--alto-topbar)`, `z-index: 15`, fondo igual que `body` (mismo
  `background` con `attachment: fixed`, para que no corte la cuadrícula).
  `medirCabeceraFija` publica `--alto-cabecera-fija`; el `top` del `thead`,
  el `max-height` de `desborda` y el `scroll-padding-top` de `html` lo suman.
  R5 pasa a «el bloque del título queda fijo bajo la barra»; la lista de R17
  gana `.cabecera-fija`. Coste: ~210 px menos de tabla.
- **D1 (c)**: no cabe en esta spec (rediseño del bloque): feature aparte.
- **D2 (b)**: sin `max-height` ni `scroll-padding` en `.desborda`, que vuelve
  a `overflow-x: auto`; en pantalla estrecha la cabecera no se fija (como
  hoy). R3 se reescribe.
- **D2 (c)**: `.panel-tabla` siempre `overflow: auto` con el `max-height`;
  sin clase `desborda`; `thead` en `top: 0`. R2-R4 se reescriben.
- **D3 (b)**: fuera R13-R15 y `.zona-registro` de R17.
- **D4 (b)**: fuera R15.

## 7. Ficheros que NO se tocan

- `services/dedicacion-api/**`, `services/dedicacion-transfer/**`.
- `templates/index.html` (salvo D1 (b)).
- Las reglas de F-054 R48 (`.zona-traer` y `.modal:has(> .zona-traer)`) y
  `pintarTraerSigrid`.
- `posicionSugerencias`, `colocarSugerencias`, `abrirSelectorPartida`: siguen
  igual (fijos, por encima de la cabecera, recolocados con el `scroll`).
- `renderCabeceraTabla`, `construirFila` y el resto de la pintura de filas.
- `harness/`, `progress/current.md`, `harness/features.json`.

## 8. Verificación MANUAL (humano) — M1

Front y api en local (Chrome o Edge actuales), un mes con ≥ 30 trabajadores,
alguno con varias obras, una incidencia y vinculados. Sin registrar nada.

1. Ventana ancha (≥ 1280 px): bajar hasta el final. La cabecera (títulos y
   filtros) queda pegada bajo la barra, sin franja por la que pasen filas.
   Desde abajo: ordenar, filtrar, «Limpiar», mover y redimensionar una
   columna, desmarcar «Recursos vinculados».
2. Abrir el editor de un trabajador a media página y el del último; con ↑/↓
   subir hasta que el cursor salga por arriba: la fila queda bajo la
   cabecera. Las sugerencias de obra y el selector de partida salen por
   encima de la cabecera.
3. Rayas: entre subfilas (obras, incidencia, vinculados) una sola
   discontinua; entre trabajadores, una sólida.
4. Ventana estrecha (~900 px) o zoom 150 %: el panel se desplaza por dentro y
   la cabecera queda en lo alto del panel; al volver a ancha, sin scroll
   interno.
5. «Registrar en Sigrid» con varias obras: título y pie quietos, la cabecera
   de cada obra fija al llegar a ella; cambiar la partida de una línea de
   abajo: el repintado no vuelve arriba. **Cancelar, nunca «Registrar»**
   (el preflight es solo lectura; transfer local en modo pruebas).
6. «Sincronizar Sigrid»: la ventana de porcentajes, igual que antes; cerrarla
   **sin «Traer»**.

Resultado en `progress/manual_F-070.md`.

## 9. Riesgos y alternativas descartadas

- **Bucle del `ResizeObserver`**: poner `desborda` puede sacar la barra
  vertical del panel (8 px menos de ancho), lo que deja la tabla igual de
  desbordada: no oscila. Al quitarla, el panel gana ancho: sigue cabiendo.
- **`border-collapse: separate`** en `#tabla`: con `table-layout: fixed` y
  `box-sizing: border-box` los anchos de columna no cambian más de 1 px. M1
  punto 3 lo mira.
- **`:has()`** ya se usa en `styles.css` (F-054); navegadores actuales.
- **`overflow: clip`**: Chrome 90+, Edge 90+, Firefox 81+, Safari 16+.
- **Descartado**: una cabecera clonada fuera de la tabla con JS que copia
  anchos y desplazamiento: duplica los filtros (dos `input` por columna) y su
  estado; más código y más fallos que una regla CSS.
- **Descartado**: `sticky` en cada `th` con `collapse` y rayas pintadas con
  `box-shadow`: choca con el `box-shadow` de `.col-drop-target` y no es el
  patrón probado aquí (F-054 eligió `separate`).
- **Descartado (D3 (c))**: `thead` sticky dentro de `.modal` sin zonas: ya se
  probó en F-054 (`c9611c3`) y no gustó («se subía al borde»).
- El panel de sugerencias puede quedar sobre la cabecera si el usuario
  desplaza con el editor abierto y el campo de obra queda tapado: sigue a su
  campo, como hoy con la barra superior. Fuera de alcance.

## 10. Frontera

**¿Cruza la frontera del proyecto? No.** Solo cambia la presentación del
front: ningún endpoint, tabla, variable de entorno, base ni recurso
compartido. No se toca ningún documento de `azure-apps/`.

## 11. Encaje en la arquitectura

`dedicacion-front` sigue siendo «captura, nada más» (`docs/ARCHITECTURE.md`):
CSS y pintura en `app.js`, sin dependencias nuevas ni framework
(`docs/CONVENTIONS.md`, JavaScript). El modal de registro adopta el patrón de
tres zonas que F-054 R48 ya estableció para la ventana de sincronizar.

## 12. Decisiones

| Decisión | Opciones | Recomendado | Decidido |
|---|---|---|---|
| D1 Qué queda fijo en la página al bajar | (a) solo la cabecera de la tabla (títulos y filtros), bajo la barra superior; el bloque del título (mes, Copiar, Exportar, Sincronizar, Registrar, Cerrar) y el buscador se van al bajar, como hoy; (b) además ese bloque y el buscador con las fichas, quietos bajo la barra (≈ 210 px menos de tabla: en un portátil de 768 px quedan ~7 trabajadores a la vista y un editor alto puede no caber); (c) además solo una franja compacta con el mes y los botones (rediseño del bloque, feature aparte) | (a): es la petición literal del 2026-11-03, no quita sitio a la tabla, y los botones son acciones de una vez al mes; (b) se puede añadir después si negocio, al verlo, lo pide | |
| D2 Pantalla estrecha (la tabla no cabe ni con los mínimos, < ~1000 px) | (a) el panel pasa a desplazarse por dentro (alto de la ventana) y la cabecera se fija en su borde de arriba; (b) como hoy: scroll horizontal y sin cabecera fija; (c) la tabla siempre con scroll propio, también en pantalla ancha (doble barra de desplazamiento) | (a): cabecera fija en cualquier ancho y, en pantalla ancha, un solo scroll, el de la página | |
| D3 Ventana «Registrar en Sigrid» | (a) tres zonas como la de «Sincronizar Sigrid» (F-054): título arriba y pie con «Registrar» abajo quietos, obras en medio con la cabecera de cada tabla fija; (b) no tocarla en esta feature; (c) solo `thead` fijo dentro de la ventana, sin zonas (lo que F-054 probó y descartó) | (a): mismo patrón ya aprobado y el botón «Registrar» siempre a la vista | |
| D4 Repintado de la ventana de registro tras cambiar una partida | (a) conserva el desplazamiento; (b) vuelve arriba, como hoy | (a): son dos líneas y con muchas obras hoy obliga a buscar otra vez la línea | |
