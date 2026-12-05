<!-- progress/mutacion_F-053.md -->
# F-053 · Campaña de mutación

Generado por `python -m harness.mutacion --feature F-053 --workers 4` el 2026-12-05 01:08.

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
| Muertos | 113 |
| Supervivientes | 4 (todos medidos: sin mapa no se poda) |
| Timeouts | 0 |
| Indeterminados | 0 |
| Timeouts repasados en serie | 0: ningún mutante agotó el reloj |
| Sin veredicto (base rota) | 0 |
| Tiempo total | 1021.0 s |
| SHA de HEAD medido | `57f9c56a09fa141839ab1e456f938137bf34b005` |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_fjleum8z/wk_0/services/dedicacion-api` | 110.2 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_fjleum8z/wk_0/services/dedicacion-transfer` | 58.1 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_fjleum8z/wk_1/services/dedicacion-transfer` | 47.8 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_fjleum8z/wk_2/services/dedicacion-transfer` | 48.0 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-053_fjleum8z/wk_3/services/dedicacion-transfer` | 48.0 |
| Media por mutante evaluado (s) | 8.7 |
| Timeout efectivo por mutante (s) | 221 — derivado de la línea base × 2.0 |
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
| Media por mutante juzgado con la suite entera (s) | 24.3 (117 mutantes) |

## Cómo se juzgó

- Cada mutante con la **suite entera**, como en la 1.9.0: la selección de tests está apagada por defecto (en la suite del propio arnés costó más de lo que ahorró). Se enciende con `--con-seleccion` en la orden o con `mutacion.seleccion_de_tests: true` en `harness/rigor.local.json`; la orden manda sobre la clave.


## Supervivientes

Cada superviviente es una línea que ningún test comprueba de verdad, o una mutación equivalente. Distinguirlo es trabajo del implementer: ningún análisis puede quedarse sin completar al cerrar la feature.

### 1. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:612` [veracidad]

- Original: `if od is None:`
- Mutado:   `if not od:`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-05)

> Reproducido EN SERIE el 2026-12-05 en una copia de `b36098a` (`git archive`; la producción es la del SHA medido, `57f9c56`, que solo añade tests), con `test_f053_campana.py` de `fb56b73`: el mutante se aplica con el texto exacto del informe y se restaura; suite entera del transfer, código 0, «2273 passed, 4 skipped». Sigue vivo.
>
> Caminos del valor mutado: `od` solo se lee en esa guarda y, si no es `None`, en `od.ide`, `od.codigo` y como `obra_delegacion` del preflight. Viene de `destino_normal` (una `ObraEntrada`, en pruebas) o de `obra_por_codigo` (`ObraEntrada | None`). `ObraEntrada` es un dataclass sin `__bool__` ni `__len__`, así que siempre es verdadero y `not od` equivale a `od is None` en los dos orígenes. Demostración, desde `services/dedicacion-transfer`: `.venv/Scripts/python.exe -c "from domain.models.registro_models import ObraEntrada; print(bool(ObraEntrada(ide=0)))"` → `True`.
> Decisión: **mutante equivalente**, sin test. Pendiente de la aceptación escrita del humano.

### 2. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:674` [booleano]

- Original: `del_periodo=[*normales, *pd.del_periodo], delegacion=True)`
- Mutado:   `del_periodo=[*normales, *pd.del_periodo], delegacion=False)`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-05)

> Reproducido EN SERIE el 2026-12-05 en una copia de `b36098a` (`git archive`; la producción es la del SHA medido, `57f9c56`, que solo añade tests), con `test_f053_campana.py` de `fb56b73`: el mutante se aplica con el texto exacto del informe y se restaura; suite entera del transfer, código 0, «2273 passed, 4 skipped». Sigue vivo.
>
> Caminos del valor mutado: ese `ParteDestino` es el **ámbito** de conflictos de un delegado. `_ambitos` lo devuelve al paso 7, que es su único consumidor. El paso 7 (`registro_pipeline.py` l. 1194-1310 y `registro_vinculados.conflictos_del_parte`) lee de él solo `ano`, `mes`, `cod`, `cerrados` y `del_periodo`; nunca `delegacion`. No sale a ninguna acción, ni omitida ni escrita: las acciones y los conflictos copian `ano`/`mes`/`cod`, no el objeto.
>
> `delegacion` se lee solo sobre `pf.partes` (l. 1634, 1640 y 1836, y `registro_vinculados.py` l. 689) y en el volcado del script, también sobre `pf.partes`. El ámbito no entra en `pf.partes`: l. 1325 la arma con los partes del paso 5 y los de `partes_deleg`.
>
> Demostración: `grep -rn "\.delegacion\b" application infrastructure interface_adapters prueba_escritura_porcentajes.py` → solo esas líneas.
> Decisión: **mutante equivalente**: el `True` solo documenta qué parte es. Si el humano lo prefiere, se quita el argumento. Pendiente de la aceptación escrita del humano.

### 3. `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1647` [logico]

- Original: `if not (p.existe and p.ide):`
- Mutado:   `if not (p.existe or p.ide):`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-05)

> Reproducido EN SERIE el 2026-12-05 en una copia de `b36098a` (`git archive`; la producción es la del SHA medido, `57f9c56`, que solo añade tests), con `test_f053_campana.py` de `fb56b73`: el mutante se aplica con el texto exacto del informe y se restaura; suite entera del transfer, código 0, «2273 passed, 4 skipped». Sigue vivo.
>
> Caminos del valor mutado: la guarda está en el paso 9 de `ejecutar`. Solo la recorren las acciones que se insertan (`a_insertar` y las incidencias sin `hmoide_destino`), nunca una omitida. `p` sale de `pf.partes` con `delegacion=True`.
>
> `p.existe and p.ide` y `p.existe or p.ide` solo difieren cuando uno es verdadero y el otro no. Todo `ParteDestino` con `delegacion=True` de `pf.partes` nace en `delegacion.parte_de_delegacion` de dos formas:
> - con `existe=False` y sin `ide` (`delegacion.py` l. 231);
> - con `existe=True` e `ide=int(p.ide)`, un `hmo.ide` de Sigrid > 0 (l. 238-239).
>
> D2 bis no cambia eso: solo cambia qué partes cuentan. El ámbito de la l. 674 no está en `pf.partes`, y `_crear_parte_delegacion` pone `existe` e `ide` a la vez (l. 711). No hay estado intermedio. Es la misma guarda que la del parte normal (l. 1654).
> Decisión: **mutante equivalente**, sin test. Pendiente de la aceptación escrita del humano.

### 4. `services/dedicacion-transfer/infrastructure/sigrid/sigrid_write_client.py:568` [veracidad]

- Original: `if self._marca_deleg is not None:`
- Mutado:   `if self._marca_deleg:`
- Juicio: MEDIDO

#### Análisis (implementer, 2026-12-05)

> Reproducido EN SERIE el 2026-12-05 en una copia de `b36098a` (`git archive`; la producción es la del SHA medido, `57f9c56`, que solo añade tests), con `test_f053_campana.py` de `fb56b73`: el mutante se aplica con el texto exacto del informe y se restaura; suite entera del transfer, código 0, «2273 passed, 4 skipped». Sigue vivo.
>
> Caminos del valor mutado: `self._marca_deleg` se asigna en UN solo sitio, el constructor (l. 224): `(marca_delegacion or "").strip() or None`. Así que es `None` o un texto no vacío, y `is not None` equivale a la verdad del texto. Lo leen esta guarda, la de `lineas_por_synckey_del_periodo` (l. 672) y `_params_deleg`.
>
> Quién lo produce: `app.py` y el script lo construyen con `marca_de(settings)`, que vale `None` con F-053 apagada o `AjustesDelegacion.marca`. Esa marca no puede estar vacía, porque `config_incompleta` no deja arrancar con tipos y sin marca, y además el constructor la normaliza.
>
> Demostración: `grep -rn "_marca_deleg\s*=" --include=*.py infrastructure application interface_adapters` → solo la l. 224.
> Decisión: **mutante equivalente**, sin test. Pendiente de la aceptación escrita del humano.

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
4. **`00ae4b6`**: campaña completa. La herramienta no hizo la incremental porque `292b7a2` (O-c) borra líneas de un test.
   - 4 workers, 1096,5 s; base del transfer de 62 a 70 s, api 127,3 s.
   - 114 evaluados: **107 muertos, 7 supervivientes**, 0 timeouts. El n.º 3 de antes sale muerto.
   - 7 equivalentes (los de la review de evidencias), pendientes de la aceptación escrita del humano.

5. **`b36098a`**: campaña completa, tras D2 bis (2026-12-05).
   - 4 workers, 1143,1 s.
   - 313 generados, 194 candidatos y 117 en la muestra, que cambia con las líneas nuevas: **108 muertos, 9 supervivientes**.
   - Cinco se matan con `fb56b73`, cada uno comprobado en una copia:
     - `registro_pipeline.py:543` (`ano=k[1]` → `k[2]`);
     - `:649` (`and` → `or` en los vinculados del ámbito normal);
     - `:742` (`or` → `and` en el `cod` de la partida);
     - `delegacion.py:91` (`frozen`);
     - `prueba_escritura_porcentajes.py:427` (`:02d`).
   - Los otros cuatro son los de arriba.
6. **`57f9c56`**: esta campaña, completa, porque `fb56b73` cambia líneas de un test.
   - 4 workers, 1021,0 s; base del transfer de 48 a 58 s, api 110,2 s; timeout 221 s.
   - **113 muertos, 4 supervivientes**, 0 timeouts.
   - Los 4 son equivalentes; para cada uno se recorren todos los caminos del valor mutado. **Pendientes de la aceptación escrita del humano.**
   - Los de la campaña 4 que no salen en esta muestra (`:1204`, `:1422`, `registro_vinculados.py:684`, `delegacion.py:164`) siguen razonados en `a7b606a:progress/mutacion_F-053.md`.

## RM7: mutantes a mano (copia de HEAD, suite entera del transfer)

Cada mutante se aplica con el texto exacto y se restaura. La base, antes y después, es 0 failed.

**Repetidos el 2026-12-05 sobre el código final.** Copia de `b36098a` con los tests de `fb56b73`; base de 2273 passed y 4 skipped, antes y después. Los siete salen ROJO, con los fallos de la tabla salvo:
- (a): 8 failed, `d2bis::…alta_tras_la_lectura…` incluido.
- (b3): 2 failed, también `campana::d2bis_el_cierre_de_racha_no_cae_en_el_renombrado`.

El (b1) ahora parte de `return sin_partes_de_delegacion(leidos, aj.marca, ano=ano), motivo`.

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
| `services/dedicacion-transfer/application/pipelines/registro_pipeline.py:1647` | logico | superviviente | 0 |
| `services/dedicacion-transfer/infrastructure/sigrid/sigrid_write_client.py:568` | veracidad | superviviente | 0 |

## Ficheros sin mutantes

Cada uno tiene líneas en alcance y el generador no ha sacado de ellas ni un mutante: la campaña no las ha juzgado. Declara por qué no hay nada que mutar (solo declaraciones, cadenas, imports) o qué test de la fase RED cubre el cambio. El reviewer hace la prueba de control (`generar_mutantes` sin exclusión de alcance) y ninguna declaración puede quedarse en `PENDIENTE` al cerrar la feature.

### `services/dedicacion-transfer/interface_adapters/api/app.py` — 3 líneas en alcance, 0 mutantes

#### Declaración (implementer, 2026-12-04)

> Las tres líneas son un `import`, un comentario y el argumento con nombre `marca_delegacion=marca_de(settings)` del `SigridWriteClient`: ningún operador del generador tiene qué mutar en ellas. El cableado lo cubre `test_f053_r23_build_app_le_da_la_marca_al_cliente` (`test_f053_campana.py`, `906c78f`: solo test, sin código de producción).
>
> Probado a mano en la copia, borrando la línea: 2 failed, `KeyError: 'marca_delegacion'`. Restaurada la línea: 2 passed.

