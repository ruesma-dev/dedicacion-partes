# F-087 · Informe del implementer (`express`)

## Hecho
Columna I del Excel (Obras, Postventa, Detalle): «Observaciones» vacía pasa a
«Comentarios». Cada fila de obra lleva el comentario de su línea y, detrás,
un renglón por cada subfila de vinculado con comentario, como
`«<tipo_res|tipo> <cod>: <texto>»` (p. ej. «Caja CJ01: tres viajes»; sin tipo
ni código, el texto solo). `tipo_res` porque es lo legible que trae el
cuadrante y `cod` porque distingue dos del mismo tipo. Vacíos o solo espacios
no cuentan. Mismo ajuste, dentro del autofiltro, sin combinar; A-H iguales.

## Cambio pedido en human_review (2026-12-09)
«ponlos en la primera fila, deben salir siempre los comentarios»: los de
`CuadranteTrabajador.importes` van detrás de lo que ya lleve la PRIMERA fila
del grupo del trabajador en cada hoja (también la «SIN CARGA»; quien sale en
Obras y Postventa, en las dos). `ImporteMes` no trae `tipo_res`: etiqueta
`«<tipo> <cod>: <texto>»` («KM VP01: visita a proveedor y obra»). En
`contenido.py` (puro): `texto_comentarios_mes`, `_etiquetado` (compartida
con los vinculados) y `_con_mes`, que se aplica en `_grupo`. Commit `b382510`.

## Ficheros
- `services/dedicacion-api/infrastructure/excel/contenido.py`, `exporter.py`.
- `services/dedicacion-api/README.md`, `docs/ARCHITECTURE.md` (línea `excel/`).
- Tests: cabecera en `test_f040`, `test_f045`, `test_f076`; `test_f087_excel_comentarios.py`.

## Tests por `acceptance`
- Cabecera y celdas por hoja → `test_f087_cabecera_comentarios_en_las_tres_hojas`, `test_f087_celdas_de_comentarios_por_hoja`.
- Línea, vinculado, los dos, ninguno → `test_f087_linea_y_vinculados_en_orden_uno_por_renglon`, `test_f087_solo_vinculado_solo_linea_y_ninguno`.
- Mes: con línea, sin comentario de línea, SIN CARGA, dos pestañas, vacío ignorado → `test_f087_comentarios_del_mes_con_etiqueta_sin_vacios`, `test_f087_grupos_mes_en_la_primera_fila_tambien_sin_carga`.
- Resto de columnas y combinadas iguales → `test_f087_el_resto_de_columnas_no_cambia`.
Las cuatro suites del Excel: 70 passed; `ruff` limpio en lo tocado.

## Salida de `init.sh`
Primera versión: `ENTORNO LISTO`, carril 3/3, cobertura 100 % (12/12).
Ahora: **`PUERTA CARRIL` en rojo**, `python -m harness.carril`: «4 ficheros >
tope 3». `docs/ARCHITECTURE.md` (commit del líder `0c7c907`) es el 4.º fichero
que cuenta; ya salía del carril antes de este cambio. No se fuerza.

## Pendiente
Decidir: subir el nivel de F-087 (salida que da la puerta) o sacar un fichero.
