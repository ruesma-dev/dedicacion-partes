<!-- progress/mutacion_F-087.md -->
# F-087 · Campaña de mutación

Generado por `python -m harness.mutacion --feature F-087 --workers 4` el 2026-12-09 22:21.

## Alcance

Origen del diff: **rama** (`e1784cf1abb246bdd3584849fc4269d7100049dd` .. `feature/F-087-comentarios-en-el-excel`).

| Fichero | Líneas en alcance | Mutantes generados |
|---|---|---|
| `services/dedicacion-api/application/use_cases.py` | 8 | 3 |
| `services/dedicacion-api/domain/models.py` | 4 | 0 — sin mutantes |
| `services/dedicacion-api/infrastructure/db/repositories.py` | 16 | 0 — sin mutantes |
| `services/dedicacion-api/infrastructure/excel/contenido.py` | 53 | 12 |
| `services/dedicacion-api/infrastructure/excel/exporter.py` | 12 | 2 |
| `services/dedicacion-api/interface_adapters/api/routes.py` | 3 | 1 |
| **Total** | **96** | **18** |

## Totales

| Métrica | Valor |
|---|---|
| Mutantes generados | 18 |
| Mutantes evaluados | 16 |
| Muertos | 16 |
| Supervivientes | 0 (todos medidos: sin mapa no se poda) |
| Timeouts | 0 |
| Indeterminados | 0 |
| Timeouts repasados en serie | 0: ningún mutante agotó el reloj |
| Sin veredicto (base rota) | 0 |
| Tiempo total | 1175.1 s |
| SHA de HEAD medido | `9b7b1ba9eded79b72ee0b67eba6bc8a468d5a9be` |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-087_0np0ttpr/wk_0/services/dedicacion-api` | 240.6 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-087_0np0ttpr/wk_1/services/dedicacion-api` | 242.0 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-087_0np0ttpr/wk_2/services/dedicacion-api` | 242.9 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-087_0np0ttpr/wk_3/services/dedicacion-api` | 241.2 |
| Media por mutante evaluado (s) | 73.4 |
| Timeout efectivo por mutante (s) | 486 — derivado de la línea base × 2.0 |
| Suelo configurado (s) | 120 |
| Workers | 4 |
| Un mutante por línea | sí — 18 generados → 16 candidatos, uno por línea |
| Muestreo | no: campaña completa (16 candidatos ≤ tope 20 del nivel `estandar`) |
| Selección de tests | desactivada (por defecto): todo con la suite entera, como la 1.9.0 |
| SHA del mapa | n/d |
| Medición del mapa (s) | n/d |
| Tests en la suite | n/d |
| Tamaño medio del subconjunto | n/d |
| Revalidados con la suite entera | n/d |
| Subconjuntos descartados | n/d |
| Podados (sin ejecutar) | n/d |
| Tiempo ahorrado por la poda (s) — derivado: podados × línea base | n/d |
| Media por mutante juzgado con la suite entera (s) | 148.9 (16 mutantes) |

## Cómo se juzgó

- Cada mutante con la **suite entera**, como en la 1.9.0: la selección de tests está apagada por defecto (en la suite del propio arnés costó más de lo que ahorró). Se enciende con `--con-seleccion` en la orden o con `mutacion.seleccion_de_tests: true` en `harness/rigor.local.json`; la orden manda sobre la clave.


## Supervivientes

Ninguno: cada mutación aplicada la cazó al menos un test.

## Ficheros sin mutantes

Cada uno tiene líneas en alcance y el generador no ha sacado de ellas ni un mutante: la campaña no las ha juzgado. Declara por qué no hay nada que mutar (solo declaraciones, cadenas, imports) o qué test de la fase RED cubre el cambio. El reviewer hace la prueba de control (`generar_mutantes` sin exclusión de alcance) y ninguna declaración puede quedarse en `PENDIENTE` al cerrar la feature.

### `services/dedicacion-api/domain/models.py` — 4 líneas en alcance, 0 mutantes

#### Declaración del implementer

> Nada que mutar: las 4 líneas son el docstring de `ImporteMes` y la declaración del campo `tipo_res: str | None = None` (sin operadores, constantes ni ramas). Lo cubren `test_f087_comentarios_mes_ruta_real.py` (la etiqueta «Vehículo propio VP01: …» sale de `tipo_res`; en la fase RED 1 caía con `AttributeError: 'ImporteMes' object has no attribute 'tipo_res'`) y `test_f069_r3_lecturas_por_trabajador_y_del_periodo`.

### `services/dedicacion-api/infrastructure/db/repositories.py` — 16 líneas en alcance, 0 mutantes

#### Declaración del implementer

> Nada que mutar: las 16 líneas son la firma de `_a_importe` con parámetros por defecto `None`, la lista de columnas del `select` y los desempaquetados `f, _, *rv` / `f, trabajador, *rv` (sin operadores, comparaciones ni constantes que el generador sepa mutar). Lo cubren `test_f087_comentarios_mes_ruta_real.py` (`PgImporteRepository` real sobre `_SesionFiel`, que responde por las columnas que pide la consulta: sin `tipo`, `tipo_res` o `cod` en el `select`, la etiqueta no llega y el test cae; fase RED 1 y 2 del informe) y `test_f069_r3_lecturas_por_trabajador_y_del_periodo`, migrado en la pasada de campaña al doble fiel `_SesionFielImportes`, que exige `tipo`, `tipo_res` y `cod` en el `ImporteMes` leído por `de_trabajador` y `del_periodo`.

