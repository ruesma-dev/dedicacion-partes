<!-- progress/mutacion_F-046.md -->
# F-046 · Campaña de mutación

Generado por `python -m harness.mutacion --feature F-046 --workers 4` el 2026-11-28 14:03.

## Alcance

Origen del diff: **rama** (`633b90be12a105ea2fe34a323dfca5bf1a9574e6` .. `feature/F-046-permiso-cerrar-periodo`).

| Fichero | Líneas en alcance | Mutantes generados |
|---|---|---|
| `services/dedicacion-api/application/use_cases.py` | 18 | 2 |
| `services/dedicacion-api/config/settings.py` | 7 | 0 — sin mutantes |
| `services/dedicacion-api/domain/errors.py` | 6 | 0 — sin mutantes |
| `services/dedicacion-api/domain/permisos.py` | 35 | 1 |
| `services/dedicacion-api/domain/ports.py` | 4 | 0 — sin mutantes |
| `services/dedicacion-api/infrastructure/db/orm_models.py` | 6 | 1 |
| `services/dedicacion-api/infrastructure/db/repositories.py` | 11 | 1 |
| `services/dedicacion-api/interface_adapters/api/app.py` | 2 | 1 |
| `services/dedicacion-api/interface_adapters/api/routes.py` | 22 | 0 — sin mutantes |
| `services/dedicacion-api/interface_adapters/api/schemas.py` | 3 | 1 |
| **Total** | **114** | **7** |

## Totales

| Métrica | Valor |
|---|---|
| Mutantes generados | 7 |
| Mutantes evaluados | 7 |
| Muertos | 7 |
| Supervivientes | 0 (todos medidos: sin mapa no se poda) |
| Timeouts | 0 |
| Indeterminados | 0 |
| Timeouts repasados en serie | 0: ningún mutante agotó el reloj |
| Sin veredicto (base rota) | 0 |
| Tiempo total | 384.9 s |
| SHA de HEAD medido | `b950d9c21050ef57ebb4279a9f37b5e910670fbf` |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-046_aiy1ejmf/wk_0/services/dedicacion-api` | 133.0 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-046_aiy1ejmf/wk_1/services/dedicacion-api` | 133.1 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-046_aiy1ejmf/wk_2/services/dedicacion-api` | 133.2 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-046_aiy1ejmf/wk_3/services/dedicacion-api` | 132.9 |
| Media por mutante evaluado (s) | 55.0 |
| Timeout efectivo por mutante (s) | 267 — derivado de la línea base × 2.0 |
| Suelo configurado (s) | 120 |
| Workers | 4 |
| Un mutante por línea | sí — 7 generados → 7 candidatos, uno por línea |
| Muestreo | no: campaña completa (7 candidatos ≤ tope 100 del nivel `critico`) |
| Selección de tests | desactivada (por defecto): todo con la suite entera, como la 1.9.0 |
| SHA del mapa | n/d |
| Medición del mapa (s) | n/d |
| Tests en la suite | n/d |
| Tamaño medio del subconjunto | n/d |
| Revalidados con la suite entera | n/d |
| Subconjuntos descartados | n/d |
| Podados (sin ejecutar) | n/d |
| Tiempo ahorrado por la poda (s) — derivado: podados × línea base | n/d |
| Media por mutante juzgado con la suite entera (s) | 61.0 (7 mutantes) |

## Cómo se juzgó

- Cada mutante con la **suite entera**, como en la 1.9.0: la selección de tests está apagada por defecto (en la suite del propio arnés costó más de lo que ahorró). Se enciende con `--con-seleccion` en la orden o con `mutacion.seleccion_de_tests: true` en `harness/rigor.local.json`; la orden manda sobre la clave.


## Supervivientes

Ninguno: cada mutación aplicada la cazó al menos un test.

## Ficheros sin mutantes

Cada uno tiene líneas en alcance y el generador no ha sacado de ellas ni un mutante: la campaña no las ha juzgado. Declara por qué no hay nada que mutar (solo declaraciones, cadenas, imports) o qué test de la fase RED cubre el cambio. El reviewer hace la prueba de control (`generar_mutantes` sin exclusión de alcance) y ninguna declaración puede quedarse en `PENDIENTE` al cerrar la feature.

### `services/dedicacion-api/config/settings.py` — 7 líneas en alcance, 0 mutantes

#### Declaración (implementer, 2026-11-28)

> Solo una declaración: `usuarios_cierre_periodo: str = ""` y su comentario; no hay operador ni rama que mutar. El valor por defecto (vacío = nadie) lo fija `test_f046_r3_ajuste_ausente_es_ninguna_cuenta` y la lectura del entorno `test_f046_r3_ajuste_se_lee_del_entorno` (ambos con RED en T2).

### `services/dedicacion-api/domain/errors.py` — 6 líneas en alcance, 0 mutantes

#### Declaración (implementer, 2026-11-28)

> Solo la clase `SinPermisoPeriodo(ErrorDominio)` y su docstring. Su herencia y su 403 los fija `test_f046_r6_sin_permiso_es_error_de_dominio_403` (RED en T3); el mapeo a 403 lo mató además el mutante 5/7 (`app.py:43`).

### `services/dedicacion-api/domain/ports.py` — 4 líneas en alcance, 0 mutantes

#### Declaración (implementer, 2026-11-28)

> Solo la firma del protocolo `cambiar_estado(..., usuario)` y su docstring: no hay código ejecutable. Que la ruta pasa el usuario al repositorio lo fijan `test_f046_r11_la_ruta_pasa_el_usuario_al_repositorio` y `test_f046_r12_la_ruta_de_reabrir_pasa_el_usuario` (RED en T4), con el doble ya con la firma exacta del original (O4).

### `services/dedicacion-api/interface_adapters/api/routes.py` — 22 líneas en alcance, 0 mutantes

#### Declaración (implementer, 2026-11-28)

> Imports, firmas con `usuario: Usuario`, llamadas y `_autorizados`: el generador no saca mutantes de llamadas ni argumentos. Lo cubren R4-R10 y R16 (RED en T3 y T5) y los mutantes a mano A10 (cuadrante siempre `True`), A11 (lista vacía cae en `local`) y A12 (cerrar comprueba `local` y no el usuario), los tres muertos (abajo).


## Mutantes a mano sobre la autorización (implementer, 2026-11-28)

La herramienta solo saca 7 (todos muertos) para una feature cuyo riesgo es
saltarse el permiso. Como en F-078, 19 mutantes más a mano: cada uno se aplicó,
se corrieron los tests de F-046 de su servicio y se restauró el fichero con
`git checkout --` (el árbol quedó limpio). Guion:
`scratchpad/mutantes_a_mano.py` (texto exacto copiado a `progress/mutantes_a_mano_F-046.md`, O-E1). **19 de 19 muertos.**

| Mutante | Fichero | Resultado |
|---|---|---|
| A1 sin comprobar el permiso (`if False:`) | `use_cases.py` | muerto, 32 failed |
| A2 permiso DESPUÉS de leer el periodo | `use_cases.py` | muerto, 3 failed (R8) |
| A3 `commit` antes del permiso | `use_cases.py` | muerto, 36 failed |
| A4 solo coma como separador | `permisos.py` | muerto, 22 failed |
| A5 la lista sin `clave_usuario` (solo `strip`) | `permisos.py` | muerto, 2 failed |
| A6 el usuario sin `clave_usuario` | `permisos.py` | muerto, 11 failed |
| A7 lista vacía = todos | `permisos.py` | muerto, 23 failed |
| A8 casa por subcadena | `permisos.py` | muerto, 7 failed |
| A9 conserva entradas vacías | `permisos.py` | muerto, 6 failed |
| A10 cuadrante con `puede_cerrar_periodo=True` | `routes.py` | muerto, 10 failed |
| A11 lista vacía cae en `local` | `routes.py` | muerto, 6 failed |
| A12 cerrar comprueba `"local"` y no el usuario | `routes.py` | muerto, 14 failed |
| A13 reabrir no borra `cerrado_por` | `repositories.py` | muerto, 1 failed |
| A14 `cerrado_por` en minúsculas | `repositories.py` | muerto, 1 failed |
| J1 `!== false` en vez de `=== true` | `app.js` | muerto, 5 failed |
| J2 `Boolean(...)` en vez de `=== true` | `app.js` | muerto, 3 failed |
| J3 «Cerrar periodo» sin mirar el permiso | `app.js` | muerto, 2 failed |
| J4 «Reabrir» sin mirar el permiso | `app.js` | muerto, 4 failed |
| J5 `state` nace con permiso | `app.js` | muerto, 1 failed |
