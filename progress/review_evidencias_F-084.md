<!-- progress/review_evidencias_F-084.md -->
Revisión de evidencias desde 62c7f45 (HEAD revisado: `f882203`)

# F-084 · Review de evidencias (`critico`, declarado en `features.json`)

**Veredicto: APROBADO** (APPROVED). Sin bloqueos; una observación menor.

**Condición de cierre, no de esta pasada:** el nivel exige cero supervivientes salvo justificación aceptada **por escrito
por el humano**. Los 5 equivalentes propuestos siguen sin aceptar. Sin esa aceptación en la PARADA 2, F-084 no pasa a `done`.

Review principal: APROBADA en la pasada 2 (`progress/review_F-084.md`, sobre `62c7f45`). Desde ahí solo cambian ese informe
y `current.md`. Desde `d8a6ea4`, el SHA medido, en `services/` solo cambia `test_f084_casado.py` (+29 líneas, 4 casos).

## El informe de mutación es válido y reproducible

| Qué | Comprobación | Resultado |
|---|---|---|
| Alcance y número | Recalculados con `harness.alcance` y `harness.mutacion` | Iguales: 244 líneas en 7 ficheros, 65 generados, 38 candidatos |
| Regla del nivel | Uno por línea, 60 % acotado a [100, 300], semilla 20261030 | 38 ≤ 100: campaña completa, como declara. Los 38 del `.json`, idénticos al sorteo recalculado |
| Veredictos | Los 38 **reejecutados**, en serie, con la suite entera del transfer y `-x`, en una copia de `d8a6ea4` | 35 muertos (todos, código 1) y los mismos 3 supervivientes (código 0) |
| Ronda a mano | Los 21 reejecutados con la suite entera, sin `-x` | Los 21 iguales, **con el mismo número de fallos** en cada fila |
| Base | Antes y después, en la copia | 2546 passed, 4 skipped: lo declarado |
| Ficheros con 0 mutantes | Prueba de control sobre el fichero entero | 184 (`envio_registro.py`) y 150 (`registro_sigrid.py`): el generador funciona. Sus líneas en alcance son una cadena, un comentario y otra cadena: cero legítimo |

No se ha usado `python -m harness.mutacion` para repetirla (814,8 s, pasa de 60 s): los mutantes los he generado y aplicado con
sus funciones, desde un guion propio y fuera del repositorio. Es más de lo que pide el protocolo, que bastaba con el recálculo.

**Contra los tests de HEAD** (copia de `f882203`, base 2550 passed, 4 skipped): los 3 supervivientes, E1 y E21 siguen vivos;
E7 muere con 1 fallo, en `test_f084_r5_las_de_la_partida_no_cuentan_para_el_nombre`, como dice su fila.

## Los 5 equivalentes: las demostraciones se sostienen

Ejecutadas las cinco, con la salida declarada. El juicio es mío; **la aceptación es del humano**.

| Mutante | Por qué se sostiene |
|---|---|
| `partida_matcher.py:205`, `strict=False` | `claves` es una comprensión sin filtro sobre la lista `puntuadas`, una línea antes: la longitud es siempre la misma |
| `propuesta_partida.py:110`, `* 101` | La clave solo se compara (`max` e igualdad, l. 125-126) y no sale de la función. Con meses 0-12, el orden es el mismo y no hay valores repetidos |
| `reglas_vinculados.py:314`, `not n` | `_la_unica` da `None` o un `PartidaNodo`, sin `__bool__` ni `__len__`: siempre verdadero |
| E1, orden de la clave | Con rol exacto, las palabras de la categoría y del rol son las mismas y `_score_rol` da 1,0, el máximo: la exacta gana en los dos órdenes. La demostración recorre 568 pares, no un caso vacío |
| E21, sin el defecto de `titular` | `ci` se llama una sola vez y dentro de `partida_del_vinculado` (l. 410), que no la guarda: se ejecuta en la misma vuelta del bucle |

## RM1-RM7

- **RM1** [x] SHA completo `d8a6ea43…`; es antepasado de HEAD y después no cambia producción: el alcance medido es el revisado.
- **RM2** [x] 38 × 21,4 s ≈ 814,8 s. Coste real, 21,4 × 4 workers = 85,6 s, contra una base de 90-93 s. Coherente.
- **RM3** [x] Ningún equivalente entre los muertos. He mirado los tres dudosos, y cada uno cae por un cambio observable:
  l. 191 `round(…, 5)`, en `r4_el_umbral_sigue_siendo_parametro`; l. 203 `round(x, 7)`, en `r7_el_empate_es_a_6_decimales`;
  los defectos de `hide` y `fec`, en `test_f050_r4_historial_mapea_las_filas`.
- **RM4** No ha hecho falta: se ha reejecutado con la suite entera.
- **RM5** [x] La muestra exigida es uno; reproducidas las cinco demostraciones.
- **RM6** [x] No se quitó código defensivo para matar mutantes: después de medir no se tocó producción.
- **RM7** N/A: el requisito central no es una puerta que preceda a colaboradores. Los órdenes de decisión que sí hay
  (historial antes que viaje, viajes antes que titular y vehículos) los probó la principal (m8-m10): mueren.

## Evidencias declaradas, contra la rama

- **`ARNES_SIN_CACHE=1 bash harness/init.sh`** sobre `f882203`: código 0, `ENTORNO LISTO`, ningún `[KO]`. Raíz 2344 passed /
  47 skipped (1715,0 s); api 2059; front 851; transfer 2554: los números de «Evidencias».
- **Cobertura**: `PUERTA COBERTURA` 100,0 % de 87 (87/87). **Tamaño**: en los topes (impl 219/220).
- **Mutación y ronda a mano**: las cifras de `impl_F-084.md` son las del informe y las de mi repetición; declara 4 workers.
- **e2e**: N/A, ningún servicio declara el bloque e2e (línea `CAPA E2E`).
- Había suites de otros repositorios en la máquina: mis tiempos no sirven para comparar, los veredictos sí.

## Checkpoints de C4 bis que quedaban pendientes

- [x] Informe de la herramienta, con totales verificados, regla del nivel cumplida y sin «CAMPAÑA NO VÁLIDA» ni base rota.
- [x] Supervivientes reproducidos a mano. [x] Muertos comprobados. [x] Tiempos coherentes. [x] RM1, RM2, RM5 y RM6.
- [x] Cada superviviente con su análisis y cada fichero sin mutantes con su declaración; nada en `PENDIENTE`.
- **Pendiente del humano (PARADA 2)**: la aceptación escrita de los 5 equivalentes. Está anotada en «⚠» de `current.md`.
- N/A: campaña manual sustitutiva (la automática dio 65 mutantes); podados (selección de tests apagada).

Las tres observaciones de la principal: O1, recogida en «⚠» de `current.md`; O2, en `azure-apps` (`03f849f`); O3 no pedía nada.

## Bloqueos

Ninguno.

## Observaciones

1. **E1 · `progress/mutacion_F-084.md` l. 89.** El análisis dice que el mes es `hmores.mes`, y las dos lecturas lo toman de la
   cabecera del parte, `hmo.mes` (`m.mes AS mes`, `sigrid_write_client.py` l. 520 y 554). La equivalencia no cambia: vale
   para cualquier mes entre 0 y 12. Qué hacer: corregir el nombre antes de que el humano lea el análisis en la PARADA 2.
