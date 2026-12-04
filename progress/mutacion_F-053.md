<!-- progress/mutacion_F-053.md -->
# F-053 · Campaña de mutación

Generado por `python -m harness.mutacion --feature F-053 --workers 4` el 2026-12-05 00:42.

## Alcance

Origen del diff: **rama** (`7229d404f8b89d1c31fe8f10a8b3c51a6fcb4d85` .. `feature/F-053-delegados-gastos-generales`).

| Fichero | Líneas en alcance | Mutantes generados |
|---|---|---|
| `services/dedicacion-api/application/registro_sigrid.py` | 3 | 2 |
| `services/dedicacion-transfer/application/pipelines/poner_a_cero.py` | 15 | 2 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py` | 389 | 126 |
| `services/dedicacion-transfer/application/pipelines/registro_vinculados.py` | 32 | 10 |
| `services/dedicacion-transfer/application/services/delegacion.py` | 284 | 56 |
| `services/dedicacion-transfer/application/services/lecturas_lote.py` | 75 | 24 |
| `services/dedicacion-transfer/config/settings.py` | 33 | 1 |
| `services/dedicacion-transfer/domain/models/registro_models.py` | 31 | 3 |
| `services/dedicacion-transfer/infrastructure/sigrid/sigrid_write_client.py` | 231 | 34 |
| `services/dedicacion-transfer/interface_adapters/api/app.py` | 3 | 0 — sin mutantes |
| `services/dedicacion-transfer/prueba_escritura_porcentajes.py` | 179 | 55 |
| **Total** | **1275** | **313** |

## Totales

| Métrica | Valor |
|---|---|
| Mutantes generados | 313 |
| Mutantes evaluados | 117 |
| Muertos | 108 |
| Supervivientes | 9 (todos medidos: sin mapa no se poda) |
| Timeouts | 0 |
| Indeterminados | 0 |
| Timeouts repasados en serie | 0: ningún mutante agotó el reloj |
| Sin veredicto (base rota) | 0 |
| Tiempo total | 1143.1 s |
| SHA de HEAD medido | `b36098a8a5409c7e7185fdb3557f0f1a35bf7416` |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_1oizleyw/wk_0/services/dedicacion-api` | 151.3 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_1oizleyw/wk_0/services/dedicacion-transfer` | 69.7 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_1oizleyw/wk_1/services/dedicacion-transfer` | 63.4 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_1oizleyw/wk_2/services/dedicacion-transfer` | 63.7 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_1oizleyw/wk_3/services/dedicacion-transfer` | 63.7 |
| Media por mutante evaluado (s) | 9.8 |
| Timeout efectivo por mutante (s) | 303 — derivado de la línea base × 2.0 |
| Suelo configurado (s) | 120 |
| Workers | 4 |
| Un mutante por línea | sí — 313 generados → 194 candidatos, uno por línea |
| Muestreo | sí — 117 de 194 candidatos, semilla `20261030`, nivel `critico`; tope: 60 % de 194 candidatos, acotado a [100, 300] |
| Selección de tests | desactivada (por defecto): todo con la suite entera, como la 1.9.0 |
| SHA del mapa | n/d |
| Medición del mapa (s) | n/d |
| Tests en la suite | n/d |
| Tamaño medio del subconjunto | n/d |
| Revalidados con la suite entera | n/d |
| Subconjuntos descartados | n/d |
| Podados (sin ejecutar) | n/d |
| Tiempo ahorrado por la poda (s) — derivado: podados × línea base | n/d |
| Media por mutante juzgado con la suite entera (s) | 26.7 (117 mutantes) |

## Cómo se juzgó

- Cada mutante con la **suite entera**, como en la 1.9.0: la selección de tests está apagada por defecto (en la suite del propio arnés costó más de lo que ahorró). Se enciende con `--con-seleccion` en la orden o con `mutacion.seleccion_de_tests: true` en `harness/rigor.local.json`; la orden manda sobre la clave.


## Supervivientes

Cada superviviente es una línea que ningún test comprueba de verdad, o una mutación equivalente. Distinguirlo es trabajo del implementer: ningún análisis puede quedarse sin completar al cerrar la feature.

### 1. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:543` [entero]

- Original: `partes_m1 = {k: sin_partes_de_delegacion(v, aj.marca, ano=k[1])`
- Mutado:   `partes_m1 = {k: sin_partes_de_delegacion(v, aj.marca, ano=k[2])`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 2. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:612` [veracidad]

- Original: `if od is None:`
- Mutado:   `if not od:`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-04)

> Reproducido EN SERIE el 2026-12-04 en una copia de HEAD `4792ae6` (`git archive`; el mutante se aplica con el texto exacto del informe y se restaura), suite entera del transfer: código 0, «2253 passed, 4 skipped». Sigue vivo.
>
> Por qué ningún test lo caza: `od` es `destino_normal` (una `ObraEntrada`) o lo que devuelve `obra_por_codigo` (`ObraEntrada | None`). `ObraEntrada` es un dataclass sin `__bool__` ni `__len__`: siempre es verdadero, así que `not od` equivale a `od is None`. Demostración, desde `services/dedicacion-transfer`: `.venv/Scripts/python.exe -c "from domain.models.registro_models import ObraEntrada; print(bool(ObraEntrada(ide=0)))"` → `True`.
> Decisión: **mutante equivalente**, sin test. Pendiente de la aceptación escrita del humano.

> _Análisis traído de la campaña anterior de esta feature: el mutante volvió a sobrevivir con el mismo operador y el mismo texto. Reléelo si el código de alrededor ha cambiado._
>
> Releído el 2026-12-04: desde `4792ae6` no cambia código de producción (solo tests y `progress/`), y la campaña 4 (`00ae4b6`, completa, suite entera) lo vuelve a medir vivo.

> _Análisis traído de la campaña anterior de esta feature: el mutante volvió a sobrevivir con el mismo operador y el mismo texto. Reléelo si el código de alrededor ha cambiado._

### 3. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:649` [logico]

- Original: `if not v.delegado and clave(v) == clave_p],`
- Mutado:   `if not v.delegado or clave(v) == clave_p],`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 4. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:674` [booleano]

- Original: `del_periodo=[*normales, *pd.del_periodo], delegacion=True)`
- Mutado:   `del_periodo=[*normales, *pd.del_periodo], delegacion=False)`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-04)

> Reproducido EN SERIE el 2026-12-04 en una copia de HEAD `4792ae6` (`git archive`; el mutante se aplica con el texto exacto del informe y se restaura), suite entera del transfer: código 0, «2253 passed, 4 skipped». Sigue vivo.
>
> Por qué ningún test lo caza: ese `ParteDestino` es el **ámbito** de conflictos de un delegado. Solo vive dentro del paso 7, que lee de él `cerrados`, `del_periodo` y `cod`, nunca `delegacion`. `delegacion` se lee únicamente sobre `pf.partes`: `registro_pipeline.py` l. 1634, 1640 y 1836, y `registro_vinculados.py` l. 689, que recibe `pf.partes`. El ámbito no entra en `pf.partes`, que se arma en la l. 1325 con los partes del paso 5 y los de `partes_deleg`. Demostración: `grep -n "\.delegacion\b" application/pipelines/*.py` → solo esas cuatro líneas (más dos imports).
> Decisión: **mutante equivalente** (el `True` solo documenta qué parte es). Si el humano lo prefiere, se puede quitar el argumento. Pendiente de la aceptación escrita del humano.

> _Análisis traído de la campaña anterior de esta feature: el mutante volvió a sobrevivir con el mismo operador y el mismo texto. Reléelo si el código de alrededor ha cambiado._
>
> Releído el 2026-12-04: desde `4792ae6` no cambia código de producción (solo tests y `progress/`), y la campaña 4 (`00ae4b6`, completa, suite entera) lo vuelve a medir vivo.

> _Análisis traído de la campaña anterior de esta feature: el mutante volvió a sobrevivir con el mismo operador y el mismo texto. Reléelo si el código de alrededor ha cambiado._

### 5. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:742` [logico]

- Original: `or (v.cod if v else None) or definida)`
- Mutado:   `and (v.cod if v else None) or definida)`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 6. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1647` [logico]

- Original: `if not (p.existe and p.ide):`
- Mutado:   `if not (p.existe or p.ide):`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-04)

> Reproducido EN SERIE el 2026-12-04 en una copia de HEAD `4792ae6` (`git archive`; el mutante se aplica con el texto exacto del informe y se restaura), suite entera del transfer: código 0, «2253 passed, 4 skipped». Sigue vivo.
>
> Por qué ningún test lo caza: `p.existe and p.ide` y `p.existe or p.ide` solo difieren cuando uno de los dos es verdadero y el otro no, y para el parte de delegación eso no pasa nunca. El `ParteDestino` de delegación nace en `delegacion.parte_de_delegacion` de dos formas:
> - con `existe=False` y sin `ide` (`delegacion.py` l. 220);
> - con `existe=True` e `ide=int(p.ide)`, un `hmo.ide` de Sigrid > 0 (l. 226).
>
> `_crear_parte_delegacion` pone los dos a la vez (l. 711). No hay estado intermedio. Es la misma guarda que la del parte normal (l. 1654).
> Decisión: **mutante equivalente**, sin test. Pendiente de la aceptación escrita del humano.

> _Análisis traído de la campaña anterior de esta feature: el mutante volvió a sobrevivir con el mismo operador y el mismo texto. Reléelo si el código de alrededor ha cambiado._
>
> Releído el 2026-12-04: desde `4792ae6` no cambia código de producción (solo tests y `progress/`), y la campaña 4 (`00ae4b6`, completa, suite entera) lo vuelve a medir vivo.

> _Análisis traído de la campaña anterior de esta feature: el mutante volvió a sobrevivir con el mismo operador y el mismo texto. Reléelo si el código de alrededor ha cambiado._

### 7. `services/dedicacion-transfer/application/services/delegacion.py:91` [booleano]

- Original: `@dataclass(frozen=True)`
- Mutado:   `@dataclass(frozen=False)`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 8. `services/dedicacion-transfer/infrastructure/sigrid/sigrid_write_client.py:568` [veracidad]

- Original: `if self._marca_deleg is not None:`
- Mutado:   `if self._marca_deleg:`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

### 9. `services/dedicacion-transfer/prueba_escritura_porcentajes.py:427` [formato]

- Original: `print(f"Parte {p.ano}/{p.mes:02d}: existe={p.existe} cod={p.cod}"`
- Mutado:   `print(f"Parte {p.ano}/{p.mes:03d}: existe={p.existe} cod={p.cod}"`
- Juicio: MEDIDO

#### Análisis (PENDIENTE del implementer)

> Por qué ningún test lo caza: PENDIENTE.
> Decisión: ¿test nuevo o mutante equivalente justificado?

## No muertos: código de salida

| Fichero:línea | Operador | Veredicto | Código |
|---|---|---|---|
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:543` | entero | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:612` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:649` | logico | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:674` | booleano | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:742` | logico | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1647` | logico | superviviente | 0 |
| `services/dedicacion-transfer/application/services/delegacion.py:91` | booleano | superviviente | 0 |
| `services/dedicacion-transfer/infrastructure/sigrid/sigrid_write_client.py:568` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/prueba_escritura_porcentajes.py:427` | formato | superviviente | 0 |

## Ficheros sin mutantes

Cada uno tiene líneas en alcance y el generador no ha sacado de ellas ni un mutante: la campaña no las ha juzgado. Declara por qué no hay nada que mutar (solo declaraciones, cadenas, imports) o qué test de la fase RED cubre el cambio. El reviewer hace la prueba de control (`generar_mutantes` sin exclusión de alcance) y ninguna declaración puede quedarse en `PENDIENTE` al cerrar la feature.

### `services/dedicacion-transfer/interface_adapters/api/app.py` — 3 líneas en alcance, 0 mutantes

#### Declaración (implementer, 2026-12-04)

> Las tres líneas son un `import`, un comentario y el argumento con nombre `marca_delegacion=marca_de(settings)` del `SigridWriteClient`: ningún operador del generador tiene qué mutar en ellas. El cableado lo cubre `test_f053_r23_build_app_le_da_la_marca_al_cliente` (`test_f053_campana.py`, `906c78f`: solo test, sin código de producción).
>
> Probado a mano en la copia, borrando la línea: 2 failed, `KeyError: 'marca_delegacion'`. Restaurada la línea: 2 passed.

