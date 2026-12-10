<!-- progress/mutacion_F-088.md -->
# F-088 · Campaña de mutación

Generado por `python -m harness.mutacion --feature F-088 --workers 4` el 2026-12-10 20:50.

## Alcance

Origen del diff: **rama** (`8974e7c390da940080649a186910fa9027b3d6c0` .. `feature/F-088-incidencias-registro-excel`).

| Fichero | Líneas en alcance | Mutantes generados |
|---|---|---|
| `services/dedicacion-api/application/envio_registro.py` | 628 | 162 |
| `services/dedicacion-api/domain/errors.py` | 6 | 0 — sin mutantes |
| `services/dedicacion-api/infrastructure/excel/envio_registro.py` | 97 | 49 |
| `services/dedicacion-api/interface_adapters/api/app.py` | 2 | 1 |
| `services/dedicacion-api/interface_adapters/api/deps.py` | 5 | 0 — sin mutantes |
| `services/dedicacion-api/interface_adapters/api/routes.py` | 40 | 0 — sin mutantes |
| **Total** | **778** | **212** |

## Totales

| Métrica | Valor |
|---|---|
| Mutantes generados | 212 |
| Mutantes evaluados | 20 |
| Muertos | 17 |
| Supervivientes | 3 (todos medidos: sin mapa no se poda) |
| Timeouts | 0 |
| Indeterminados | 0 |
| Timeouts repasados en serie | 0: ningún mutante agotó el reloj |
| Sin veredicto (base rota) | 0 |
| Tiempo total | 1764.9 s |
| SHA de HEAD medido | `793ef59d7d496796b1b66f406f7ca24fd5b56d50` |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-088_1o4m2qxi/wk_0/services/dedicacion-api` | 256.1 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-088_1o4m2qxi/wk_1/services/dedicacion-api` | 257.2 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-088_1o4m2qxi/wk_2/services/dedicacion-api` | 257.3 |
| Línea base (s) — `C:/Users/pgris/AppData/Local/Temp/mutacion_F-088_1o4m2qxi/wk_3/services/dedicacion-api` | 256.7 |
| Media por mutante evaluado (s) | 88.2 |
| Timeout efectivo por mutante (s) | 515 — derivado de la línea base × 2.0 |
| Suelo configurado (s) | 120 |
| Workers | 4 |
| Un mutante por línea | sí — 212 generados → 124 candidatos, uno por línea |
| Muestreo | sí — 20 de 124 candidatos, semilla `20260820`, nivel `estandar`; tope: tope fijo del nivel `estandar` |
| Selección de tests | desactivada (por defecto): todo con la suite entera, como la 1.9.0 |
| SHA del mapa | n/d |
| Medición del mapa (s) | n/d |
| Tests en la suite | n/d |
| Tamaño medio del subconjunto | n/d |
| Revalidados con la suite entera | n/d |
| Subconjuntos descartados | n/d |
| Podados (sin ejecutar) | n/d |
| Tiempo ahorrado por la poda (s) — derivado: podados × línea base | n/d |
| Media por mutante juzgado con la suite entera (s) | 232.7 (20 mutantes) |

## Cómo se juzgó

- Cada mutante con la **suite entera**, como en la 1.9.0: la selección de tests está apagada por defecto (en la suite del propio arnés costó más de lo que ahorró). Se enciende con `--con-seleccion` en la orden o con `mutacion.seleccion_de_tests: true` en `harness/rigor.local.json`; la orden manda sobre la clave.


## Supervivientes

Cada superviviente es una línea que ningún test comprueba de verdad, o una mutación equivalente. Distinguirlo es trabajo del implementer: ningún análisis puede quedarse sin completar al cerrar la feature.

### 1. `services/dedicacion-api/application/envio_registro.py:128` [veracidad]

- Original: `if pf is None:`
- Mutado:   `if not pf:`
- Juicio: MEDIDO

#### Análisis del implementer

> Por qué ningún test lo caza: los cuerpos de R10 probaban `preflight` ausente, `null` y de tipo raro (`[]`, `5`…), que dan 422 con el original y con el mutante; nadie probaba un `preflight` **falsy pero válido**, `{}`, que el original deja pasar (sin obras ni sobrantes: libro vacío, 200) y el mutante rechaza con «falta preflight».
> Decisión: **hueco real, test nuevo** (sin tocar producción): `test_f088_r10_preflight_vacio_vale` (commit `8493a63`). Reproducido a mano: con el mutante aplicado, `assert 422 == 200` (`{"error":"falta preflight"}`); sin él, verde.

### 2. `services/dedicacion-api/application/envio_registro.py:191` [entero]

- Original: `n = round((_num(valor) or 0.0) * 100, 2)`
- Mutado:   `n = round((_num(valor) or 0.0) * 100, 3)`
- Juicio: MEDIDO

#### Análisis del implementer

> Por qué ningún test lo caza: los porcentajes de los tests (0,7, 0,3333, 1,0333…) dan lo mismo redondeados a 2 o a 3 decimales. Se distingue cuando el tercer decimal cambia la pregunta «¿es entero?»: 0,55004 → 55,004; con 2 decimales es 55,0 («55 %»), con 3 es 55,004 y el texto sale «55, %» (el `rstrip("0")` de `f"{n:.2f}"` deja la coma colgando).
> Decisión: **hueco real, test nuevo**: `test_f088_r17_e_porcentaje_que_redondea_a_entero` (commit `8493a63`). Reproducido a mano: con el mutante, el motivo sale `'ya tiene 55, %, se añade 45 % y sumaría 100, %, …'` y el test cae; sin él, verde.

### 3. `services/dedicacion-api/application/envio_registro.py:291` [veracidad]

- Original: `if vinculado is None:`
- Mutado:   `if not vinculado:`
- Juicio: MEDIDO

#### Análisis del implementer

> Por qué ningún test lo caza: el único valor que separa `is None` de `not` aquí es un `vinculado` falsy no nulo, `{}`. No puede llegar: `_conflictos_de` se llama con `None` (acciones de trabajador, línea 459) o con un `v` de `vinculados` que solo se recorre si `x.get("registro_id") == rid` con `rid is not None` (líneas 462-463 y 472), así que `v` trae al menos `registro_id` y nunca es vacío. Y un `{}` en `vinculados` ni siquiera entra en ese filtro.
> Decisión: **mutante equivalente**, sin test: el mutante y el original hacen lo mismo con toda entrada que puede alcanzar la línea.

## No muertos: código de salida

| Fichero:línea | Operador | Veredicto | Código |
|---|---|---|---|
| `services/dedicacion-api/application/envio_registro.py:128` | veracidad | superviviente | 0 |
| `services/dedicacion-api/application/envio_registro.py:191` | entero | superviviente | 0 |
| `services/dedicacion-api/application/envio_registro.py:291` | veracidad | superviviente | 0 |

## Ficheros sin mutantes

Cada uno tiene líneas en alcance y el generador no ha sacado de ellas ni un mutante: la campaña no las ha juzgado. Declara por qué no hay nada que mutar (solo declaraciones, cadenas, imports) o qué test de la fase RED cubre el cambio. El reviewer hace la prueba de control (`generar_mutantes` sin exclusión de alcance) y ninguna declaración puede quedarse en `PENDIENTE` al cerrar la feature.

### `services/dedicacion-api/domain/errors.py` — 6 líneas en alcance, 0 mutantes

#### Declaración del implementer

> Nada que mutar: las 6 líneas son la clase `CuerpoExportInvalido(ErrorDominio)` con su docstring (sin operadores, constantes ni ramas). La cubren los casos de `test_f088_r10_cuerpo_malo_422_sin_abrir_la_uow` y `test_f088_r10_tipos_raros_dentro_de_un_elemento_422` (422 con `error`), que en la fase RED de T4 caían por la ruta inexistente.

### `services/dedicacion-api/interface_adapters/api/deps.py` — 5 líneas en alcance, 0 mutantes

#### Declaración del implementer

> Nada que mutar: un import y el campo `exporter_registro` con `default_factory` (sin operadores ni ramas). Lo cubre `test_f088_r8_contenedor_con_exporter_por_defecto` (en la fase RED de T4: `KeyError: 'exporter_registro'`) y, de rebote, todas las rutas de R8 que leen el libro.

### `services/dedicacion-api/interface_adapters/api/routes.py` — 40 líneas en alcance, 0 mutantes

#### Declaración del implementer

> Nada que mutar que el generador sepa tocar: imports, la constante `_XLSX`, `_ahora_madrid` (una llamada) y la ruta `exportar_envio`, una secuencia lineal sin comparaciones, operadores ni ramas (las ramas de R10 viven en `validar_cuerpo`, mutada arriba). La cubren los tests de R8-R10 con `TestClient` (`r8_responde_el_libro_con_su_nombre` ×2: `media_type` y `Content-Disposition` exactos; `r8_hora_de_madrid`; `r8_modo_pruebas_en_el_libro`; `r9_…`; `r10_*`), que en la fase RED de T4 caían con `has no attribute '_ahora_madrid'` / `'exportar_envio'`. Si cambiaran el nombre, el `media_type` o la hora, cae un test con valor exacto.

