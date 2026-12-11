<!-- progress/mutacion_F-090.md -->
# F-090 · Campaña de mutación

Generado por `python -m harness.mutacion --feature F-090 --workers 1` el 2026-12-11 20:59.

## Alcance

Origen del diff: **rama** (`1dca6897c39da66a21ddb70d72c3d686520ae7da` .. `feature/F-090-orden-parte-delegacion`).

| Fichero | Líneas en alcance | Mutantes generados |
|---|---|---|
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py` | 11 | 1 |
| **Total** | **11** | **1** |

## Totales

| Métrica | Valor |
|---|---|
| Mutantes generados | 1 |
| Mutantes evaluados | 1 |
| Muertos | 1 |
| Supervivientes | 0 (todos medidos: sin mapa no se poda) |
| Timeouts | 0 |
| Indeterminados | 0 |
| Timeouts repasados en serie | 0: ningún mutante agotó el reloj |
| Sin veredicto (base rota) | 0 |
| Tiempo total | 163.0 s |
| SHA de HEAD medido | `0f42e3450869af186955d19e371e2efc982eb1b1` |
| Línea base (s) — `services/dedicacion-transfer` | 74.2 |
| Media por mutante evaluado (s) | 163.0 |
| Timeout efectivo por mutante (s) | 149 — derivado de la línea base × 2.0 |
| Suelo configurado (s) | 120 |
| Workers | 1 |
| Un mutante por línea | sí — 1 generados → 1 candidatos, uno por línea |
| Muestreo | no: campaña completa (1 candidatos ≤ tope 100 del nivel `critico`) |
| Selección de tests | desactivada (por defecto): todo con la suite entera, como la 1.9.0 |
| SHA del mapa | n/d |
| Medición del mapa (s) | n/d |
| Tests en la suite | n/d |
| Tamaño medio del subconjunto | n/d |
| Revalidados con la suite entera | n/d |
| Subconjuntos descartados | n/d |
| Podados (sin ejecutar) | n/d |
| Tiempo ahorrado por la poda (s) — derivado: podados × línea base | n/d |
| Media por mutante juzgado con la suite entera (s) | 44.2 (1 mutantes) |

## Cómo se juzgó

- Cada mutante con la **suite entera**, como en la 1.9.0: la selección de tests está apagada por defecto (en la suite del propio arnés costó más de lo que ahorró). Se enciende con `--con-seleccion` en la orden o con `mutacion.seleccion_de_tests: true` en `harness/rigor.local.json`; la orden manda sobre la clave.


## Supervivientes

Ninguno: cada mutación aplicada la cazó al menos un test.

