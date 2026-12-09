<!-- progress/review_F-087.md -->
Revisión incremental desde `d73579f` (pasada 3, principal a nivel `estandar`): delta `d73579f..cf6e2b1` leído línea a línea y diff completo `dev..cf6e2b1` recorrido contra `CHECKPOINTS.md`

# F-087 · Review 3 (rigor `estandar`)

**Veredicto: APPROVED.** Los cambios requeridos 1 y 2 de la review 2 están resueltos, y las cuatro
observaciones (a-d) también. La etiqueta de los comentarios del mes llega al Excel real. El test nuevo
recorre la ruta de producción, y lo comprobé rompiendo el código a propósito: cada ruptura lo pone en
rojo. La app enseña lo mismo que antes.

**Nivel de rigor:** `estandar`, declarado en `features.json` (subido desde `express` por el humano el
2026-12-09). `sdd: false`: se valida contra `acceptance`. Exige C1–C5, C4 con tests trazables, **fase
RED** en lo central, **cobertura** ≥ 80 % de las líneas cambiadas y una **campaña de mutación
informativa** (muestra de 20, semilla 20260820). Ni la capa e2e ni el nivel exigen pasada de
evidencias. **La campaña corre ahora, tras este APPROVED, y la lanza el líder** (`CHECKPOINTS.md`,
«Orden en `in_review`»). Sus totales van al resumen final y no bloquean.

## Checkpoints
- [x] **C1** `ARNES_SIN_CACHE=1 bash harness/init.sh` en HEAD `cf6e2b1` da `ENTORNO LISTO`, exit 0,
  0 [KO] y ninguna suite servida desde la caché. Raíz con cobertura: 2344 passed y 47 skipped (38 min).
  Api: **1960 passed** (1957 + los 3 nuevos). Front: 824 passed. Transfer: 2364 passed. Ruff, desde la
  raíz y sobre los dos tests de F-087: «All checks passed».
- [x] **C2** La única feature activa es F-087 (`in_review`). La rama es la correcta. `current.md` abre con
  F-087, la tercera review, el ciclo 1 de 2 y la MANUAL del humano (exportar abril de 2032 en local).
- [x] **C3** La arquitectura hexagonal se respeta:
  - `ImporteMes` gana `tipo_res` (dominio, con `None` por defecto y al final, así que no rompe a nadie
    que lo construya por posición).
  - El repositorio lee `tipo`, `tipo_res` y `cod` del JOIN que ya existía.
  - El caso de uso recibe el flag `todos_los_importes`, y solo la ruta `export.xlsx` lo pasa a `True`.
  - `contenido.py` sigue siendo puro.

  Todos los ficheros llevan la ruta en la primera línea. No hay `print`, ni secretos, ni dependencias
  nuevas. Ninguna de las tres trampas aplica (escala del %, postventa, escrituras en Sigrid). Solo
  cambia la api.
- N/A **C3 bis**: no toca `docs/referencia/`. N/A **C3 ter**: el código no atribuye nada.
- N/A **C3 quater**: no cruza la frontera del proyecto. `azure-apps/dedicacion.md` no describe las
  columnas del Excel, y el contrato HTTP no cambia (`export.xlsx` tiene la misma firma).
- [x] **C4** Cada `acceptance` tiene su test, y todos pasan sin red ni BBDD. El criterio nuevo
  («probado con datos tal como los entrega la ruta real») se cumple. Detalle en «Verificación propia».
- C4 bis:
  - [x] Nivel declarado (`estandar`).
  - [x] **Fase RED de la ronda 2**: el informe trae las trazas reales en dos pasos.
    - Con el código de `00f7533`: `3 failed`, `None == 'Vehículo propio VP01: …'`, y `ImporteMes` sin
      `tipo_res`.
    - Con el flag puesto y sin la etiqueta: el diff `'visita a proveedor y obra' != 'Vehículo propio
      VP01: …'`.

    La RED de la ronda 1 (retroactiva) ya quedó reproducida en la review 2.
  - [x] **Cobertura**: `PUERTA COBERTURA` [OK], 100,0 % (30/30), umbral del 80 %.
  - N/A por nivel **Mutación, RM1–RM7 y supervivientes**: en `estandar` la mutación es informativa y
    su campaña corre tras este APPROVED. Todavía no hay informe, y eso no bloquea.
  - [x] La sección «Evidencias» trae los cuatro números y la fila «Capa e2e» (ver la observación 1).
  - N/A **Capa e2e**: `CAPA E2E: N/A`, porque ningún servicio declara el bloque e2e.
- [x] **C5** `sdd: false`, así que no hay `tasks.md`. Los commits van como `F-087: …`, con el trailer, y el
  árbol queda limpio.
- Puertas: TAMAÑO impl 193/220 y review dentro del tope. CARRIL N/A (nivel `estandar`).

## Verificación propia
Todo se hizo en una copia del scratchpad (`git archive HEAD`), sin tocar el árbol de trabajo.
- **El doble `_SesionFiel` es fiel en lo que importa.** Construye cada tupla a partir de los
  `column_descriptions` de la consulta real. Imprimí esa descripción: `ImporteVinculadoORM`,
  `trabajador_ide`, `tipo`, `tipo_res` y `cod`, todas columnas reales de `recurso_vinculado`. Un
  `ImporteMes` no lo monta nadie a mano: lo arma `_a_importe`. El fixture de F-024 comparte una única
  UoW, así que el repositorio que se inyecta es el que lee la ruta.
  Su límite: el doble ignora el WHERE y el JOIN. Los filtros siguen cubiertos por el texto SQL de
  `test_f069_r3_lecturas_por_trabajador_y_del_periodo`.
- **Cuatro rupturas deliberadas**, ejecutando los dos ficheros de F-087 (11 tests). Todas en rojo:

  | Ruptura | Resultado |
  |---|---|
  | M1 · consulta sin `tipo`/`tipo_res`/`cod` | 3 failed |
  | M2 · `export.xlsx` sin `todos_los_importes=True` | 2 failed |
  | M3 · etiqueta con `tipo` en vez de `tipo_res or tipo` | 2 failed |
  | M4 · el caso de uso ignora el flag | 2 failed |

  Con M2 y M4 en rojo, las observaciones (b) y (c) quedan probadas: Ana no tiene subfilas y Eva está
  «SIN CARGA».
- **F-069 R10 intacto.** M5 cambia el valor por defecto del flag a `True`, y cae
  `test_f069_r10_el_cuadrante_lee_las_del_mes_una_vez_y_solo_con_vinculados` (1 failed / 73). La
  ruta JSON y `ObtenerTrabajador` no pasan el flag. Solo lo hace `routes.py` l. 644.
- **El JSON del cuadrante no cambia.** `ImporteOut` (`schemas.py` l. 533-541) sale de
  `importes_del_mes`, que rehace cada `ImporteMes` desde las subfilas y de lo guardado solo toma
  `cantidad`, `copiado` y `comentario`. Ni `ImporteOut` ni `schemas.py` se tocan, y `tipo_res` no sale
  en el JSON.
  Los demás consumidores de `de_trabajador` y `del_periodo` tampoco cambian:
  - `_copiar_importes`, `_foto_importes`/`_snapshot_importes` y `PgImporteRepository.guardar` usan solo
    esos tres campos.
  - `TraerDeSigrid` compara solo `.comentario`.

  Nadie compara `ImporteMes` enteros, así que los campos nuevos no provocan escrituras ni eventos de
  más.

## Cobertura acceptance → test
| Acceptance | Test |
|---|---|
| 1 · init.sh verde + review | C1 de arriba |
| 2 · cabecera «Comentarios»; línea + vinculados; vacía sin comentarios | `test_f087_cabecera_comentarios_en_las_tres_hojas`, `…_linea_y_vinculados_…`, `…_solo_vinculado_solo_linea_y_ninguno`, `…_vinculado_sin_tipo_ni_codigo_…`, `…_celdas_de_comentarios_por_hoja`, cabeceras de F-040/F-045/F-076 |
| 3 · los del mes en la 1.ª fila, también «SIN CARGA», con la etiqueta y por la ruta real | `test_f087_r2_el_excel_real_lleva_los_del_mes_con_su_etiqueta`, `…_r2_sin_carga_lleva_los_suyos_en_las_tres_hojas`, `…_r2_la_consulta_trae_tipo_tipo_res_y_cod_del_recurso`; lógica pura en `…_comentarios_del_mes_con_etiqueta_sin_vacios` y `…_grupos_mes_en_la_primera_fila_tambien_sin_carga` |
| 4 · combinadas y A-H iguales; «SIN CARGA» solo gana la I | `test_f087_el_resto_de_columnas_no_cambia`, `test_f045_r21_…`, `…_r2_sin_carga_…` (H = «SIN CARGA») |

## Cambios requeridos de la review 2: estado
1. **Etiqueta del mes en el Excel real: RESUELTO** en `f3f861c`, en la fuente (repositorio). La prueba
   pasa por la ruta real.
2. **`acceptance`: RESUELTO** por el líder en `17e5ec5`. Hay un criterio 3 nuevo para los del mes, y el 4
   matiza la fila «SIN CARGA».

Observaciones de la review 2:
- a) Recogida: misma etiqueta `tipo_res or tipo` en los dos tipos de comentario, por decisión del líder.
  Está en la acceptance.
- b) Recogida: el export lee siempre `del_periodo`.
- c) Recogida y decidida: el Excel saca todas las filas guardadas, por el «deben salir siempre».
- d) Corregida en el informe: 8 tests más 3.

## Observaciones (no bloquean; recoger antes de integrar)
1. **El informe del implementer tiene números de rondas distintas.** «Salida de `init.sh`» y la tabla
   «Evidencias» siguen con los de la ronda 1: HEAD `47cfa99`, cobertura 22/22, impl 118 y api 1957. La
   línea final ya trae los de la ronda 2: 30/30 y 191. Hay que dejar la tabla con los vigentes. Los de
   esta pasada son 30/30, api 1960 y raíz 2344/47.
2. **Para la prueba local del humano** (efecto de la observación c): una cantidad del mes guardada de
   un vinculado que ya no está en las líneas del trabajador sale en el Excel y no en la app. Conviene
   enseñárselo al humano al mirar la columna I.
3. El doble `_Sesion` de `test_f069_r3_lecturas_…` sigue devolviendo tuplas de 2, y la consulta ya pide
   5 columnas. Pasa porque `*rv` las absorbe. Migrarlo a un doble como `_SesionFiel` lo haría fiel, sin
   prisa.

## Historial
- **Review 2** (pasada completa hasta `d73579f`): CHANGES_REQUESTED, ciclo 1 de 2. La etiqueta de los
  comentarios del mes no llegaba al Excel real: `_a_importe` dejaba `tipo` y `cod` en `None`, y los
  tests montaban `ImporteMes` a mano (verde falso). Además faltaba la `acceptance` del cambio de
  `human_review`. Hubo cuatro observaciones (a-d).
- **Review 1** (express, pasada única, hasta `5d57b37`): APPROVED, con tres observaciones (ARCHITECTURE
  l. 79, nota obsoleta en `current.md`, Ruff I001), recogidas en `0c7c907`.

## Automejora (propuesta, no aplicada)
- Se mantiene la de la review 2 para C4: si un test monta a mano una entidad que en producción sale de un
  repositorio, comprobar que el mapeo real (`_a_*`) rellena los campos que el test usa.
- Nueva, para `docs/CONVENTIONS.md` (tests) de este proyecto: un doble de `Session` de SQLAlchemy se
  construye desde `stmt.column_descriptions`, como `_SesionFiel`, y no con tuplas fijas. Así sigue a la
  consulta cuando esta gana o pierde columnas.
