<!-- progress/mutacion_F-079.md -->
# F-079 · Campaña de mutación

Generado por `python -m harness.mutacion --feature F-079 --workers 4` el 2026-12-02 21:22.

## Alcance

Origen del diff: **rama** (`eba4e9190bd90fbcdae897eaebc69462c2f9b228` .. `feature/F-079-orden-por-persona-en-sigrid`).

| Fichero | Líneas en alcance | Mutantes generados |
|---|---|---|
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py` | 101 | 23 |
| `services/dedicacion-transfer/application/pipelines/registro_vinculados.py` | 52 | 4 |
| `services/dedicacion-transfer/application/services/posiciones.py` | 139 | 55 |
| `services/dedicacion-transfer/domain/models/registro_models.py` | 14 | 1 |
| `services/dedicacion-transfer/infrastructure/sigrid/sigrid_write_client.py` | 37 | 8 |
| **Total** | **343** | **91** |

## Totales

| Métrica | Valor |
|---|---|
| Mutantes generados | 91 |
| Mutantes evaluados | 49 |
| Muertos | 40 |
| Supervivientes | 9 (todos medidos: sin mapa no se poda) |
| Timeouts | 0 |
| Indeterminados | 0 |
| Timeouts repasados en serie | 0: ningún mutante agotó el reloj |
| Sin veredicto (base rota) | 0 |
| Tiempo total | 811.7 s |
| SHA de HEAD medido | `f750ea00b8be98b39c21785f55995196b2b70df7` |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-079___d4e9rw/wk_0/services/dedicacion-transfer` | 65.9 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-079___d4e9rw/wk_1/services/dedicacion-transfer` | 66.0 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-079___d4e9rw/wk_2/services/dedicacion-transfer` | 65.8 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-079___d4e9rw/wk_3/services/dedicacion-transfer` | 97.9 |
| Media por mutante evaluado (s) | 16.6 |
| Timeout efectivo por mutante (s) | 196 — derivado de la línea base × 2.0 |
| Suelo configurado (s) | 120 |
| Workers | 4 |
| Un mutante por línea | sí — 91 generados → 49 candidatos, uno por línea |
| Muestreo | no: campaña completa (49 candidatos ≤ tope 100 del nivel `critico`) |
| Selección de tests | desactivada (por defecto): todo con la suite entera, como la 1.9.0 |
| SHA del mapa | n/d |
| Medición del mapa (s) | n/d |
| Tests en la suite | n/d |
| Tamaño medio del subconjunto | n/d |
| Revalidados con la suite entera | n/d |
| Subconjuntos descartados | n/d |
| Podados (sin ejecutar) | n/d |
| Tiempo ahorrado por la poda (s) — derivado: podados × línea base | n/d |
| Media por mutante juzgado con la suite entera (s) | 50.8 (49 mutantes) |

## Cómo se juzgó

- Cada mutante con la **suite entera**, como en la 1.9.0: la selección de tests está apagada por defecto (en la suite del propio arnés costó más de lo que ahorró). Se enciende con `--con-seleccion` en la orden o con `mutacion.seleccion_de_tests: true` en `harness/rigor.local.json`; la orden manda sobre la clave.


## Supervivientes

Cada superviviente es una línea que ningún test comprueba de verdad, o una mutación equivalente. Distinguirlo es trabajo del implementer: ningún análisis puede quedarse sin completar al cerrar la feature.

### 1. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1384` [veracidad]

- Original: `if a.hmoide_destino is not None:`
- Mutado:   `if a.hmoide_destino:`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 2. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1400` [entero]

- Original: `*((int(c.hmoide), int(c.recurso_ide), (2, c.fecha_int, c.synckey),`
- Mutado:   `*((int(c.hmoide), int(c.recurso_ide), (3, c.fecha_int, c.synckey),`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 3. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1505` [entero]

- Original: `a.nombre, int(a.recurso_ide or 0)) for a in pf.acciones},`
- Mutado:   `a.nombre, int(a.recurso_ide or 1)) for a in pf.acciones},`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 4. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1508` [logico]

- Original: `if a.accion == "ya_registrado" and a.hmores_ide},`
- Mutado:   `if a.accion == "ya_registrado" or a.hmores_ide},`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 5. `services/dedicacion-transfer/application/pipelines/registro_vinculados.py:696` [entero]

- Original: `r, clave_persona(None, 0)), r),`
- Mutado:   `r, clave_persona(None, 1)), r),`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 6. `services/dedicacion-transfer/application/services/posiciones.py:35` [booleano]

- Original: `@dataclass(frozen=True)`
- Mutado:   `@dataclass(frozen=False)`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 7. `services/dedicacion-transfer/application/services/posiciones.py:108` [veracidad]

- Original: `if siguiente is None:`
- Mutado:   `if not siguiente:`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 8. `services/dedicacion-transfer/application/services/posiciones.py:134` [veracidad]

- Original: `if nuevas is None:`
- Mutado:   `if not nuevas:`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 9. `services/dedicacion-transfer/domain/models/registro_models.py:276` [booleano]

- Original: `@dataclass(frozen=True)`
- Mutado:   `@dataclass(frozen=False)`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

## No muertos: código de salida

| Fichero:línea | Operador | Veredicto | Código |
|---|---|---|---|
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1384` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1400` | entero | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1505` | entero | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1508` | logico | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_vinculados.py:696` | entero | superviviente | 0 |
| `services/dedicacion-transfer/application/services/posiciones.py:35` | booleano | superviviente | 0 |
| `services/dedicacion-transfer/application/services/posiciones.py:108` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/application/services/posiciones.py:134` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/domain/models/registro_models.py:276` | booleano | superviviente | 0 |

