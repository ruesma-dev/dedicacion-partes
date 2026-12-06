<!-- progress/mutacion_F-086.md -->
# F-086 · Campaña de mutación

Generado por `python -m harness.mutacion --feature F-086 --workers 2` el 2026-12-05 18:10.

## Alcance

Origen del diff: **rama** (`df92fd7789ca115db4853045bf7271bbf18ce81c` .. `feature/F-086-lectura-mes-delegacion`).

| Fichero | Líneas en alcance | Mutantes generados |
|---|---|---|
| `services/dedicacion-transfer/infrastructure/sigrid/sigrid_write_client.py` | 50 | 2 |
| **Total** | **50** | **2** |

## Totales

| Métrica | Valor |
|---|---|
| Mutantes generados | 2 |
| Mutantes evaluados | 2 |
| Muertos | 2 |
| Supervivientes | 0 (todos medidos: sin mapa no se poda) |
| Timeouts | 0 |
| Indeterminados | 0 |
| Timeouts repasados en serie | 0: ningún mutante agotó el reloj |
| Sin veredicto (base rota) | 0 |
| Tiempo total | 169.8 s |
| SHA de HEAD medido | `af596b68227a3d3aaf2cf5c49bcfa51678245785` |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-086_4rpkqt1v/wk_0/services/dedicacion-transfer` | 77.8 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-086_4rpkqt1v/wk_1/services/dedicacion-transfer` | 79.1 |
| Media por mutante evaluado (s) | 84.9 |
| Timeout efectivo por mutante (s) | 159 — derivado de la línea base × 2.0 |
| Suelo configurado (s) | 120 |
| Workers | 2 |
| Un mutante por línea | sí — 2 generados → 2 candidatos, uno por línea |
| Muestreo | no: campaña completa (2 candidatos ≤ tope 100 del nivel `critico`) |
| Selección de tests | desactivada (por defecto): todo con la suite entera, como la 1.9.0 |
| SHA del mapa | n/d |
| Medición del mapa (s) | n/d |
| Tests en la suite | n/d |
| Tamaño medio del subconjunto | n/d |
| Revalidados con la suite entera | n/d |
| Subconjuntos descartados | n/d |
| Podados (sin ejecutar) | n/d |
| Tiempo ahorrado por la poda (s) — derivado: podados × línea base | n/d |
| Media por mutante juzgado con la suite entera (s) | 36.9 (2 mutantes) |

## Cómo se juzgó

- Cada mutante con la **suite entera**, como en la 1.9.0: la selección de tests está apagada por defecto (en la suite del propio arnés costó más de lo que ahorró). Se enciende con `--con-seleccion` en la orden o con `mutacion.seleccion_de_tests: true` en `harness/rigor.local.json`; la orden manda sobre la clave.


## Supervivientes

Ninguno: cada mutación aplicada la cazó al menos un test.

