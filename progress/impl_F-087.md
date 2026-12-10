# F-087 · Informe del implementer (`estandar`)

Nivel: nació `express`; el humano lo subió a `estandar` el 2026-12-09 («Subir
a estandar», commit del líder `47cfa99`) tras el rojo de la puerta de carril
(4 ficheros > tope 3). **Bloqueo de carril resuelto por esa decisión**: los 4
ficheros se quedan.

## Hecho
Columna I del Excel (Obras, Postventa, Detalle): «Observaciones» vacía pasa a
«Comentarios». Cada fila de obra lleva el comentario de su línea y, detrás,
un renglón por cada subfila de vinculado con comentario, como
`«<tipo_res|tipo> <cod>: <texto>»` (p. ej. «Caja CJ01: tres viajes»; sin tipo
ni código, el texto solo). `tipo_res` porque es lo legible que trae el
cuadrante; `cod` porque distingue dos del mismo tipo. Vacíos o solo espacios
no cuentan. Mismo ajuste de texto, dentro del autofiltro, sin combinar;
columnas A-H y celdas combinadas sin cambios.

## Cambio pedido en human_review (2026-12-09)
«ponlos en la primera fila, deben salir siempre los comentarios»: los de
`CuadranteTrabajador.importes` van detrás de lo que ya lleve la PRIMERA fila
del grupo del trabajador en cada hoja (también la «SIN CARGA»; quien sale en
Obras y Postventa, en las dos). Etiqueta: ver «Ronda 2».

## Decisiones de diseño
- `contenido.py` sigue puro: `texto_comentarios(ln)` (línea + vinculados),
  `texto_comentarios_mes(fila)` (importes), `_etiquetado` (etiqueta común) y
  `_con_mes`, aplicada en `_grupo`, que concatena los del mes a la primera
  `LineaDetalle` (también a la vacía del SIN CARGA). Así vale igual para
  `grupos_detalle` y `grupos_pestana`.
- `LineaDetalle.comentarios: str = ""`; `exporter.py` solo escribe
  `linea.comentarios or None` en I (celda vacía, no «»).

## Ficheros
- `services/dedicacion-api/infrastructure/excel/contenido.py`, `exporter.py`.
- `services/dedicacion-api/README.md`, `docs/ARCHITECTURE.md` (línea `excel/`).
- Tests: cabecera «Comentarios» en `test_f040_excel.py`,
  `test_f045_excel_pestanas.py`, `test_f076_excel_sin_resto.py`; nuevo
  `tests/test_f087_excel_comentarios.py` (8 tests; ronda 2: `test_f087_comentarios_mes_ruta_real.py`, 3).
- Commits: `51d34e4`, `66c8f18` (primera versión), `b382510` (human_review),
  informes aparte.

## Tests por criterio
- Cabecera y celdas por hoja → `test_f087_cabecera_comentarios_en_las_tres_hojas`,
  `test_f087_celdas_de_comentarios_por_hoja`.
- Línea, vinculado, los dos, ninguno, sin etiqueta →
  `test_f087_linea_y_vinculados_en_orden_uno_por_renglon`,
  `test_f087_solo_vinculado_solo_linea_y_ninguno`,
  `test_f087_vinculado_sin_tipo_ni_codigo_solo_el_texto`.
- Mes: con comentario de línea, sin él, SIN CARGA, dos pestañas, vacío
  ignorado → `test_f087_comentarios_del_mes_con_etiqueta_sin_vacios`,
  `test_f087_grupos_mes_en_la_primera_fila_tambien_sin_carga`.
- Resto de columnas y combinadas iguales → `test_f087_el_resto_de_columnas_no_cambia`.

## Fase RED (retroactiva: la feature subió de carril con el código escrito)
Los tests se escribieron junto al código (carril express, sin RED). Se
demuestra ahora con el código de producción ANTERIOR, en **copias aisladas**
fuera del árbol (CHECKPOINTS C4 bis): copia de `services/dedicacion-api` en
el scratchpad con los tests de HEAD y `contenido.py` + `exporter.py` sacados
con `git show <ref>:…`. Única adaptación en la copia: el import de
`texto_comentarios*` del test con `getattr(..., None)` para que el módulo
cargue y fallen las aserciones, no la recolección (sin ella, `dev` da
`ImportError: cannot import name 'texto_comentarios'`). Se deseleccionan los
dos `test_f076_r14_docs_sin_resto`, que leen docs por ruta del repo y en la
copia dan `FileNotFoundError` (no prueban nada de esto). El árbol real no se
tocó.

Comando (en cada copia):
`.venv/Scripts/python.exe -m pytest -p no:cacheprovider tests/test_f087_excel_comentarios.py tests/test_f040_excel.py tests/test_f045_excel_pestanas.py tests/test_f076_excel_sin_resto.py -q -k "not r14_docs" --tb=line`

**1) Contra `dev`** (antes de F-087):
```
E   TypeError: 'NoneType' object is not callable              (x4: texto_comentarios*)
E   AttributeError: 'LineaDetalle' object has no attribute 'comentarios'
E   AssertionError: Obras                                      (x4)
E   AssertionError: assert ['Empleado', ...mpleado', ...] == ['Empleado', ...]   (x5, cabeceras)
14 failed, 54 passed, 2 deselected in 5.50s
```
Detalle de los dos tests de libro centrales (`--tb=short`):
```
E   AssertionError: Obras
E   assert 'Observaciones' == 'Comentarios'
E   AssertionError: Obras
E   assert [None, None, ...e, None, None] == ['revisar hor... CO01: peaje']
E     At index 0 diff: None != 'revisar horas\nCaja CJ01: tres viajes\nVE VE07: ida y vuelta\nKM VP01: visita a proveedor y obra'
2 failed in 1.30s
```

**2) Contra `b382510~1`** (primera versión, sin los comentarios del mes):
```
E   TypeError: 'NoneType' object is not callable              (texto_comentarios_mes)
E   AssertionError: assert ['revisar hor...lo línea', ''] == ['revisar hor...lo línea', '']
      At index 0 diff: 'revisar horas\nCaja CJ01: tres viajes\nVE VE07: ida y vuelta' != 'revisar horas\nCaja CJ01: tres viajes\nVE VE07: ida y vuelta\nKM VP01: visita a proveedor y obra'
E   AssertionError: Obras
      At index 0 diff: 'revisar horas\nCaja CJ01: tres viajes\nVE VE07: ida y vuelta' != 'revisar horas\nCaja CJ01: tres viajes\nVE VE07: ida y vuelta\nKM VP01: visita a proveedor y obra'
3 failed, 65 passed, 2 deselected in 12.53s
```

**3) Verde con HEAD** (árbol real): las cuatro suites, `70 passed`.

## Ronda 2 (CHANGES_REQUESTED, review 2)
**Cambio 1, la etiqueta del mes no llegaba al Excel real** (confirmado:
`_a_importe` dejaba `tipo` y `cod` en `None`; la app los rehace aparte en
`schemas.py` con `importes_del_mes`). Arreglo en la fuente:
- `PgImporteRepository._consulta` selecciona además `tipo`, `tipo_res` y
  `cod` de `RecursoVinculadoORM` (el JOIN ya estaba); `_a_importe(f, tipo,
  tipo_res, cod)` los pasa a `ImporteMes`, que gana `tipo_res` (por defecto
  `None`). `de_trabajador` y `del_periodo` los rellenan.
- Observación (a), decisión del líder: misma etiqueta en los dos tipos de
  comentario: `texto_comentarios_mes` usa `tipo_res or tipo`.
- JSON de la app sin cambios: `ImporteOut` sale de `importes_del_mes`, que
  rehace cada `ImporteMes` desde las subfilas y de lo guardado solo toma
  `cantidad`, `copiado` y `comentario`. Ni `ImporteOut` ni `schemas.py` se
  tocan. Copiar el mes, guardar y traer de Sigrid solo leen esos tres campos
  o el dict por `vinculado_ide`: ninguno compara `ImporteMes` enteros
  salidos del repositorio contra otros armados a mano.

**Observaciones (b) y (c), «deben salir siempre»:** `ObtenerCuadrante.ejecutar`
gana `todos_los_importes: bool = False`, y solo la ruta `export.xlsx` lo pasa
a `True`. El export lee siempre `del_periodo`, aunque nadie de la empresa
tenga subfilas (b), y saca todas las filas guardadas del trabajador, también
las de un vinculado que ya no está en sus líneas (c). La app no cambia: sin
el flag, F-069 R10 queda igual (`test_f069_r10_…_solo_con_vinculados` sigue
verde, 0 lecturas sin subfilas). Coste: una consulta más por export, solo
cuando no hay subfilas.

**Observación (d):** `test_f087_excel_comentarios.py` tiene 8 tests, no 9.
En esta ronda se suma `test_f087_comentarios_mes_ruta_real.py`, con 3.

**Test con el dato que produce la ruta real** (`test_f087_comentarios_mes_ruta_real.py`):
`GET …/export.xlsx` (fixture `api` de F-024, app real) → `ObtenerCuadrante` →
`PgImporteRepository` real sobre `_SesionFiel` → `OpenpyxlExcelExporter`
real, y se relee el xlsx. `_SesionFiel` devuelve, para cada columna que pide
la consulta (`column_descriptions`), lo que daría la base: la entidad
`ImporteVinculadoORM` o el campo del recurso por nombre. Si la consulta no
pide `tipo`, `tipo_res` y `cod`, no llegan. Ningún `ImporteMes` se monta a
mano. Casos cubiertos: Ana, con líneas pero sin subfilas, con dos comentarios
del mes (uno con `tipo_res` y otro sin él) y uno solo de espacios; Eva, SIN
CARGA, en las tres hojas; y la lectura del repositorio (`del_periodo` y
`de_trabajador`).

**RED de la ronda 2** (árbol real, antes de cada arreglo):
`.venv/Scripts/python.exe -m pytest -p no:cacheprovider tests/test_f087_comentarios_mes_ruta_real.py -q --tb=short`
1. Con el código de `00f7533`: (b) impide leerlos y falta `tipo_res`.
```
E   AssertionError: Obras
E   assert None == 'Vehículo propio VP01: visita a proveedor y obra\nCO CO01: peaje'
E   AssertionError: Obras
E   assert None == 'Vehículo propio VP02: sin obra este mes'
E   AttributeError: 'ImporteMes' object has no attribute 'tipo_res'
3 failed, 1 warning in 8.14s
```
2. Con el flag del export ya puesto, sin la etiqueta: **falla porque falta
   la etiqueta**.
```
E   assert 'visita a pro...y obra\npeaje' == 'Vehículo pro...O CO01: peaje'
E     - Vehículo propio VP01: visita a proveedor y obra
E     - CO CO01: peaje
E     + visita a proveedor y obra
E     + peaje
E   assert 'sin obra este mes' == 'Vehículo pro...obra este mes'
E   AttributeError: 'ImporteMes' object has no attribute 'tipo_res'
3 failed, 1 warning in 9.54s
```
3. Con todo: `3 passed`. Con F-087, F-069 y F-024: `173 passed`.
Commit `f3f861c`. Ficheros de producción nuevos en esta ronda:
`domain/models.py`, `infrastructure/db/repositories.py`,
`application/use_cases.py`, `interface_adapters/api/routes.py` y
`contenido.py`. README y ARCHITECTURE ya decían «los de sus cantidades del
mes en la primera fila»: siguen valiendo.

## Salida de `init.sh`
Vigente (ronda 2, HEAD `9b7b1ba`, la pasada que midió el reviewer en su tercera
review): `ENTORNO LISTO`, sin [KO].
- pytest con cobertura: `2344 passed, 47 skipped`; api: `1960 passed`; front y transfer en verde.
- `PUERTA COBERTURA: 100.0% (30/30)`, umbral 80 %, nivel estandar.
- `PUERTA TAMAÑO` impl 191/220; `PUERTA CARRIL: N/A (estandar)`; `CAPA E2E: N/A`.
- Pasada de campaña (tras migrar el test de la observación 3): `ENTORNO
  LISTO`, sin [KO]; raíz `2344 passed, 47 skipped in 2088.69s`; api `1960
  passed in 293.70s`; COBERTURA 30/30; TAMAÑO impl 210/220. La primera
  vuelta cayó en el intermitente conocido `test_f059_r9_timeout_mata_el_arbol…`
  (falta `nieto.pid` con la máquina cargada; ya visto en F-078 y F-081; no lo
  toca el diff): a solas, 2 de 3 en verde; la segunda vuelta, entera en verde.

## Pasada de campaña (tras el APPROVED de la review 3)
- `python -m harness.mutacion --feature F-087` (venv raíz) sobre `9b7b1ba`:
  18 generados, 16 candidatos (uno por línea, sin muestreo: 16 <= tope 20),
  **16 muertos, 0 supervivientes, 0 timeouts**, 1175 s con 4 workers.
  Detalle en `progress/mutacion_F-087.md`. Sin supervivientes que analizar.
  `models.py` y `repositories.py` no dan mutantes (firmas, columnas del
  `select`, desempaquetados): declarado en ese informe con los tests que
  los cubren.
- Observación 1 de la review 3: «Salida de `init.sh`» y «Evidencias» puestas
  con los números vigentes.
- Observación 3: migrada. `test_f069_r3_lecturas_por_trabajador_y_del_periodo`
  usa ahora `_SesionFielImportes` (en `test_f069_importes_api.py`), que
  responde por `column_descriptions` como `_SesionFiel` y exige `tipo`,
  `tipo_res` y `cod` en el `ImporteMes` leído. Solo tests: `74 passed`
  (f069 + f087 ruta real, venv de la api).

## Pendiente
- MANUAL del humano: bajar el Excel de un mes con comentarios desde la api
  local de esta rama y mirar la columna I (ver `progress/current.md`). Ojo
  (observación 2 de la review 3): una cantidad del mes guardada de un
  vinculado que ya no está en las líneas sale en el Excel y no en la app.
- `azure-apps`: nada; su documento no describe las columnas del Excel.

## Evidencias
| Evidencia | Valor |
|---|---|
| Tests ejecutados | 2344 passed / 47 skipped (con cobertura) + api 1960 passed; 0 fallos |
| Cobertura de líneas cambiadas | 100,0 % (30/30), umbral 80 % |
| Mutantes | 18 generados, 16 evaluados: 16 muertos, 0 supervivientes, 0 timeouts (informativa en `estandar`) |
| Tiempo de la suite | 2089 s la raíz con cobertura; 294 s la api (máquina cargada) |
| Capa e2e | N/A: ningún servicio declara el bloque e2e |
