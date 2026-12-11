<!-- progress/mutacion_F-089.md -->
# F-089 · Campaña de mutación

Generado por `python -m harness.mutacion --feature F-089 --workers 4` el 2026-12-11 11:33.

## Alcance

Origen del diff: **rama** (`ded7a1db6d23bc1cfdcbcf5a2a185fb199bc0f45` .. `feature/F-089-excel-registro-origen-y-parte`).

| Fichero | Líneas en alcance | Mutantes generados |
|---|---|---|
| `services/dedicacion-api/application/envio_registro.py` | 64 | 25 |
| **Total** | **64** | **25** |

## Totales

| Métrica | Valor |
|---|---|
| Mutantes generados | 25 |
| Mutantes evaluados | 15 |
| Muertos | 15 |
| Supervivientes | 0 (todos medidos: sin mapa no se poda) |
| Timeouts | 0 |
| Indeterminados | 0 |
| Timeouts repasados en serie | 0: ningún mutante agotó el reloj |
| Sin veredicto (base rota) | 0 |
| Tiempo total | 1333.3 s |
| SHA de HEAD medido | `ae880240ccdb06ba613577e9bd0c8032f9d78751` |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-089_qnt1rrki/wk_0/services/dedicacion-api` | 171.6 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-089_qnt1rrki/wk_1/services/dedicacion-api` | 171.2 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-089_qnt1rrki/wk_2/services/dedicacion-api` | 171.2 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-089_qnt1rrki/wk_3/services/dedicacion-api` | 171.1 |
| Media por mutante evaluado (s) | 88.9 |
| Timeout efectivo por mutante (s) | 344 — derivado de la línea base × 2.0 |
| Suelo configurado (s) | 120 |
| Workers | 4 |
| Un mutante por línea | sí — 25 generados → 15 candidatos, uno por línea |
| Muestreo | no: campaña completa (15 candidatos ≤ tope 20 del nivel `estandar`) |
| Selección de tests | desactivada (por defecto): todo con la suite entera, como la 1.9.0 |
| SHA del mapa | n/d |
| Medición del mapa (s) | n/d |
| Tests en la suite | n/d |
| Tamaño medio del subconjunto | n/d |
| Revalidados con la suite entera | n/d |
| Subconjuntos descartados | n/d |
| Podados (sin ejecutar) | n/d |
| Tiempo ahorrado por la poda (s) — derivado: podados × línea base | n/d |
| Media por mutante juzgado con la suite entera (s) | 220.5 (15 mutantes) |

## Cómo se juzgó

- Cada mutante con la **suite entera**, como en la 1.9.0: la selección de tests está apagada por defecto (en la suite del propio arnés costó más de lo que ahorró). Se enciende con `--con-seleccion` en la orden o con `mutacion.seleccion_de_tests: true` en `harness/rigor.local.json`; la orden manda sobre la clave.


## Supervivientes

Ninguno: cada mutación aplicada la cazó al menos un test.

