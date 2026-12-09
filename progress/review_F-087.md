<!-- progress/review_F-087.md -->
Revisión completa (pasada 2, principal a nivel `estandar`) de `dev` (merge-base `e1784cf`) a `d73579f`; el delta desde lo aprobado (`5d57b37`) se leyó línea a línea

# F-087 · Review 2 (rigor `estandar`)

**Veredicto: CHANGES_REQUESTED.** Hay un fallo funcional: en el Excel real, los comentarios de las
cantidades del mes salen **sin la etiqueta** «<tipo> <cod>:» que prometen la descripción, el informe y
los tests. Los tests pasan porque su fixture trae datos que la ruta real nunca entrega (verde falso).

**Nivel de rigor:** `estandar`, declarado en `features.json` (subido desde `express` por el humano el
2026-12-09, «Subir a estandar»). `sdd: false`: se valida contra `acceptance`. Exige C1–C5, C3 bis/ter si
aplican, C4 con tests trazables, **fase RED** en lo central, **cobertura** ≥ 80 % de las líneas
cambiadas, y una **campaña de mutación informativa** (muestra de 20, semilla 20260820). La campaña
corre después de la pasada principal (`CHECKPOINTS.md`, «Orden en `in_review`»). No le toca al reviewer
y no se lanzó: con este rechazo, se lanzaría sobre código que va a cambiar.

## Checkpoints
- [x] **C1** `ARNES_SIN_CACHE=1 bash harness/init.sh` → `ENTORNO LISTO`, exit 0, sin [KO] y sin
  ninguna suite por caché. Con cobertura: 2344 passed y 47 skipped (31 min). Api: 1957 passed. Front:
  824 passed. Transfer: 2364 passed. Ficheros base: OK.
- [x] **C2** La única activa es F-087 (`in_review`). Rama `feature/F-087-comentarios-en-el-excel`.
  `current.md` abre con F-087, su estado real, el cambio de nivel y la MANUAL del humano.
- [x] **C3** Hexagonal: el código solo toca `infrastructure/excel/`. `contenido.py` sigue siendo puro.
  Primera línea con la ruta, sin `print`, sin secretos y sin dependencias nuevas. Ninguna de las tres
  trampas (escala del %, postventa, escrituras en Sigrid) aplica. README y `docs/ARCHITECTURE.md` l. 79
  al día (la observación 1 de la review 1 está recogida).
- N/A **C3 bis**: no toca `docs/referencia/`. N/A **C3 ter**: el código no atribuye nada. Las citas
  del humano en `features.json` llevan fecha.
- N/A **C3 quater**: no cruza la frontera. `azure-apps/dedicacion.md` no describe las columnas del Excel.
- [ ] **C4** Cada `acceptance` tiene su test y todos pasan, **pero** el requisito nuevo de
  `human_review` no está bien verificado. Los tests de los comentarios del mes construyen
  `ImporteMes(tipo="KM", cod="VP01", …)`, y la ruta real del export nunca rellena `tipo` ni `cod`
  (cambio requerido 1). Es el mismo patrón que vigila el punto de los dobles: un dato de test que el
  original no produce da verde falso. Sin red ni BBDD. La MANUAL del humano está listada en
  `current.md`.
- C4 bis:
  - [x] Nivel declarado (`estandar`).
  - [x] **Fase RED retroactiva: cumple.** `CHECKPOINTS.md` admite la ruptura deliberada en una copia
    aislada cuando una feature sube de carril con el código ya escrito. El implementer corrió los
    tests de HEAD contra el código de `dev` (14 fallos) y contra `b382510~1` (3 fallos), con las
    trazas reales pegadas. La única adaptación, un `getattr` en el import, es razonable y está
    declarada. **La reproduje** en una copia del scratchpad (git archive de HEAD, más `contenido.py`
    y `exporter.py` de `b382510~1`): `3 failed, 5 passed`, los mismos tres tests y el mismo diff
    («…ida y vuelta» != «…ida y vuelta\nKM VP01: visita a proveedor y obra»). Copia borrada y
    `git status` limpio. Ojo: esa RED prueba los tests, no la ruta real (ver C4).
  - [x] **Cobertura**: `PUERTA COBERTURA` [OK], 100,0 % (22/22), umbral 80 %.
  - N/A por nivel **Mutación, RM1–RM7 y supervivientes**: la mutación es informativa en `estandar` y
    su campaña corre tras el APPROVED. Todavía no hay informe. No bloquea.
  - [x] Hay sección «Evidencias» con los cuatro números y la fila «Capa e2e». La de mutantes queda
    «pendiente de la pasada de campaña».
  - N/A **Capa e2e**: `CAPA E2E: N/A`, ningún servicio declara el bloque e2e.
- [x] **C5** `sdd: false`, sin `tasks.md`. Commits `F-087: …` con trailer y árbol limpio.
- Puertas: TAMAÑO impl 121/220 y review en tope. CARRIL N/A (nivel `estandar`).

## Cobertura acceptance → test
| Acceptance | Test |
|---|---|
| 1 · init.sh verde + review | C1 de arriba |
| 2 · cabecera «Comentarios» en las 3 hojas | `test_f087_cabecera_comentarios_en_las_tres_hojas`, cabeceras de F-040/F-045/F-076 |
| 2 · línea + vinculados; vacía sin comentarios | `test_f087_linea_y_vinculados_…`, `…_solo_vinculado_solo_linea_y_ninguno`, `…_vinculado_sin_tipo_ni_codigo_…`, `…_celdas_de_comentarios_por_hoja` |
| 3 · SIN CARGA, combinadas, resto de columnas igual | `test_f087_el_resto_de_columnas_no_cambia`, `test_f045_r21_…` |
| (descripción) mes en la 1.ª fila, también SIN CARGA | `test_f087_comentarios_del_mes_con_etiqueta_sin_vacios`, `…_grupos_mes_en_la_primera_fila_tambien_sin_carga`, `…_celdas_…`: **verdes sobre un dato irreal** (cambio 1) |

## Cambios requeridos
1. **La etiqueta de los comentarios del mes no sale en el Excel real.** El recorrido:
   `routes.py` l. 641-644 (`exportar`) → `ObtenerCuadrante` (`use_cases.py` l. 107-116), que asigna
   `fila.importes` directamente desde `uow.importes.del_periodo`. Ese método
   (`repositories.py` l. 877-881) construye cada `ImporteMes` con `_a_importe` (l. 833-838), que **no
   rellena `tipo` ni `cod`**: los dos llegan a `None`. La api JSON lo arregla aparte, en `schemas.py`
   l. 533-541, con `importes_del_mes(...)`. El exportador recibe las filas sin ese arreglo, así que
   `texto_comentarios_mes` (`contenido.py` l. 85-91) escribe el texto solo. Lo comprobé ejecutando la
   misma función de mapeo:
   `_a_importe(...)` → `ImporteMes(vinculado_ide=7, tipo=None, cod=None, …)` y celda
   `'visita a proveedor y obra'`, sin «KM VP01:».
   Hay que conseguir que la etiqueta llegue al Excel y **probarlo con un dato que la ruta real
   produzca**: un test que pase por `_a_importe`/`del_periodo` o por `ObtenerCuadrante` con el
   repositorio real o con su doble fiel, no un `ImporteMes` montado a mano con `tipo` y `cod`. Una vía
   barata: la consulta de `del_periodo` ya hace JOIN con `RecursoVinculadoORM`, que trae `tipo`,
   `tipo_res` y `cod` (`orm_models.py` l. 352-354). Cuidado con usar `importes_del_mes` tal cual: con
   un trabajador sin líneas devuelve `[]`, y se perderían los de la fila «SIN CARGA», que el humano
   pidió. La decisión es del implementer. Si cambia el diseño aprobado, se consulta.
2. **`acceptance` en `features.json`** (lo hace el líder): el cambio de `human_review` solo está en la
   descripción. Hay que añadir un criterio para los comentarios del mes (primera fila de cada hoja,
   también la «SIN CARGA», con su etiqueta) y matizar el criterio 3. Hoy dice que la fila «SIN CARGA»
   «sigue como antes», y su celda I ya no queda vacía.

## Observaciones (no bloquean; recoger con el cambio 1)
- a) Las vinculadas usan `tipo_res` («Caja CJ01») y las del mes, `tipo` («KM VP01»). Si la fuente
  pasa a ser `RecursoVinculadoORM`, se puede usar `tipo_res` en las dos y quedan iguales. Conviene
  preguntárselo al humano en la prueba local.
- b) Los comentarios del mes solo se cargan si **algún** trabajador de la empresa tiene subfilas
  vinculadas (`use_cases.py` l. 107-108, `_con_vinculados`). Si no tiene ninguno, no salen, aunque
  estén guardados. Choca con «deben salir siempre»: conviene documentarlo o quitar la condición.
- c) El export saca **todas** las filas guardadas en `importe_vinculado` del trabajador. La api solo
  enseña las de los vinculados por % que siguen en sus líneas. Una cantidad huérfana saldría en el
  Excel y no en la app. Probablemente es lo que se busca («siempre»), pero hay que decidirlo.
- d) El informe dice «9 tests» en `test_f087_excel_comentarios.py` y el fichero tiene 8.

## Review 1 (express, pasada única, hasta `5d57b37`): APPROVED
Aprobada con tres observaciones: `docs/ARCHITECTURE.md` l. 79 estaba desactualizado, `current.md`
tenía una nota obsoleta sobre «Observaciones», y había un aviso de Ruff I001 en el test. Las tres
quedaron recogidas en `0c7c907`. Después, el cambio de `human_review` (`b382510`) y la subida a
`estandar` (`47cfa99`) son lo que revisa esta segunda pasada.

## Automejora (propuesta, no aplicada)
Para `CHECKPOINTS.md` C4: cuando un test monta a mano una entidad de dominio que en producción viene
de un repositorio, el reviewer debería comprobar que el mapeo real (`_a_*` del repositorio) rellena los
campos que el test usa. El chequeo automático de dobles no lo ve, porque aquí no hay doble: es un dato.
