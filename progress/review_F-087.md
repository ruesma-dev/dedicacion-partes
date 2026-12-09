<!-- progress/review_F-087.md -->
Revisión completa (pasada 1, única por carril `express`) desde `dev` (merge-base `e1784cf`) hasta `5d57b37`

# F-087 · Review

**Veredicto: APPROVED** (con una observación que conviene recoger antes del merge, abajo).

**Nivel de rigor:** `express`, declarado en `features.json`; `sdd: false`. Recorrido: C1, C2, C3, C5,
un test por `acceptance`, C3 bis / C3 ter si aplican. Sin fase RED ni mutación; cobertura informativa.
C4 bis: N/A por nivel.

## Checkpoints
- [x] **C1** `bash harness/init.sh` (tal cual, como pidió el líder) → `ENTORNO LISTO`, exit 0, sin [KO]:
  pytest de la api con cobertura **ejecutado de verdad**, 2344 passed / 47 skipped (19:51). Front y
  transfer por caché («ni el servicio ni sus dependencias han cambiado»): el diff no los toca. No se
  usó `ARNES_SIN_CACHE=1` por instrucción del líder; la suite tocada sí corrió entera. Ficheros base: OK.
  Tests de Excel (F-040, F-045, F-076, F-087) relanzados aparte: 69 passed.
- [x] **C2** Activa solo F-087 (`in_review`); F-071 `blocked`, F-077 aparcada en otra rama (aquí `todo`,
  explicado en `current.md`). Rama `feature/F-087-comentarios-en-el-excel`. `current.md` abre con F-087
  y su estado real, incluida la prueba en local pendiente del humano. `features.json` coherente.
- [x] **C3** Hexagonal: solo `infrastructure/excel/` (+ README y tests); `texto_comentarios` es puro y
  sin openpyxl, como el resto de `contenido.py`. Primera línea con ruta en el test nuevo. Sin `print`,
  TODO, secretos ni dependencias nuevas. Trampas del proyecto: no toca porcentajes, ni postventa como
  clave, ni escritura en Sigrid. Los comentarios ya llegan al export: la ruta usa `ObtenerCuadrante`,
  que carga `Linea.comentario` y `SubfilaVinculado.comentario` (repositories.py l. 556 y 838).
- N/A **C3 bis**: no toca `docs/referencia/`.
- N/A **C3 ter**: el código no atribuye afirmaciones; la cita del humano en `features.json` lleva fecha
  y origen (2026-12-09, PARADA 1).
- N/A **C3 quater**: no cruza la frontera (sin contrato, endpoint, tabla ni variable nuevos);
  `azure-apps/dedicacion.md` no describe las columnas del Excel (comprobado: solo notas de despliegue).
- [x] **C5** `sdd: false`, sin `tasks.md`: commits `F-087: …` con trailer; árbol limpio, sin temporales.
- Puertas (informativas): COBERTURA 100 % (12/12), TAMAÑO 40/40, CARRIL 3/3 ficheros y 50/150 líneas.

## Cobertura acceptance → test
| Acceptance | Test |
|---|---|
| 1 · init.sh verde + review | C1 de arriba |
| 2 · cabecera «Comentarios» en las 3 hojas | `test_f087_cabecera_comentarios_en_las_tres_hojas`, `test_f045_r20_…` |
| 2 · línea + vinculados; vacía sin comentarios | `test_f087_linea_y_vinculados_…`, `test_f087_solo_vinculado_solo_linea_y_ninguno`, `test_f087_celdas_de_comentarios_por_hoja` |
| 3 · SIN CARGA, combinadas, resto de columnas igual | `test_f087_grupos_llevan_…_sin_carga_vacio`, `test_f087_el_resto_de_columnas_no_cambia`, `test_f045_r21_…` |

Lo aprobado («Línea + vinculados» en la misma celda, ajuste de texto, autofiltro, sin combinar) se cumple.
Formato elegido por el implementer, «<tipo_res|tipo> <cod>: <texto>», uno por renglón: encaja con el
ejemplo del humano («Caja: …») y añade el código; los importes por % del trabajador quedan fuera porque
no son de una obra. Lo verá el humano en la prueba local.

## Observaciones (no bloquean; recoger antes del merge)
1. **`docs/ARCHITECTURE.md` l. 79 queda falso**: sigue diciendo «las tres con una columna Observaciones
   vacía para escribir». El README se actualizó y este no. Una línea: «columna Comentarios con los de la
   línea y sus vinculados (F-087)». Es el mismo texto del README.
2. `progress/current.md`, entrada de F-054/F-069 (2026-11-22): «ojo: la columna Observaciones del Excel
   sigue vacía … y no recoge el comentario». Con F-087 deja de ser cierto: podar o anotar «resuelto por F-087».
3. Ruff I001 (orden de imports) en `tests/test_f087_excel_comentarios.py`: el mismo aviso que ya tienen
   los tests vecinos (deuda previa, no bloquea).
