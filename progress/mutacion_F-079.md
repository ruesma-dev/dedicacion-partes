<!-- progress/mutacion_F-079.md -->
# F-079 · Campaña de mutación

Generado por `python -m harness.mutacion --feature F-079 --workers 4` el 2026-12-02 21:41.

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
| Mutantes evaluados | 14 (+ 35 veredictos reutilizados) |
| Muertos | 42 |
| Supervivientes | 7 (todos medidos: sin mapa no se poda) |
| Timeouts | 0 |
| Indeterminados | 0 |
| Timeouts repasados en serie | 0: ningún mutante agotó el reloj |
| Sin veredicto (base rota) | 0 |
| Tiempo total | 354.0 s |
| SHA de HEAD medido | `33936eccd6615b656ed9f625323a1a8048e4c097` |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-079_qpnfu2kj/wk_0/services/dedicacion-transfer` | 64.0 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-079_qpnfu2kj/wk_1/services/dedicacion-transfer` | 63.8 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-079_qpnfu2kj/wk_2/services/dedicacion-transfer` | 64.0 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-079_qpnfu2kj/wk_3/services/dedicacion-transfer` | 63.9 |
| Media por mutante evaluado (s) | 25.3 |
| Timeout efectivo por mutante (s) | 129 — derivado de la línea base × 2.0 |
| Suelo configurado (s) | 120 |
| Workers | 4 |
| Un mutante por línea | sí — 91 generados → 49 candidatos, uno por línea |
| Muestreo | no: campaña completa (49 candidatos ≤ tope 100 del nivel `critico`) |
| Modo | incremental desde `f750ea00b8be98b39c21785f55995196b2b70df7` — 35 reutilizados, 9 reevaluados, 5 de control |
| Selección de tests | desactivada (por defecto): todo con la suite entera, como la 1.9.0 |
| SHA del mapa | n/d |
| Medición del mapa (s) | n/d |
| Tests en la suite | n/d |
| Tamaño medio del subconjunto | n/d |
| Revalidados con la suite entera | n/d |
| Subconjuntos descartados | n/d |
| Podados (sin ejecutar) | n/d |
| Tiempo ahorrado por la poda (s) — derivado: podados × línea base | n/d |
| Media por mutante juzgado con la suite entera (s) | 58.7 (14 mutantes) |

## Cómo se juzgó

- Cada mutante con la **suite entera**, como en la 1.9.0: la selección de tests está apagada por defecto (en la suite del propio arnés costó más de lo que ahorró). Se enciende con `--con-seleccion` en la orden o con `mutacion.seleccion_de_tests: true` en `harness/rigor.local.json`; la orden manda sobre la clave.


## Supervivientes

Cada superviviente es una línea que ningún test comprueba de verdad, o una mutación equivalente. Distinguirlo es trabajo del implementer: ningún análisis puede quedarse sin completar al cerrar la feature.

### 1. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1384` [veracidad]

- Original: `if a.hmoide_destino is not None:`
- Mutado:   `if a.hmoide_destino:`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-02)

> Reproducido EN SERIE el 2026-12-02 (mutante aplicado en el árbol, suite entera del transfer con `pytest -q -x`, restaurado con `git checkout --`): código 0, 2119 passed. Script y salida en `progress/mutantes_a_mano_F-079.md`.
>
> Por qué ningún test lo caza: solo cambia si `hmoide_destino` vale 0. Lo asigna únicamente `rachas.py` l. 432 (`a.hmoide_destino = inicio.hmoide`), el parte de una línea `CI*` leída de Sigrid: `hmores.hmoide` es identidad de Sigrid, siempre > 0, o None si no hay que moverla. Un 0 no puede llegar. Además la línea ya estaba en `dev` (l. 1409): F-079 solo la movió para saber el destino antes de elegir la `pos`.
> Decisión: **mutante equivalente**; sin test (no hay entrada de producción que lo distinga).

### 2. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1400` [entero]

- Original: `*((int(c.hmoide), int(c.recurso_ide), (2, c.fecha_int, c.synckey),`
- Mutado:   `*((int(c.hmoide), int(c.recurso_ide), (3, c.fecha_int, c.synckey),`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-02)

> Reproducido EN SERIE el 2026-12-02 (mutante aplicado en el árbol, suite entera del transfer con `pytest -q -x`, restaurado con `git checkout --`): código 0, 2119 passed. Script y salida en `progress/mutantes_a_mano_F-079.md`.
>
> Por qué ningún test lo caza: la etiqueta del grupo de los cierres solo los ordena respecto a los titulares (0) y a las incidencias (1) de la misma persona. Con 3 siguen siendo el último grupo, y entre ellos se comparan por `(fec, synckey)` igual que antes.
> Decisión: **mutante equivalente** (E3 de la review, que ya lo daba por equivalente).

### 3. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1505` [entero]

- Original: `a.nombre, int(a.recurso_ide or 0)) for a in pf.acciones},`
- Mutado:   `a.nombre, int(a.recurso_ide or 1)) for a in pf.acciones},`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-02)

> Reproducido EN SERIE el 2026-12-02 (mutante aplicado en el árbol, suite entera del transfer con `pytest -q -x`, restaurado con `git checkout --`): código 0, 2119 passed. Script y salida en `progress/mutantes_a_mano_F-079.md`.
>
> Por qué ningún test lo caza: `or 0` solo actúa si `recurso_ide` es None. Esa línea se omite («sin recurso», `test_f079_r3_la_linea_sin_recurso_no_es_una_persona`), y con el titular omitido sus vinculados también (`reglas_vinculados.py` l. 491). Como ningún vinculado suyo se inserta, `_posiciones` nunca consulta su clave en `orden_persona`.
> Decisión: **mutante equivalente** (E6 de la review).

### 4. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1508` [logico]

- Original: `if a.accion == "ya_registrado" and a.hmores_ide},`
- Mutado:   `if a.accion == "ya_registrado" or a.hmores_ide},`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-02)

> Reproducido EN SERIE el 2026-12-02 (mutante aplicado en el árbol, suite entera del transfer con `pytest -q -x`, restaurado con `git checkout --`): código 0, 2119 passed. Script y salida en `progress/mutantes_a_mano_F-079.md`.
>
> Por qué ningún test lo caza: en `pf.acciones`, `hmores_ide` solo se asigna en `registro_pipeline.py` l. 861-862, junto con `accion = "ya_registrado"` y con `hit.ide` (identidad de Sigrid, > 0); los constructores de `AccionLinea` no lo pasan. Así, `accion == "ya_registrado"` ⇔ `hmores_ide` verdadero, y con `and` o con `or` se elige el mismo conjunto.
> Decisión: **mutante equivalente**. Las dos mitades sí las vigilan tests: A7 de la campaña a mano (`if False`) muere en `test_f079_r7_vinculado_de_titular_ya_registrado_por_su_ide`.

### 5. `services/dedicacion-transfer/application/pipelines/registro_vinculados.py:696` [entero]

- Original: `r, clave_persona(None, 0)), r),`
- Mutado:   `r, clave_persona(None, 1)), r),`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-02)

> Reproducido EN SERIE el 2026-12-02 (mutante aplicado en el árbol, suite entera del transfer con `pytest -q -x`, restaurado con `git checkout --`): código 0, 2119 passed. Script y salida en `progress/mutantes_a_mano_F-079.md`.
>
> Por qué ningún test lo caza: el valor por defecto solo se usa para un `registro_id` que no está en `orden_persona`. En el pipeline, `orden_persona` lleva todas las `pf.acciones`, y todo vinculado que se inserta es de un titular de `pf.acciones`. Fuera del pipeline (`EscrituraVinculados` sin `orden_persona`), todos los titulares toman la misma clave por defecto y el orden lo decide `r`: el valor de la constante no cambia el orden relativo.
> Decisión: **mutante equivalente** (E5 de la review).

### 6. `services/dedicacion-transfer/application/services/posiciones.py:108` [veracidad]

- Original: `if siguiente is None:`
- Mutado:   `if not siguiente:`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-02)

> Reproducido EN SERIE el 2026-12-02 (mutante aplicado en el árbol, suite entera del transfer con `pytest -q -x`, restaurado con `git checkout --`): código 0, 2119 passed. Script y salida en `progress/mutantes_a_mano_F-079.md`.
>
> Por qué ningún test lo caza: `siguiente` es el mínimo de las `pos` ocupadas mayores que `ancla`, y `ancla` ya es ≥ 0 en este punto (None y negativas salen antes, l. 105, con B6 y `test_f079_r8_ancla_negativa_va_al_final`). Por tanto `siguiente` es None o ≥ 1, nunca 0, y `is None` y `not` dan lo mismo.
> Decisión: **mutante equivalente**.

### 7. `services/dedicacion-transfer/application/services/posiciones.py:134` [veracidad]

- Original: `if nuevas is None:`
- Mutado:   `if not nuevas:`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-02)

> Reproducido EN SERIE el 2026-12-02 (mutante aplicado en el árbol, suite entera del transfer con `pytest -q -x`, restaurado con `git checkout --`): código 0, 2119 passed. Script y salida en `progress/mutantes_a_mano_F-079.md`.
>
> Por qué ningún test lo caza: `_en_hueco` devuelve None o una lista de `len(pesos)` = `len(b.claves)` elementos, y los bloques sin claves se saltan antes (l. 130; RM6b muere en `test_f079_r1_bloque_vacio_no_mueve_el_final`). Nunca devuelve `[]`.
> Decisión: **mutante equivalente**.

## No muertos: código de salida

| Fichero:línea | Operador | Veredicto | Código |
|---|---|---|---|
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1384` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1400` | entero | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1505` | entero | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1508` | logico | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_vinculados.py:696` | entero | superviviente | 0 |
| `services/dedicacion-transfer/application/services/posiciones.py:108` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/application/services/posiciones.py:134` | veracidad | superviviente | 0 |

