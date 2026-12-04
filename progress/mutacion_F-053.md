<!-- progress/mutacion_F-053.md -->
# F-053 · Campaña de mutación

Generado por `python -m harness.mutacion --feature F-053 --workers 4` el 2026-12-04 18:49.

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
| `services/dedicacion-transfer/prueba_escritura_porcentajes.py` | 174 | 56 |
| **Total** | **1242** | **308** |

## Totales

| Métrica | Valor |
|---|---|
| Mutantes generados | 308 |
| Mutantes evaluados | 115 |
| Muertos | 92 |
| Supervivientes | 23 (todos medidos: sin mapa no se poda) |
| Timeouts | 0 |
| Indeterminados | 0 |
| Timeouts repasados en serie | 0: ningún mutante agotó el reloj |
| Sin veredicto (base rota) | 0 |
| Tiempo total | 1262.6 s |
| SHA de HEAD medido | `58c04207c30aa06af4d2d1aef70468ad20365cc0` |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_fdcpihvw/wk_0/services/dedicacion-api` | 134.9 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_fdcpihvw/wk_0/services/dedicacion-transfer` | 59.2 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_fdcpihvw/wk_1/services/dedicacion-transfer` | 61.5 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_fdcpihvw/wk_2/services/dedicacion-transfer` | 61.6 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_fdcpihvw/wk_3/services/dedicacion-transfer` | 62.2 |
| Media por mutante evaluado (s) | 11.0 |
| Timeout efectivo por mutante (s) | 270 — derivado de la línea base × 2.0 |
| Suelo configurado (s) | 120 |
| Workers | 4 |
| Un mutante por línea | sí — 308 generados → 191 candidatos, uno por línea |
| Muestreo | sí — 115 de 191 candidatos, semilla `20261030`, nivel `critico`; tope: 60 % de 191 candidatos, acotado a [100, 300] |
| Selección de tests | desactivada (por defecto): todo con la suite entera, como la 1.9.0 |
| SHA del mapa | n/d |
| Medición del mapa (s) | n/d |
| Tests en la suite | n/d |
| Tamaño medio del subconjunto | n/d |
| Revalidados con la suite entera | n/d |
| Subconjuntos descartados | n/d |
| Podados (sin ejecutar) | n/d |
| Tiempo ahorrado por la poda (s) — derivado: podados × línea base | n/d |
| Media por mutante juzgado con la suite entera (s) | 29.9 (115 mutantes) |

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

### 3. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:677` [logico]

- Original: `[a for a in pendientes if a.delegado and clave(a) == clave_p],`
- Mutado:   `[a for a in pendientes if a.delegado or clave(a) == clave_p],`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 4. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:679` [logico]

- Original: `if v.delegado and clave(v) == clave_p],`
- Mutado:   `if v.delegado or clave(v) == clave_p],`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 5. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:716` [ternario]

- Original: `"%s", "creado" if p.creado else "de otro, se usa", p.cod,`
- Mutado:   `"%s", "creado" if not p.creado else "de otro, se usa", p.cod,`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 6. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:754` [logico]

- Original: `a.partida_metodo = linea.propuesta_metodo or "delegacion"`
- Mutado:   `a.partida_metodo = linea.propuesta_metodo and "delegacion"`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 7. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:879` [entero]

- Original: `partida, motivo = {"ide": 0, "cod": None}, None`
- Mutado:   `partida, motivo = {"ide": 1, "cod": None}, None`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 8. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1204` [veracidad]

- Original: `if dentro is None or dentro(ls):`
- Mutado:   `if not dentro or dentro(ls):`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 9. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1418` [ternario]

- Original: `de = nodos_pv if l["es_postventa"] else nodos`
- Mutado:   `de = nodos_pv if not l["es_postventa"] else nodos`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 10. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1422` [veracidad]

- Original: `if p is None:`
- Mutado:   `if not p:`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 11. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1647` [logico]

- Original: `if not (p.existe and p.ide):`
- Mutado:   `if not (p.existe or p.ide):`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 12. `services/dedicacion-transfer/application/pipelines/registro_vinculados.py:298` [not]

- Original: `if not titular.paride:`
- Mutado:   `if titular.paride:`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 13. `services/dedicacion-transfer/application/pipelines/registro_vinculados.py:684` [logico]

- Original: `if not (p.existe and p.ide):`
- Mutado:   `if not (p.existe or p.ide):`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 14. `services/dedicacion-transfer/application/services/delegacion.py:164` [veracidad]

- Original: `return a.marca if a is not None else None`
- Mutado:   `return a.marca if a else None`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 15. `services/dedicacion-transfer/domain/models/registro_models.py:373` [booleano]

- Original: `delegado: bool = False`
- Mutado:   `delegado: bool = True`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 16. `services/dedicacion-transfer/infrastructure/sigrid/sigrid_write_client.py:1170` [entero]

- Original: `cenide = int(getattr(obra, "cenide", 0) or 0)`
- Mutado:   `cenide = int(getattr(obra, "cenide", 0) or 1)`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 17. `services/dedicacion-transfer/prueba_escritura_porcentajes.py:274` [veracidad]

- Original: `if obra is None:`
- Mutado:   `if not obra:`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 18. `services/dedicacion-transfer/prueba_escritura_porcentajes.py:305` [booleano]

- Original: `print("  ", json.dumps(_no_vacio(f), ensure_ascii=False,`
- Mutado:   `print("  ", json.dumps(_no_vacio(f), ensure_ascii=True,`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 19. `services/dedicacion-transfer/prueba_escritura_porcentajes.py:316` [entero]

- Original: `f"en {ano}, en cualquier parte: {n[0]['n'] if n else 0}")`
- Mutado:   `f"en {ano}, en cualquier parte: {n[0]['n'] if n else 1}")`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 20. `services/dedicacion-transfer/prueba_escritura_porcentajes.py:424` [ternario]

- Original: `if p.delegacion else ""))`
- Mutado:   `if not p.delegacion else ""))`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 21. `services/dedicacion-transfer/prueba_escritura_porcentajes.py:787` [entero]

- Original: `pipeline, args.obra[0], args.recurso,`
- Mutado:   `pipeline, args.obra[1], args.recurso,`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 22. `services/dedicacion-transfer/prueba_escritura_porcentajes.py:792` [aritmetico]

- Original: `args.registro + n for n in range(len(args.recurso))]`
- Mutado:   `args.registro - n for n in range(len(args.recurso))]`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 23. `services/dedicacion-transfer/prueba_escritura_porcentajes.py:793` [ternario]

- Original: `if por_recurso else None)`
- Mutado:   `if not por_recurso else None)`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

## No muertos: código de salida

| Fichero:línea | Operador | Veredicto | Código |
|---|---|---|---|
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:612` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:674` | booleano | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:677` | logico | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:679` | logico | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:716` | ternario | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:754` | logico | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:879` | entero | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1204` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1418` | ternario | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1422` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1647` | logico | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_vinculados.py:298` | not | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_vinculados.py:684` | logico | superviviente | 0 |
| `services/dedicacion-transfer/application/services/delegacion.py:164` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/domain/models/registro_models.py:373` | booleano | superviviente | 0 |
| `services/dedicacion-transfer/infrastructure/sigrid/sigrid_write_client.py:1170` | entero | superviviente | 0 |
| `services/dedicacion-transfer/prueba_escritura_porcentajes.py:274` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/prueba_escritura_porcentajes.py:305` | booleano | superviviente | 0 |
| `services/dedicacion-transfer/prueba_escritura_porcentajes.py:316` | entero | superviviente | 0 |
| `services/dedicacion-transfer/prueba_escritura_porcentajes.py:424` | ternario | superviviente | 0 |
| `services/dedicacion-transfer/prueba_escritura_porcentajes.py:787` | entero | superviviente | 0 |
| `services/dedicacion-transfer/prueba_escritura_porcentajes.py:792` | aritmetico | superviviente | 0 |
| `services/dedicacion-transfer/prueba_escritura_porcentajes.py:793` | ternario | superviviente | 0 |

## Ficheros sin mutantes

Cada uno tiene líneas en alcance y el generador no ha sacado de ellas ni un mutante: la campaña no las ha juzgado. Declara por qué no hay nada que mutar (solo declaraciones, cadenas, imports) o qué test de la fase RED cubre el cambio. El reviewer hace la prueba de control (`generar_mutantes` sin exclusión de alcance) y ninguna declaración puede quedarse en `PENDIENTE` al cerrar la feature.

### `services/dedicacion-transfer/interface_adapters/api/app.py` — 3 líneas en alcance, 0 mutantes

#### Declaración (PENDIENTE del implementer)

> Por qué no hay nada que mutar, o qué test lo cubre: PENDIENTE.

