<!-- progress/mutacion_F-053.md -->
# F-053 · Campaña de mutación

Generado por `python -m harness.mutacion --feature F-053 --workers 4` el 2026-12-04 20:59.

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
| Muertos | 107 |
| Supervivientes | 7 (todos medidos: sin mapa no se poda) |
| Timeouts | 0 |
| Indeterminados | 0 |
| Timeouts repasados en serie | 0: ningún mutante agotó el reloj |
| Sin veredicto (base rota) | 0 |
| Tiempo total | 1096.5 s |
| SHA de HEAD medido | `00ae4b69a1d95aab47d41c336aa3664322508eae` |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_dss84qwi/wk_0/services/dedicacion-api` | 127.3 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_dss84qwi/wk_0/services/dedicacion-transfer` | 62.5 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_dss84qwi/wk_1/services/dedicacion-transfer` | 62.0 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_dss84qwi/wk_2/services/dedicacion-transfer` | 62.4 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_dss84qwi/wk_3/services/dedicacion-transfer` | 70.0 |
| Media por mutante evaluado (s) | 9.6 |
| Timeout efectivo por mutante (s) | 255 — derivado de la línea base × 2.0 |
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
| Media por mutante juzgado con la suite entera (s) | 26.1 (114 mutantes) |

## Cómo se juzgó

- Cada mutante con la **suite entera**, como en la 1.9.0: la selección de tests está apagada por defecto (en la suite del propio arnés costó más de lo que ahorró). Se enciende con `--con-seleccion` en la orden o con `mutacion.seleccion_de_tests: true` en `harness/rigor.local.json`; la orden manda sobre la clave.


## Supervivientes

Cada superviviente es una línea que ningún test comprueba de verdad, o una mutación equivalente. Distinguirlo es trabajo del implementer: ningún análisis puede quedarse sin completar al cerrar la feature.

### 1. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:612` [veracidad]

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

### 2. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:674` [booleano]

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

### 3. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1204` [veracidad]

- Original: `if dentro is None or dentro(ls):`
- Mutado:   `if not dentro or dentro(ls):`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-04)

> Reproducido EN SERIE el 2026-12-04 en una copia de HEAD `4792ae6` (`git archive`; el mutante se aplica con el texto exacto del informe y se restaura), suite entera del transfer: código 0, «2253 passed, 4 skipped». Sigue vivo.
>
> Por qué ningún test lo caza: `dentro` es `None` (partes del periodo) o la función `dentro` de `_ambitos` (parte de delegación). Una función siempre es verdadera, así que `not dentro` equivale a `dentro is None`. Demostración: `.venv/Scripts/python.exe -c "print(bool(lambda ls: False))"` → `True`.
> Decisión: **mutante equivalente**, sin test. Pendiente de la aceptación escrita del humano.

> _Análisis traído de la campaña anterior de esta feature: el mutante volvió a sobrevivir con el mismo operador y el mismo texto. Reléelo si el código de alrededor ha cambiado._
>
> Releído el 2026-12-04: desde `4792ae6` no cambia código de producción (solo tests y `progress/`), y la campaña 4 (`00ae4b6`, completa, suite entera) lo vuelve a medir vivo.

### 4. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1422` [veracidad]

- Original: `if p is None:`
- Mutado:   `if not p:`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-04)

> Reproducido EN SERIE el 2026-12-04 en una copia de HEAD `4792ae6` (`git archive`; el mutante se aplica con el texto exacto del informe y se restaura), suite entera del transfer: código 0, «2253 passed, 4 skipped». Sigue vivo.
>
> Por qué ningún test lo caza: `p` es `r if isinstance(r, Propuesta) else None` (l. 1417). `Propuesta` es un dataclass sin `__bool__` ni `__len__`, así que siempre es verdadero. Demostración: `.venv/Scripts/python.exe -c "from application.services.propuesta_partida import Propuesta; print(bool(Propuesta(0, None, None, '')))"` → `True`.
> Decisión: **mutante equivalente**, sin test. Pendiente de la aceptación escrita del humano.

> _Análisis traído de la campaña anterior de esta feature: el mutante volvió a sobrevivir con el mismo operador y el mismo texto. Reléelo si el código de alrededor ha cambiado._
>
> Releído el 2026-12-04: desde `4792ae6` no cambia código de producción (solo tests y `progress/`), y la campaña 4 (`00ae4b6`, completa, suite entera) lo vuelve a medir vivo.

### 5. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1647` [logico]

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

### 6. `services/dedicacion-transfer/application/pipelines/registro_vinculados.py:684` [logico]

- Original: `if not (p.existe and p.ide):`
- Mutado:   `if not (p.existe or p.ide):`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-04)

> Reproducido EN SERIE el 2026-12-04 en una copia de HEAD `4792ae6` (`git archive`; el mutante se aplica con el texto exacto del informe y se restaura), suite entera del transfer: código 0, «2253 passed, 4 skipped». Sigue vivo.
>
> Por qué ningún test lo caza: es el mismo invariante que el n.º 5 (`registro_pipeline.py:1647`, `existe` ⇔ `ide`), sobre el parte de delegación que sale de `pf.partes`. Es la misma guarda que la del parte normal de la l. 691.
> Decisión: **mutante equivalente**, sin test. Pendiente de la aceptación escrita del humano.

> _Análisis traído de la campaña anterior de esta feature: el mutante volvió a sobrevivir con el mismo operador y el mismo texto. Reléelo si el código de alrededor ha cambiado._
>
> Releído el 2026-12-04: desde `4792ae6` no cambia código de producción (solo tests y `progress/`), y la campaña 4 (`00ae4b6`, completa, suite entera) lo vuelve a medir vivo.

### 7. `services/dedicacion-transfer/application/services/delegacion.py:164` [veracidad]

- Original: `return a.marca if a is not None else None`
- Mutado:   `return a.marca if a else None`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-04)

> Reproducido EN SERIE el 2026-12-04 en una copia de HEAD `4792ae6` (`git archive`; el mutante se aplica con el texto exacto del informe y se restaura), suite entera del transfer: código 0, «2253 passed, 4 skipped». Sigue vivo.
>
> Por qué ningún test lo caza: `a` es `ajustes_de(settings)` (`AjustesDelegacion | None`). `AjustesDelegacion` es un dataclass sin `__bool__` ni `__len__`, así que siempre es verdadero, aunque sus campos estén vacíos. Demostración: `.venv/Scripts/python.exe -c "from application.services.delegacion import AjustesDelegacion as A; print(bool(A(frozenset(), '', '', '', (), '')))"` → `True`.
> Decisión: **mutante equivalente**, sin test. Pendiente de la aceptación escrita del humano.

> _Análisis traído de la campaña anterior de esta feature: el mutante volvió a sobrevivir con el mismo operador y el mismo texto. Reléelo si el código de alrededor ha cambiado._
>
> Releído el 2026-12-04: desde `4792ae6` no cambia código de producción (solo tests y `progress/`), y la campaña 4 (`00ae4b6`, completa, suite entera) lo vuelve a medir vivo.

## Historia de la campaña (T17, implementer)

1. **`58c0420`**: campaña completa.
   - 4 workers, 1262,6 s.
   - 115 evaluados, 92 muertos, **23 supervivientes**.
   - 12 se matan con `test_f053_campana.py` (`35bfb4a`). Cada uno se comprobó reaplicando el mutante en una copia: con el test nuevo, muere.
   - El 18 (`ensure_ascii=False` sobre filas solo numéricas) desaparece porque el argumento no hacía nada y se quitó.
   - Los 10 restantes eran equivalentes: los 8 de arriba, más `prueba_escritura_porcentajes.py` (`obra is None`) y el `delegado` por defecto de `AccionLinea`, que la muestra de después ya no saca.
2. **`177a111`**: campaña completa otra vez, porque cambió el script.
   - 4 workers, 1180,1 s.
   - 114 evaluados, 105 muertos, **9 supervivientes**: los 8 de arriba y `prueba_escritura_porcentajes.py:243` (`"es_postventa": False` → `True`).
   - Ese último lo mata `test_f053_t15_la_propuesta_del_script_es_de_obra` (`4792ae6`).
3. **`4792ae6`**: campaña incremental.
   - 4 workers, 359,1 s.
   - 20 evaluados (9 supervivientes y 11 de control) más 94 reutilizados: 106 muertos, 8 supervivientes.
   - La review de evidencias (`progress/review_evidencias_F-053.md`) demostró que **el n.º 3 (`registro_pipeline.py:879`, `{"ide": 0}` → `{"ide": 1}`) no era equivalente**. Se lee de la acción omitida tras resolver su destino, y `coberturas_de`/`cubierta` (F-054 D19) lo usan.
   - Lo mata `test_f053_r15_postventa_sin_definida_omitida_cubre_sus_partidas` (`00ae4b6`). En la copia, con el mutante, salen 1 failed (`('omitir', 'postventa', 1) == (…, 0)`). Con esa primera aserción relajada, falla `cubierta` (`assert False`): el efecto D19 también se ve.
4. **`00ae4b6`**: esta campaña, completa. La herramienta no hizo la incremental porque `292b7a2` (O-c) borra líneas de un test.
   - 4 workers, 1096,5 s; base del transfer de 62 a 70 s, api 127,3 s.
   - 114 evaluados: **107 muertos, 7 supervivientes**, 0 timeouts. El n.º 3 de antes sale muerto.
   - Los 7 son los equivalentes razonados arriba, **pendientes de la aceptación escrita del humano**.

## RM7: mutantes a mano (copia de HEAD, suite entera del transfer)

Cada mutante se aplica con el texto exacto y se restaura. La base, antes y después, es 0 failed.

| Mutante | Cambio | Resultado |
|---|---|---|
| (a) alta del parte de delegación tras las líneas | `ejecutar`: el bucle de las delegadas deja de crear el parte (`continue`) y lo crea al final, después de `res.escritas.append(...)` | ROJO, 7 failed (`r5_r7_el_ejecutar_crea_el_parte_antes_de_las_lineas`, `r6_si_otro_lo_crea…`, `r6_un_reintento…`, `campana::r6_el_log…`, …) |
| (b1) `elegir_parte` sin filtrar en `parte_normal` | `_leer_periodo`: `return sin_partes_de_delegacion(leidos, aj.marca), motivo` → `return leidos, motivo` | ROJO, 2 failed (`pipeline::r22_con_mensual_va_al_mensual_y_no_al_de_delegacion`, `campana::r22_la_relectura_del_alta_normal…`) |
| (b2) sin filtrar en `_crear_parte` | `leido = self._parte_del_periodo(d, p.ano, p.mes)` → `elegir_parte(p.ano, p.mes, self._cli.partes_del_periodo(...), est_registro=...)` | ROJO, 1 failed (`campana::r22_la_relectura_del_alta_normal…`). En la primera pasada salió VERDE: el test se escribió por eso (`177a111`). |
| (b3) sin filtrar en `_cierres_racha` | `if aj is not None:` → `if aj is not None and False:` | ROJO, 1 failed (`r22_el_cierre_de_racha…`) |
| (c) R8 sin la omisión tras buscar parte y cuenta | `_omitir_sin_cuenta(a, r)` → `a.accion, a.motivo = "omitir", r` | ROJO, 1 failed (`r8_cerrado_se_omite_nombrandolo_sin_alta`) |
| (d) vinculado del delegado al parte de su obra | `registro_vinculados._insertar`: `if av.delegado:` → `if av.delegado and False:` | ROJO, 2 failed (`r17_el_vinculado_va_con_su_titular`, `r17_vinculado_del_delegado_crea_el_parte_si_falta`) |
| (e) R8 del vinculado (B1) sin omitir | paso 5, vinculado de un delegado con año con motivo: se quita `_omitir_sin_cuenta(v, r)` (queda `v.linea_cero = None`) | ROJO, 1 failed (`r8_titular_ya_registrado_vinculado_nuevo_y_parte_cerrado`); base 2256 passed antes y después |

## No muertos: código de salida

| Fichero:línea | Operador | Veredicto | Código |
|---|---|---|---|
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:612` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:674` | booleano | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1204` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1422` | veracidad | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1647` | logico | superviviente | 0 |
| `services/dedicacion-transfer/application/pipelines/registro_vinculados.py:684` | logico | superviviente | 0 |
| `services/dedicacion-transfer/application/services/delegacion.py:164` | veracidad | superviviente | 0 |

## Ficheros sin mutantes

Cada uno tiene líneas en alcance y el generador no ha sacado de ellas ni un mutante: la campaña no las ha juzgado. Declara por qué no hay nada que mutar (solo declaraciones, cadenas, imports) o qué test de la fase RED cubre el cambio. El reviewer hace la prueba de control (`generar_mutantes` sin exclusión de alcance) y ninguna declaración puede quedarse en `PENDIENTE` al cerrar la feature.

### `services/dedicacion-transfer/interface_adapters/api/app.py` — 3 líneas en alcance, 0 mutantes

#### Declaración (implementer, 2026-12-04)

> Las tres líneas son un `import`, un comentario y el argumento con nombre `marca_delegacion=marca_de(settings)` del `SigridWriteClient`: ningún operador del generador tiene qué mutar en ellas. El cableado lo cubre `test_f053_r23_build_app_le_da_la_marca_al_cliente` (`test_f053_campana.py`, `906c78f`: solo test, sin código de producción).
>
> Probado a mano en la copia, borrando la línea: 2 failed, `KeyError: 'marca_delegacion'`. Restaurada la línea: 2 passed.

