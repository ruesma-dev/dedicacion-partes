# spec_F-070 · Spec escrita y rehecha (spec-author, 2026-12-04)

Carpeta: `specs/F-070-cabecera-fija/` (requirements 150/150, design 244/250,
tasks 11 tareas; `python -m harness.tamano --feature F-070`: dentro de topes).
Rigor `estandar`, sin disparador de `critico`. Solo front. Frontera: no.

## Versión 2 (misma fecha): rehecha con la respuesta del humano

«f70 d1 todo el paquete superior. es poner un scroll dentro del paquete donde
estan los nombres y que baje eso». D1 decidida (todo el bloque superior fijo)
y D2 decidida por derivación (scroll propio de la zona en cualquier ancho,
horizontal en el mismo contenedor). Ambas anotadas en «Decidido» del design
§12 con la cita.

Cómo: la página pasa a ser una columna flexible del alto de la ventana; la
zona de trabajadores (`.panel-tabla`) toma el alto libre y es lo único que se
desplaza, con el `thead` sticky dentro (va con las columnas en horizontal).
El alto se recalcula solo (CSS flex, sin medir en JS). Fallback: por debajo
de 240 px de zona, la página vuelve a desplazarse entera.

## Lo que encontré en el código

- Hoy `.panel-tabla { overflow-x: auto }` ya es contenedor de scroll, pero
  sin tope de alto: un `thead` sticky nunca se fijaría.
- «Sincronizar Sigrid» ya tiene cabecera fija (F-054 R48); «Registrar» no.
- `test_f054_r48_solo_dos_reglas_sticky` fija la lista cerrada de reglas
  sticky: se enmienda (R19), única aserción existente que cambia.
- Con `collapse` la raya entre subfilas se ve sólida; con `separate`
  (necesario para que los bordes viajen con la cabecera) se verá discontinua,
  como declaró F-050 R22. Lo mira M1; cambiarla es una palabra.
- `teclas` no trata AvPág/RePág/Inicio/Fin; con la página quieta, el
  navegador las manda al último contenedor pulsado: por eso D5.
- Paneles flotantes (sugerencias, selector de partida) ya cuelgan de
  `<body>` con `position: fixed`: el `overflow` de la zona no los recorta.
- Prefijo `test_f070_` ya usado en `tests/` de la raíz por la F-070 del arnés;
  el fichero nuevo va en `services/dedicacion-front/tests/` con otro nombre.
- Sin capa e2e: lo visual va con tests estáticos y MANUAL M1 (design §9).

## Riesgo con números (design §6)

Portátil 1366×768 (~640 px de ventana): el bloque fijo come ~65 % (≈ 5
trabajadores a la vista); con D6 (a), ~52 % (≈ 7). Peor caso (periodo cerrado
y fichas en dos líneas): ≈ 4. En 1080p, ≈ 12. Estimaciones a medir en M1.

## Decisiones para el humano (design §12)

| Decisión | Estado | Recomendado |
|---|---|---|
| D1 Qué queda fijo | Decidido 2026-12-04: todo el bloque superior | — |
| D2 Scroll y pantalla estrecha | Decidido 2026-12-04: scroll propio siempre | — |
| D3 Ventana de registro en tres zonas | pendiente de confirmar | (a) |
| D4 Conservar el desplazamiento al repintar el registro | pendiente de confirmar | (a) |
| D5 AvPág/RePág/Inicio/Fin: (a) desplazan la zona sin mover el cursor; (b) además mueven el cursor; (c) nada propio | nueva, abierta | (a) |
| D6 Ventanas ≤ 800 px de alto: (a) ocultar atajos y apretar márgenes; (b) nada; (c) (a) y ocultar la etiqueta del título | nueva, abierta | (a) |

## Dudas

Ninguna bloqueante.
