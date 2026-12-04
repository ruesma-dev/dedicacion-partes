# spec_F-070 · Spec escrita (spec-author, 2026-12-04)

Carpeta: `specs/F-070-cabecera-fija/` (requirements 143/150, design 225/250,
tasks 11 tareas; `python -m harness.tamano --feature F-070`: dentro de topes).
Rigor `estandar`, sin disparador de `critico`. Solo front. Frontera: no.

## Lo que encontré en el código

- Lo que impide hoy la cabecera fija: `.panel-tabla { overflow-x: auto }` (y
  `.panel { overflow: hidden }`) convierten el panel en contenedor de
  desplazamiento; un `thead` sticky se pegaría al panel, no a la ventana.
- La ventana «Sincronizar Sigrid» ya tiene cabecera fija (F-054 R48). La de
  «Registrar en Sigrid» no.
- `test_f054_r48_solo_dos_reglas_sticky` fija la lista cerrada de reglas
  sticky: la spec la enmienda (R17), única aserción existente que cambia.
- Con `border-collapse: collapse` la raya entre subfilas se ve hoy sólida
  (gana al `border-top` discontinuo de F-050 R22). Con `separate` (necesario
  para que los bordes viajen con la cabecera) se verá discontinua: lo mira la
  MANUAL M1; si se prefiere sólida es un cambio de una palabra.
- Prefijo `test_f070_` ya usado en `tests/` de la raíz por la F-070 del arnés;
  el fichero nuevo va en `services/dedicacion-front/tests/` con otro nombre.
- No hay capa e2e (`harness/servicios.json` sin bloque `e2e`): lo visual va
  con tests estáticos y MANUAL M1 (design §8).

## Decisiones abiertas para el humano (design §12)

| Decisión | Recomendado |
|---|---|
| D1 Qué queda fijo: (a) solo títulos y filtros de la tabla; (b) también título, mes, botones y buscador; (c) franja compacta de botones (feature aparte) | (a) |
| D2 Pantalla estrecha: (a) scroll interno del panel con cabecera fija; (b) como hoy, sin fijar; (c) scroll interno siempre | (a) |
| D3 Ventana de registro: (a) tres zonas como F-054; (b) no tocarla; (c) `thead` fijo sin zonas (descartado en F-054) | (a) |
| D4 Repintar el registro tras cambiar partida: (a) conserva el desplazamiento; (b) vuelve arriba (hoy) | (a) |

Con otra opción, el design §6 dice qué requisitos y reglas cambian.

## Dudas

Ninguna bloqueante.
