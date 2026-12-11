<!-- progress/manual_F-088.md -->
# F-088 · verificación MANUAL M1 (T9)

**HECHA el 2026-12-11 por el líder, a petición del humano** («haz prueba m1») y **«sin escribir en sigrid»**: cumple lo aprobado, con dos hallazgos (abajo). Por esa condición, el paso (4) de la M1 (aviso final de un registro que escribe) **no se ha probado**.

## Entorno

- Transfer, api y front locales desde la copia principal (`dev`, `ded7a1d`). `/health` del transfer: `"modo_pruebas": true`, obra `0404`.
- **Cómo se garantiza que no se escribe:** el transfer solo estuvo en marcha para previsualizar; antes de cada «Registrar» se paró y se comprobó el puerto 8006 libre. `estado` de 10/2026 y 04/2032, antes y después: idénticos.
- Chrome, sin permiso adicional para la descarga automática.

## Resultado

| Comprobación | 10/2026 (191 trabajadores, 12 obras) | 04/2032 (un trabajador, caso preparado) |
|---|---|---|
| Baja solo a Descargas, en 1-2 s | `registro_sigrid_202610_emp1_20261211-100245.xlsx` | `registro_sigrid_203204_emp1_20261211-100613.xlsx` |
| «Se envía a registrar» = modal | 58 filas: 46 se escriben y 12 se omiten | 8 acciones y la `CIV` |
| «Incidencias» = modal | 12 omitidas, 10 avisos, 9 «Sin partida» | 5 omitidas |
| Casilla marcada | «Sí» en la marcada, «No» en las otras 8 | no hay |
| `CI*` en «Se envía a registrar» | no hay | sí, con inicio, fin y parte |
| Parte de una «Omitida» de trabajador | no hay | sí |

- El Excel sale con el transfer parado: no depende de él. El registro, sin transfer, acaba en «0 escritas».
- El «No coincide» de 10/2026 no tiene líneas: ni el modal ni el Excel lo enseñan (R17 i).

## Hallazgos (no los corrige esta prueba; decide el humano)

1. **«Origen de la partida» sale vacía en las 58 filas.** R16 la toma de `partida_origen`, que aquí viene siempre nula; lo que enseña el modal («casada por categoría», «CI del tipo»…) sale de `partida_metodo` (`rotuloOrigen`, `app.js`).
2. **La Parte de un delegado lleva los dos partes de su obra** («PT26/00373 · PT26/00449») aunque él va solo al de delegación. Es lo que dice la enmienda de R16 (todos los de `obra.partes`), pero confunde.

## Limpieza

En la base local, 04/2032 se preparó con una `CIV` y una partida inexistente; las dos se quitaron. Servicios locales parados. Los dos Excel siguen en Descargas.
