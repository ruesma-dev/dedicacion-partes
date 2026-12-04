<!-- progress/mutacion_F-053.md -->
# F-053 · Campaña de mutación

Generado por `python -m harness.mutacion --feature F-053 --workers 4` el 2026-12-04 19:24.

## Alcance

Origen del diff: **rama** (`7229d404f8b89d1c31fe8f10a8b3c51a6fcb4d85` .. `feature/F-053-delegados-gastos-generales`).

| Fichero | Líneas en alcance | Mutantes generados |
|---|---|---|
| `services/dedicacion-api/application/registro_sigrid.py` | 3 | 2 |
| `services/dedicacion-transfer/application/pipelines/poner_a_cero.py` | 15 | 2 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py` | 389 | 125 |
| `services/dedicacion-transfer/application/pipelines/registro_vinculados.py` | 32 | 10 |
| `services/dedicacion-transfer/application/services/delegacion.py` | 273 | 53 |
| `services/dedicacion-transfer/application/services/lecturas_lote.py` | 75 | 24 |
| `services/dedicacion-transfer/config/settings.py` | 33 | 1 |
| `services/dedicacion-transfer/domain/models/registro_models.py` | 28 | 3 |
| `services/dedicacion-transfer/infrastructure/sigrid/sigrid_write_client.py` | 217 | 32 |
| `services/dedicacion-transfer/interface_adapters/api/app.py` | 3 | 0 — sin mutantes |
| `services/dedicacion-transfer/prueba_escritura_porcentajes.py` | 174 | 55 |
| **Total** | **1242** | **307** |

## Totales

| Métrica | Valor |
|---|---|
| Mutantes generados | 307 |
| Mutantes evaluados | 114 |
| Muertos | 105 |
| Supervivientes | 9 (todos medidos: sin mapa no se poda) |
| Timeouts | 0 |
| Indeterminados | 0 |
| Timeouts repasados en serie | 0: ningún mutante agotó el reloj |
| Sin veredicto (base rota) | 0 |
| Tiempo total | 1180.1 s |
| SHA de HEAD medido | `1deaa72c1513fe0c0959fa8e3e6a0e9cdbc64ada` |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_lb1rkkjc/wk_0/services/dedicacion-api` | 134.5 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_lb1rkkjc/wk_0/services/dedicacion-transfer` | 63.3 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_lb1rkkjc/wk_1/services/dedicacion-transfer` | 59.2 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_lb1rkkjc/wk_2/services/dedicacion-transfer` | 59.2 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_lb1rkkjc/wk_3/services/dedicacion-transfer` | 59.0 |
| Media por mutante evaluado (s) | 10.4 |
| Timeout efectivo por mutante (s) | 269 — derivado de la línea base × 2.0 |
| Suelo configurado (s) | 120 |
| Workers | 4 |
| Un mutante por línea | sí — 307 generados → 190 candidatos, uno por línea |
| Muestreo | sí — 114 de 190 candidatos, semilla `20261030`, nivel `critico`; tope: 60 % de 190 candidatos, acotado a [100, 300] |
| Selección de tests | desactivada (por defecto): todo con la suite entera, como la 1.9.0 |
| SHA del mapa | n/d |
| Medición del mapa (s) | n/d |
| Tests en la suite | n/d |
| Tamaño medio del subconjunto | n/d |
| Revalidados con la suite entera | n/d |
| Subconjuntos descartados | n/d |
| Podados (sin ejecutar) | n/d |
| Tiempo ahorrado por la poda (s) — derivado: podados × línea base | n/d |
| Media por mutante juzgado con la suite entera (s) | 27.0 (114 mutantes) |

## Cómo se juzgó

- Cada mutante con la **suite entera**, como en la 1.9.0: la selección de tests está apagada por defecto (en la suite del propio arnés costó más de lo que ahorró). Se enciende con `--con-seleccion` en la orden o con `mutacion.seleccion_de_tests: true` en `harness/rigor.local.json`; la orden manda sobre la clave.


## Supervivientes

Cada superviviente es una línea que ningún test comprueba de verdad, o una mutación equivalente. Distinguirlo es trabajo del implementer: ningún análisis puede quedarse sin completar al cerrar la feature.

### 1. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:612` [veracidad]

- Original: `if od is None:`
- Mutado:   `if not od:`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 2. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:674` [booleano]

- Original: `del_periodo=[*normales, *pd.del_periodo], delegacion=True)`
- Mutado:   `del_periodo=[*normales, *pd.del_periodo], delegacion=False)`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 3. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:879` [entero]

- Original: `partida, motivo = {"ide": 0, "cod": None}, None`
- Mutado:   `partida, motivo = {"ide": 1, "cod": None}, None`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 4. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1204` [veracidad]

- Original: `if dentro is None or dentro(ls):`
- Mutado:   `if not dentro or dentro(ls):`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 5. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1422` [veracidad]

- Original: `if p is None:`
- Mutado:   `if not p:`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 6. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1647` [logico]

- Original: `if not (p.existe and p.ide):`
- Mutado:   `if not (p.existe or p.ide):`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 7. `services/dedicacion-transfer/application/pipelines/registro_vinculados.py:684` [logico]

- Original: `if not (p.existe and p.ide):`
- Mutado:   `if not (p.existe or p.ide):`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 8. `services/dedicacion-transfer/application/services/delegacion.py:164` [veracidad]

- Original: `return a.marca if a is not None else None`
- Mutado:   `return a.marca if a else None`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 9. `services/dedicacion-transfer/prueba_escritura_porcentajes.py:243` [booleano]

- Original: `"es_postventa": False} for n, r in enumerate(recursos)])`
- Mutado:   `"es_postventa": True} for n, r in enumerate(recursos)])`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

## No muertos: código de salida

| Fichero:línea | Operador | Veredicto | Código |
|---|---|---|---|
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:612` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:674` | booleano | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:879` | entero | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1204` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1422` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1647` | logico | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_vinculados.py:684` | logico | superviviente | 0 |
| `services/dedicacion-transfer/application/services/delegacion.py:164` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/prueba_escritura_porcentajes.py:243` | booleano | superviviente | 0 |

## Ficheros sin mutantes

Cada uno tiene líneas en alcance y el generador no ha sacado de ellas ni un mutante: la campaña no las ha juzgado. Declara por qué no hay nada que mutar (solo declaraciones, cadenas, imports) o qué test de la fase RED cubre el cambio. El reviewer hace la prueba de control (`generar_mutantes` sin exclusión de alcance) y ninguna declaración puede quedarse en `PENDIENTE` al cerrar la feature.

### `services/dedicacion-transfer/interface_adapters/api/app.py` — 3 líneas en alcance, 0 mutantes

#### Declaración (PENDIENTE del implementer)

> Por qué no hay nada que mutar, o qué test lo cubre: PENDIENTE.

