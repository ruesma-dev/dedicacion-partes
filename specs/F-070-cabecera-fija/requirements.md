# F-070 · La cabecera del cuadrante se queda fija arriba al hacer scroll

Rigor **`estandar`** (design, cabecera). Petición del humano del 2026-11-03
(«que la cabecera se mantenga arriba al hacer scroll»), confirmada por negocio
el 2026-11-22 (punto 11: «dejar fija la cabecera del portal al hacer scroll»).
Spec pedida el 2026-12-04 y **rehecha el mismo día** con la respuesta del
humano a D1: «f70 d1 todo el paquete superior. es poner un scroll dentro del
paquete donde estan los nombres y que baje eso». Solo front (design §1).

D1 y D2 están decididas (design §12). Los requisitos marcados `[Dn]` con D3-D6
siguen la opción recomendada, **pendiente de confirmar**; si el humano elige
otra, el líder los reescribe con el design §7 antes de `spec_aprobada`.

Sin capa e2e (`harness/servicios.json` no la declara): lo que solo se ve en
el navegador va con test estático **y** la MANUAL M1 (design §9).

## 0. Glosario

- **Bloque superior**: la `.topbar` (logo, empresa, usuario) y, dentro de
  `main.page-shell > .container`, el `.page-header` (título, mes, Copiar,
  Exportar, Sincronizar, Registrar, Cerrar), el aviso de periodo cerrado y la
  `.toolbar` (buscador, «Solo pendientes», «Completar», fichas).
- **Zona de trabajadores**: el `div.panel.panel-tabla` con la tabla
  `#tabla`. Su **cabecera** es el `thead#cabecera-tabla` (títulos y fila de
  filtros, `renderCabeceraTabla`).
- **Alto mínimo de la zona**: 240 px. **Teclas de página**: AvPág, RePág,
  Inicio y Fin.
- **Paneles flotantes**: las sugerencias de obra del editor (F-042) y el
  selector de partida (F-050); cuelgan de `<body>` con `position: fixed`.

## 1. Disposición

R1. MIENTRAS la ventana deja a la zona de trabajadores al menos su alto
mínimo, la página no debe desplazarse: el bloque superior y la cabecera de la
tabla quedan siempre a la vista. (capa: unit — reglas CSS; M1)

R2. La zona de trabajadores debe ser el único contenedor que se desplaza:
ocupa todo el alto libre (ventana menos el bloque superior y la línea de
atajos) y se desplaza en vertical y en horizontal. (capa: unit — reglas CSS)

R3. CUANDO cambia el alto de la ventana o el del bloque superior (aparece el
aviso de periodo cerrado, los botones o las fichas pasan a otra línea,
cargan las fuentes), el alto de la zona debe ajustarse solo, con la
disposición flexible de CSS y sin medirlo desde `app.js`. (capa: unit; M1)

R4. La cabecera de la tabla debe quedar fija en lo alto de la zona, opaca y
sin franjas por las que se vean pasar filas; y CUANDO la zona se desplaza en
horizontal, la cabecera se desplaza a la par, alineada con sus columnas.
(capa: unit — reglas CSS; M1)

R5. SI la ventana es tan baja que la zona no llega a su alto mínimo,
ENTONCES la página debe volver a desplazarse entera (con la barra superior
fija como hoy) en vez de esconder contenido. (capa: unit; M1)

R6. La `.topbar` conserva su regla (`sticky`, `top: 0`, `z-index: 20`) y
`index.html` no cambia. (capa: unit)

## 2. Medida de la cabecera

R7. CUANDO cambia el alto de la cabecera de la tabla (primera pintura,
repintado, cambio de ancho que parte los filtros), el sistema debe publicarlo
en píxeles en la variable `--alto-cabecera-tabla` de
`document.documentElement`. (capa: unit)

R8. SI aún no se ha medido o falta el nodo, ENTONCES la regla que la usa
vale `0px` y `medirCabeceraTabla` no falla. (capa: unit)

## 3. Navegación

R9. CUANDO se abre el editor de un trabajador o se mueve el cursor con ↑/↓,
la zona (no la página) debe desplazarse lo justo para enseñar la fila, y la
fila queda entera por debajo de la cabecera fija, nunca debajo de ella.
(capa: unit — `scroll-padding-top` de la zona; M1)

R10. [D5] CUANDO, sin editor abierto, sin el foco en un campo y sin ninguna
ventana abierta, el usuario pulsa AvPág o RePág, el sistema debe desplazar la
zona hacia abajo o hacia arriba su alto visible menos el de la cabecera; con
Inicio o Fin, llevarla al principio o al final. El cursor no se mueve.
(capa: unit)

R11. SI el foco está en un campo, el editor está abierto o hay una ventana
abierta, ENTONCES las teclas de página no se interceptan: hacen lo de hoy.
(capa: unit)

## 4. Nada tapado ni recortado

R12. Los paneles flotantes no deben quedar recortados por el `overflow` de la
zona (siguen colgando de `<body>` con `position: fixed`), deben pintarse por
encima de la cabecera fija (`z-index` de la cabecera menor que 20, 30 y 70) y
seguir a su campo cuando la zona se desplaza (`scroll` en captura).
(capa: unit)

R13. Entre dos subfilas de un mismo trabajador (obras, incidencias y
vinculados de F-044) se debe ver una sola raya, y entre dos trabajadores una
sola; con la cabecera fija no aparecen rayas dobles. (capa: unit; M1)

R14. La tabla debe seguir funcionando igual: ordenar, filtrar, «Limpiar»,
mover y redimensionar columnas (el ajuste de anchos de F-050 M2 sobre el
ancho de la zona), cursor, selección múltiple, sombreado del bloque, la
casilla «Recursos vinculados» (F-067), el editor y sus atajos. Los tests
existentes siguen en verde sin cambiar aserciones, salvo la enmienda de R19.
(capa: unit)

R15. [D6] MIENTRAS la ventana mide 800 px de alto o menos, el sistema debe
ocultar la línea de atajos (`.pie-ayuda`) y apretar los márgenes del bloque
superior (design §5.1) para dar más alto a la zona. (capa: unit — `@media`)

## 5. Ventanas

R16. [D3] CUANDO se abre la ventana «Registrar en Sigrid», el sistema debe
pintarla en tres zonas, como «Sincronizar Sigrid» (F-054 R48): arriba y
quietos, el título y el detalle del paquete (F-078); en medio, una zona
`.zona-registro` con obras, avisos, incidencias, rachas, «No coincide» y
sobrantes, lo único que se desplaza; abajo y quieto, el pie con «Cancelar» y
«Registrar». El `thead` de cada tabla de la zona queda fijo en lo alto de la
zona al llegar a él, opaco y con sus bordes. (capa: unit; M1)

R17. [D4] CUANDO la ventana de registro se repinta tras cambiar una partida
(`repreflightPartida`), el sistema debe conservar el `scrollTop` de su zona.
(capa: unit)

R18. «Sincronizar Sigrid» no cambia: sus reglas de F-054 R48 siguen igual y
sus tests, sin tocar. Las ventanas «Completar al 100 %» tampoco cambian.
(capa: unit)

R19. La lista cerrada de reglas `position: sticky` de `styles.css` pasa a ser
exactamente: `.topbar`, `.zona-traer thead`, `.panel-tabla thead` y
`.zona-registro thead`. Es la **única aserción enmendada** de un test
existente (`test_f054_r48_solo_dos_reglas_sticky`). (capa: unit)

## 6. Documentación y tests

R20. `docs/ARCHITECTURE.md`, sección `dedicacion-front`, debe decir que la
página no se desplaza, que solo lo hace la zona de trabajadores (con su
cabecera fija y el scroll horizontal dentro), qué hacen las teclas de página
y cómo es la ventana de registro. (capa: unit)

R21. Los tests nuevos van en
`services/dedicacion-front/tests/test_f070_cabecera_fija.py`, con nombres
`test_f070_rN_*`, sin red ni BBDD (CSS estático y el arnés `node` de los
tests del front; sin `node` se saltan con motivo y el reviewer los exige
`passed`), y en rojo con el código de antes (fase RED en
`progress/impl_F-070.md`) salvo R6, R14 y R18, que fijan lo de hoy.
(capa: unit)

## 7. Fuera de alcance

Que la rueda sobre el bloque superior mueva la zona; el panel de sugerencias
cuando su campo sale de la parte visible de la zona (sigue a su campo, como
hoy); rediseñar el bloque superior más allá de R15; api, transfer y datos.
