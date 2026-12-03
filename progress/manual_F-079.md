<!-- progress/manual_F-079.md -->
# F-079 · verificaciones MANUAL

**T8 y T9 HECHAS el 2026-12-03 por el líder, a petición del humano** («haz las pruebas manuales de la feature»), en modo pruebas. **T10 sigue pendiente del humano**, porque hay que mirar la pantalla de escritorio de Sigrid.

## Entorno

- **Código.** Transfer, api y front locales desde la copia principal en `dev` (F-079 ya unida, merge `3e1d190`; la rama de trabajo era `chore/backlog-F-083`, que no toca código). `python main.py` desde la carpeta de cada servicio.
- **Transfer.** `/health` da `"modo_pruebas": true`, `"obra_pruebas": "0404"` y `"database": "ruesma"`. Se comprobó antes de cualquier escritura.
- **Cuadrante local 05/2032.** Tres trabajadores, cada uno con vinculados, al 100 % en la 0722 (el transfer lo desvía a la 0404):
  - recurso **1820890**: TF, CO y VE, más una caja y un viaje sin importe, que se omiten;
  - recurso **1972126**: TF y CO (el de prueba de F-054);
  - recurso **2164021**: TF, más un VP y una caja sin importe, que se omiten. Su línea no tenía partida en la 0722, así que se le eligió en local CI.1.5 para que entrara.

  Ni nombres ni precios en este fichero; las salidas completas de `estado` se quedan en el scratchpad de la sesión.
- **Antes de empezar.** `prueba_escritura_porcentajes.py estado --ano 2032 --mes 5` da `Parte 2032/05: existe=False`.

## T8 · M1, parte vacío (R20) · CUMPLE

**Qué se hizo.**
1. En el front local, en Mayo 2032, se filtra por `0722`: quedan los 3 trabajadores.
2. Se pulsa «Registrar visibles (3)». El modal avisa «MODO PRUEBAS: se escribiría en la obra 0404». Se pulsa «Registrar».

**Resultado en Sigrid.** Se crea el parte **PT32/00004** (`hmo` 2887403) con 9 líneas, todas `PRUEBA-PORC`. Por `pos`:

| `pos` | `ide` | recurso | hora | `synckey` |
|---|---|---|---|---|
| 64 | 417390 | 1820890 | MPRL | `porcentajes:494` |
| 80 | 417394 | 1844133 | OTEL | `porcentajes:vin:494:1844133` |
| 96 | 417395 | 1844667 | OGAS | `porcentajes:vin:494:1844667` |
| 112 | 417396 | 2809842 | MESVE | `porcentajes:vin:494:2809842` |
| 128 | 417389 | 1972126 | MENC | `porcentajes:492` |
| 149 | 417392 | 1975857 | OTEL | `porcentajes:vin:492:1975857` |
| 170 | 417393 | 1975883 | OGAS | `porcentajes:vin:492:1975883` |
| 192 | 417391 | 2164021 | MADM | `porcentajes:495` |
| 256 | 417397 | 2180530 | OTEL | `porcentajes:vin:495:2180530` |

- Cada titular va seguido de sus vinculados.
- Las personas salen por orden alfabético de nombre.
- Las `pos` son crecientes y únicas.
- Los `ide` siguen el orden de escritura: primero los titulares y luego los vinculados, en otra fase. Por eso un `ide` menor no implica una `pos` menor.

**Log del transfer.**
- Fase T: una lectura `posiciones_de_partes filas=0` (el parte era nuevo) y `escritas=3`.
- Fase V: una lectura `posiciones_de_partes filas=3` y `vinculados escritos=6`.
- Hay exactamente una lectura de posiciones por fase.
- `DELETE` en todo el log: 0.

## T9 · M2, vinculado nuevo de una persona ya registrada (R21) · CUMPLE

**Qué se hizo.**
1. Se guarda la salida de `estado`.
2. Se teclea un importe de caja (100) al recurso vinculado 1844134 (CAJA) del trabajador 1820890. Ese trabajador no tenía caja con importe y tiene detrás a otra persona en el parte, que es lo que distingue «entre su titular y la línea siguiente» de «al final».

   La tarea decía «al segundo trabajador», pero el segundo por orden alfabético (1972126) no tiene ningún vinculado de importe. El primero sí, y es el caso que prueba la posición intermedia.
3. Desde el front, «Registrar en Sigrid solo este trabajador». El modal enseña todo `ya_registrado` salvo la caja (escribir, CI.4.15) y el viaje sin importe (omitir). Se pulsa «Registrar».

**Resultado en Sigrid.**
- Hay 10 líneas.
- La nueva es la **417398**, en **`pos` 120**, recurso 1844134, hora CO, `synckey` `porcentajes:vin:494:1844134`. Queda entre el último vinculado de su titular (`pos` 112) y el siguiente titular (`pos` 128): `pos` intermedia, no al final.
- Al comparar las dos salidas de `estado`, **ninguna de las 9 líneas anteriores cambia de `ide` ni de `pos`**.

**Log del transfer.**
- Ninguna lectura de posiciones en la fase T, porque no se inserta ningún titular.
- Una sola lectura en la fase V (`posiciones_de_partes filas=9`) y `vinculados escritos=1`.
- `DELETE`: 0.

## T10 · M3, la pantalla de Sigrid sigue la `pos` · PENDIENTE (humano)

- **Qué hacer.** Abrir en Sigrid de escritorio el parte **PT32/00004** de la 0404 (05/2032). El orden en pantalla debe ser el de la tabla de T8, con la caja 417398 tras la línea 417396.
- **Si no coincide**, PARA y se vuelve a proponer.
- **Limpieza.** Las 10 líneas quedan en el parte. No se lanza `limpiar --confirmar` sin el OK del humano: borra todas las líneas `PRUEBA-PORC` de todos los meses.
- **Cuadrante local.** El 05/2032 queda con los 3 trabajadores, la partida elegida y la caja tecleada. Es la base local y no afecta a nada más.
