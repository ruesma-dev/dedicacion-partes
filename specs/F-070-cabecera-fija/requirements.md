# F-070 · La cabecera del cuadrante se queda fija arriba al hacer scroll

Rigor **`estandar`** (design, cabecera). Petición del humano del 2026-11-03
(«que la cabecera se mantenga arriba al hacer scroll»), confirmada por negocio
el 2026-11-22 (punto 11: «dejar fija la cabecera del portal al hacer scroll»).
Spec pedida el 2026-12-04. Toca **solo el front** (`styles.css`, `app.js`,
tests y `docs/ARCHITECTURE.md`); api y transfer, nada (design §1).

Los requisitos marcados `[Dn]` siguen la opción recomendada de la tabla de
decisiones (design §12). Si el humano elige otra, el líder los reescribe con
la variante que da el design §6 antes de `spec_aprobada`.

No hay capa e2e en este repositorio (`harness/servicios.json` no declara el
bloque `e2e`): lo que solo se ve en un navegador real va con un test estático
(CSS o `app.js`) **y** la verificación MANUAL M1 (design §8).

## 0. Glosario

- **Cabecera de la tabla**: el `thead#cabecera-tabla` que pinta
  `renderCabeceraTabla`: la fila de títulos (burdeos, orden, mover y
  redimensionar) y la fila de filtros (`.filter-row`, con «Limpiar»).
- **Barra superior**: la `.topbar` (logo, empresa, usuario), ya fija hoy.
- **Bloque del título**: `.page-header` (título, mes y botones Copiar,
  Exportar, Sincronizar, Registrar, Cerrar), el aviso de periodo cerrado y la
  `.toolbar` (buscador, «Solo pendientes», «Completar», fichas).
- **La tabla cabe**: la suma de los anchos que pinta `sincronizarAnchoTabla`
  no pasa del ancho de su panel (`.panel-tabla`). **Desborda**: lo contrario.
- **Paneles flotantes**: las sugerencias de obra del editor (F-042) y el
  selector de partida (F-050); los dos cuelgan de `<body>` con `position:
  fixed`.

## 1. Cuadrante: qué queda fijo

R1. MIENTRAS la tabla cabe, CUANDO el usuario baja por la página, el sistema
debe mantener la cabecera de la tabla (títulos y filtros) visible y pegada
justo debajo de la barra superior, opaca, sin que se vean pasar filas entre
las dos ni entre títulos y filtros. (capa: unit — regla CSS; M1)

R2. MIENTRAS la tabla cabe, el panel de la tabla no debe ser contenedor de
desplazamiento (sin `overflow` `auto`, `scroll` ni `hidden`): recorta lo que
sobresalga con `overflow: clip` y conserva sus esquinas redondeadas.
(capa: unit)

R3. [D2] MIENTRAS la tabla desborda, el sistema debe marcar el panel con la
clase `desborda`, y con ella el panel se desplaza en los dos ejes, mide como
mucho el alto de la ventana menos la barra superior y un margen, y la
cabecera queda fija en lo alto del propio panel. (capa: unit)

R4. CUANDO cambia el ancho del panel o el de una columna (ventana, manija,
doble clic, mover columna, repintado), el sistema debe recalcular `desborda`
en `sincronizarAnchoTabla`: la pone si deja de caber y la quita si vuelve a
caber. (capa: unit)

R5. [D1] El bloque del título se desplaza con la página como hoy: ninguna
regla lo fija. (capa: unit)

R6. La barra superior sigue como hoy (`position: sticky; top: 0; z-index:
20`). (capa: unit)

## 2. Medidas

R7. CUANDO cambia el alto de la barra superior o de la cabecera de la tabla
(primera pintura, repintado de la cabecera, cambio de ventana o de fuente),
el sistema debe publicar los dos altos en píxeles en las variables
`--alto-topbar` y `--alto-cabecera-tabla` de `document.documentElement`.
(capa: unit)

R8. SI aún no se ha medido (o falta alguno de los dos nodos), ENTONCES las
reglas usan sus valores por defecto (`61px` la barra, `0px` la cabecera) y
`medirCabeceraFija` no falla. (capa: unit)

## 3. Lo que no debe quedar tapado

R9. CUANDO se abre el editor de un trabajador o se mueve el cursor con ↑/↓ y
la página (o el panel, si desborda) se desplaza para enseñar la fila, esa
fila debe quedar entera por debajo de la cabecera fija, nunca debajo de ella.
(capa: unit — `scroll-padding-top`; M1)

R10. Los paneles flotantes deben pintarse por encima de la cabecera fija: el
`z-index` de la cabecera es menor que el de la barra superior (20), y este
menor que el de las sugerencias (30) y el del selector de partida (70).
(capa: unit)

R11. Entre dos subfilas de un mismo trabajador (obras, incidencias y
vinculados de F-044) se debe seguir viendo una sola raya discontinua, y entre
dos trabajadores una sola continua; con la cabecera fija no aparecen rayas
dobles ni huecos. (capa: unit — reglas CSS; M1)

R12. La tabla debe seguir funcionando igual: ordenar, filtrar, «Limpiar»,
mover y redimensionar columnas, cursor, selección múltiple, sombreado del
bloque, la casilla «Recursos vinculados» (F-067), el editor y sus atajos. Los
tests existentes siguen en verde sin cambiar aserciones, salvo la enmienda
de R17. (capa: unit)

## 4. Ventanas

R13. [D3] CUANDO se abre la ventana «Registrar en Sigrid», el sistema debe
pintarla en tres zonas, como la de «Sincronizar Sigrid» de F-054 (R48): arriba
y quietos, el título y el detalle del paquete (F-078); en medio, una zona
`.zona-registro` con todas las obras, avisos, incidencias, rachas, «No
coincide» y sobrantes, lo único que se desplaza; abajo y quieto, el pie con
«Cancelar» y «Registrar». (capa: unit)

R14. [D3] MIENTRAS se desplaza la zona del registro, el `thead` de cada tabla
de la zona debe quedar fijo en lo alto de la zona al llegar a él, opaco y con
sus bordes (`border-collapse: separate`). (capa: unit — reglas CSS; M1)

R15. [D4] CUANDO la ventana de registro se repinta tras cambiar una partida
(`repreflightPartida`), el sistema debe conservar el desplazamiento de la zona
(`scrollTop`) que tenía antes del repintado. (capa: unit)

R16. La ventana «Sincronizar Sigrid» no cambia: sus reglas de F-054 R48
siguen exactamente igual y sus tests, sin tocar. Las demás ventanas
(«Completar al 100 %» y su resultado) tampoco cambian. (capa: unit)

R17. La lista cerrada de reglas `position: sticky` de `styles.css` pasa a ser
exactamente: `.topbar`, `.zona-traer thead`, `.panel-tabla thead` y
`.zona-registro thead`. Es la **única aserción enmendada** de un test
existente (`test_f054_r48_solo_dos_reglas_sticky`, F-054). (capa: unit)

## 5. Documentación y tests

R18. `docs/ARCHITECTURE.md`, sección `dedicacion-front`, debe decir qué queda
fijo al bajar (cabecera de la tabla; panel con scroll propio si desborda;
zonas de la ventana de registro) y por qué el panel usa `overflow: clip`.
(capa: unit)

R19. Los tests nuevos van en
`services/dedicacion-front/tests/test_f070_cabecera_fija.py` con nombres
`test_f070_rN_*`, sin red ni BBDD (CSS estático y el arnés `node` de los
tests del front; sin `node` se saltan con motivo y el reviewer los exige
`passed`), y en rojo con el código de antes (fase RED en
`progress/impl_F-070.md`) salvo R5, R6, R12 y R16, que fijan lo de hoy.
(capa: unit)

## 6. Fuera de alcance

- Fijar el bloque del título (salvo que D1 sea (b); design §6).
- El panel de sugerencias cuando su campo de obra queda tapado por la
  cabecera al desplazar con el editor abierto: se queda junto al campo, como
  hoy con la barra superior.
- Las ventanas «Completar al 100 %» (tablas cortas).
- Api, transfer, `index.html` (salvo D1 = (b)) y cualquier dato.
