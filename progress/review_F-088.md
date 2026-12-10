<!-- progress/review_F-088.md -->
Revisión completa (pasada 1) · review principal · HEAD revisado `b8fd24f`

# F-088 · Review principal

- **Veredicto:** CHANGES_REQUESTED
- **Rigor:** `estandar` (declarado): C1-C5, fase RED, cobertura ≥ 80 % y
  mutación informativa (la lanza el líder después).
- **Motivo:** el doble de las líneas `CI*` no tiene la forma que publica el
  transfer y da un verde falso en R13 (el patrón de F-087), y el rastro de
  `features.json` y `current.md`. Producción cumple los requisitos duros.

## Requisitos duros

1. **Excel sin transfer, Sigrid, preflight ni escritura:** cumple. La ruta
   no toca `registro_sigrid`; el caso solo hace tres lecturas SELECT
   (periodo, trabajadores e incidencias), y `SqlAlchemyUnitOfWork.__exit__`
   no hace `commit`. Lo prueban `_sin_tocar_nada` y el estático de R9.
2. **`ejecutar` igual con el Excel bien, mal o colgado:** cumple. La matriz
   R4 (4 × 3) corre el `registroEjecutar` real en node, y
   `descargarExcelRegistro` nunca rechaza.
3. **Front sin lógica:** cumple. `pfParaExportar` solo recorta, y todo lo
   demás lo decide la api. 4. **R23:** cumple, el diff solo añade tests.

## Contraste con la serialización real

Un `pf` hecho con los dataclasses reales y `_respuesta_preflight(pf, True)`
del transfer, pasado por `validar_cuerpo`, las filas y el libro de la api
(scripts en el scratchpad), valida y da filas correctas, salvo en esto:

- `incidencias` no es `asdict(AccionIncidencia)`: se publica solo
  `CLAVES_INCIDENCIA` (más `fec_antes` y `ajena`), en
  `dedicacion-transfer/interface_adapters/api/app.py:310-323`. Faltan
  `recurso_ide` y `destino`. Con datos reales, una incidencia que no es del
  mes sale con **Trabajador vacío**, no con el nombre que da por bueno
  `test_f088_r13_incidencias_agrupadas_por_id_y_cierres` (línea 295), y
  toda fila `CI*` sale con **Destino vacío**, no «Obra».
- `cierres_racha` se publica sin `_CIERRE_PRIVADO`, y el doble `_cierre` sí
  trae esas claves. `acciones` trae `clave`, y el doble `_accion` no.

## Checkpoints

- **C1** [x] `ARNES_SIN_CACHE=1 bash harness/init.sh`: verde, exit 0, ningún `[KO]` y sin caché (raíz 2344 passed y 47 skipped; api 2021, front 850 y transfer 2364 passed).
  [x] Existen los ficheros base.
- **C2** [x] Una activa (`['F-088']`). [x] Cogida por prioridad (única
  `todo` con prioridad 1). [x] Está en la rama de la feature.
  [ ] `current.md`: la MANUAL M1 no lleva su comando exacto, solo remite a
  `tasks.md` T9 (cambio 3). [x] No toca ninguna `done`.
- **C3** [x] Hexagonal: filas y caso en `application/`, libro en
  `infrastructure/excel/` (importa hacia dentro), ruta en
  `interface_adapters`. [x] Primera línea con la ruta en los `.py` y en
  `app.js`. [x] Sin `print`, `console.log` ni TODO; la única dependencia
  nueva es `tzdata`, que prevé el design §3 (D7). [x] Las tres trampas:
  no hay conversión de escala (el `can` va sobre 1 y se pinta como
  fracción con `%`), postventa solo se rotula, y no hay escrituras nuevas.
- **C3 bis** N/A (no toca `docs/referencia/`). **C3 ter** [x] D1-D7 fechadas.
- **C3 quater** (frontera «sí»): [x] `9528210` solo toca `dedicacion.md`,
  [x] en un commit aparte y citado, [x] sin push, [x] fiel a la §9.
- **C4** [ ] Todos los requisitos tienen test y pasan, pero R13 y R19 se
  prueban sobre un doble con claves que el transfer no manda, contra R20 y
  `CONVENTIONS.md` («Tests») (cambio 1). [x] Sin red ni BBDD.
  [ ] MANUAL con su comando exacto (cambio 3). [x] Los métodos de
  `_UowFalsa` y `_Registro` existen en `SqlAlchemyUnitOfWork` y
  `RegistroSigrid`.
- **C4 bis** [x] Rigor declarado. [x] Fase RED con trazas reales de T1-T6.
  [x] `PUERTA COBERTURA` OK: 100,0 % (398/398). [x] Evidencias: los cuatro números y la fila «Capa
  e2e». La mutación (totales, RM1-RM7, workers) es N/A por nivel: en
  `estandar` es informativa y el líder la lanza después de esta review.
  La capa e2e es N/A (`CAPA E2E: N/A`, ningún servicio la declara).
  C4 ter es N/A (no hay `rutas_sensibles.json`).
- **C5** [x] `tasks.md`: T1-T8, T10 y T11 `[x]`; T9 es MANUAL del humano.
  Los commits van por tarea, con T5-T6 y T7-T8 juntos y explicados.
  [x] Árbol limpio. [ ] `features.json`: el `title` y `acceptance[1]` de
  F-088 siguen diciendo «un botón […] con las incidencias», y eso
  contradice R7, D1 y D3 aprobados (también en `BACKLOG.md`) (cambio 2).

## Cobertura requisito → test

| R | Test(s) `test_f088_…` |
|---|---|
| R1-R7 (front) | `r1_r2_…[2]`, `r1_sin_empresa…`; `r3_*` (3); `r4_ejecutar_no_espera…`, `r4_el_desenlace…[12]`; `r5_*` (2); `r6_*` (4); `r7_el_pie_sigue…` |
| R8-R10 (ruta) | `r8_*` (7); `r9_…` + `_sin_tocar_nada` en todas; `r10_cuerpo_malo…[17]`, `r10_claves_desconocidas…`, `r10_periodo_inexistente_404` |
| R11-R20 (filas) | `r11_*` (2), `r12`, `r13_*` (3), `r14_*` (2), `r15_*` (2), `r16`, `r17_a…j`, `r17_nada…`, `r18_*` (2), `r19_*` (2), `r20_*` (5) |
| R21-R24 | `r21_*` (2), `r22_*` (2); R23 por el diff (solo altas); `r24_el_endpoint…` |

## Decisiones 1-8 del implementer

Las ocho valen frente a la spec. 1. La guarda `typeof` y el `try/catch` dejan intactos los arneses de
   antes.
2. Validar antes de abrir la `uow` es lo que pide T4.
3. El `NamedTuple` con `pruebas` es un desvío menor y está declarado.
4. La fila `CI*` sigue R13; la Parte, sacada de sus líneas, es un añadido
   inocuo.
5. Las `rachas` van solo a (h).
6. El orden de los vinculados cumple R17, que solo fija el orden por obra.
7. El 422 ante una no-lista es más estricto que R10, pero coherente.
8. El `revokeObjectURL` inmediato está en el design §6 (observación 2).

## Cambios requeridos

1. **`services/dedicacion-api/tests/test_f088_envio_registro.py:113-127`
   (`_linea_inc`)**:
   - Que tenga la forma que publica `_con_incidencias`: solo
     `CLAVES_INCIDENCIA`, más `fec_antes` solo en `editar` y `ajena` solo
     si es verdadera. Corregir también su docstring.
   - Quitar `recurso_ide=` en las líneas 270, 272 y 274, y reescribir la
     aserción de la 295 con lo que sale de verdad.
   - En `application/envio_registro.py`, dejar de leer `recurso_ide` de las
     líneas `CI*` (líneas 360-361) y `destino` (líneas 449 y 551): nunca
     llegan. Así Trabajador sale vacío en una incidencia ajena al mes y
     Destino vacío en las `CI*`. Si se quiere otra fuente para esas
     columnas, eso cambia la spec: lo deciden el líder y el humano.
   - Para cumplir R20 en la misma pasada: `_cierre` (línea 139) sin las
     claves de `_CIERRE_PRIVADO`, y `_accion` (línea 50) con `clave`.
2. **`harness/features.json`, F-088 (líder)**: el `title` y `acceptance[1]`
   deben decir lo aprobado (Excel automático al pulsar «Registrar», sin
   botón, con lo que se manda y sus incidencias). `init.sh` regenera
   `BACKLOG.md`.
3. **`progress/current.md` (líder)**: la entrada de F-088 debe llevar la
   MANUAL M1 con su comando exacto, como en `tasks.md` T9 (modo pruebas,
   `prueba_escritura_porcentajes.py estado --ano A --mes M` y dónde se
   anota el resultado).

## Observaciones (no bloquean; que no se queden en «anotado»)

1. **Para el humano:** con datos reales, la columna **Parte** de las
   acciones de trabajador sale siempre vacía (`AccionLinea` no tiene
   `parte_cod`). El parte viaja en `obra.partes[].cod`, pero tomarlo de ahí
   cambia R16.
2. M1: anotar el navegador y si pidió permiso. Si no descarga, el primer
   sospechoso es el `revokeObjectURL` inmediato.
3. Tipos raros dentro de un elemento válido (`registros: 5`, `id: [1]`)
   dan 500 y no 422. Fuera de R10, y el front nunca los manda.
4. La ruta no recibe el `usuario` que pone el design §5. No se usa.

**Automejora (propuesta, no aplicada):** en `docs/CONVENTIONS.md`
(«Tests»), añadir que la forma real es la que **publica** el adaptador del
productor, no el `asdict` de su dataclass: si filtra claves
(`CLAVES_INCIDENCIA`, `_CIERRE_PRIVADO`), el doble se toma de él.
