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
Obras y Postventa, en las dos). `ImporteMes` no trae `tipo_res`: etiqueta
`«<tipo> <cod>: <texto>»` («KM VP01: visita a proveedor y obra»).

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
  `tests/test_f087_excel_comentarios.py` (9 tests).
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

## Salida de `init.sh`
`bash harness/init.sh` (HEAD `47cfa99` + este informe): `ENTORNO LISTO`, sin [KO].
- pytest con cobertura: `2344 passed, 47 skipped in 2023.39s`; api: `1957 passed in 204.53s`; front y transfer en verde (caché, sin cambios).
- `PUERTA COBERTURA: 100.0% de 22 líneas cambiadas cubiertas (22/22, umbral 80%, nivel estandar)`.
- `PUERTA TAMAÑO` impl 118/220; `PUERTA CARRIL: N/A (estandar)`; `CAPA E2E: N/A`.

## Pendiente
- Campaña de mutación (informativa en `estandar`): no se lanza aquí; va en la
  pasada de campaña tras el APPROVED del reviewer (`implementer.md`).
- MANUAL del humano: bajar el Excel de un mes con comentarios desde la api
  local de esta rama y mirar la columna I (ver `progress/current.md`).
- `azure-apps`: nada; su documento no describe las columnas del Excel.

## Evidencias
| Evidencia | Valor |
|---|---|
| Tests ejecutados | 2344 passed / 47 skipped (con cobertura) + api 1957 passed; 0 fallos |
| Cobertura de líneas cambiadas | 100,0 % (22/22), umbral 80 % |
| Mutantes | pendiente de la pasada de campaña (informativa) |
| Tiempo de la suite | 2023 s la pasada con cobertura (máquina compartida con otra suite); 204 s la de la api |
| Capa e2e | N/A: ningún servicio declara el bloque e2e |
