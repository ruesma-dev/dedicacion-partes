<!-- progress/review_F-089.md -->
Revisión completa (pasada 1) · review principal · `276b93d..8fe41c1`

# F-089 · Review principal, pasada 1

- **Veredicto:** APPROVED
- **Rigor:** `estandar` (declarado): C1-C5, fase RED, cobertura ≥ 80 % y
  mutación informativa (su campaña va después; no bloquea).
- **Alcance:** producción, solo `application/envio_registro.py` de la api;
  tests, `test_f089_excel_origen_y_parte.py` (nuevo) y tres de
  `test_f088_envio_registro.py`; `ARCHITECTURE.md`, README de la api y una
  frase en R16 de F-088. `ef06eed` (M1 y tags de F-088), mirado aparte.

## La regla de la Parte frente al transfer

- **Leído.** `_parte_accion` (`envio_registro.py:421-451`) sigue `parte_de`
  (`registro_pipeline.py:1106`): delegado ⇒ `partes_deleg[ano]`; los demás ⇒
  obra de destino + año + mes. `partes` solo lleva mensuales de
  `destino_normal` y `destino_pv` más los de delegación, y
  `_parte_nuevo_o_del_periodo` pone en `obra_cod` el código de esa obra. Es el
  mismo cruce por código que usa el propio transfer al escribir
  (`por_parte`, `:1632`). Por eso «el que no es de `obra_destino`» es el de
  postventa.
- **Comprobado por máquina.** He corrido la suite del transfer con un plugin
  en mi scratchpad que, en cada `preflight`, serializa con el
  `_respuesta_preflight` real, recorta a las claves que manda el front
  (`CLAVES_PF_OBRA`) y compara la Parte de la api con la del transfer.
  **1105 acciones, 1 discrepancia**:

  | | real | pruebas |
  |---|---|---|
  | `escribir` obra / postventa / delegado | 110 / 4 / 47 | 633 / 31 / 2 |
  | `ya_registrado` obra / delegado | 5 / 3 | 47 / 0 |
  | `omitir` obra / postventa / delegado | 44 / 14 / 16 | 98 / 51 / 0 |

  La discrepancia es una de postventa **omitida en pruebas** porque no se
  encontró la obra de postventa: la api pone el parte de la `0404` y mi
  referencia, vacío. No es un parte equivocado: en pruebas no hay otra obra de
  destino. En modo real, cero.
- **Respaldo a `obra_destino` en postventa** (decisión 2): correcto. En real
  solo se llega a él si la línea no se omite y no hay otro mensual, y el paso 5
  deja parte a toda `escribir` (o la omite). Con dos candidatos, vacía.
- **`es_postventa` manda sobre `destino`** en la omitida antes de resolver
  (decisión 3): igual que `_destino` de `reglas_obra_cero.py:52`.

## Los dobles

Son los de F-088: `_accion`, `_parte` y `_vinculado` están atados por `ast` a
los dataclasses del transfer (`test_f088_r20_los_dobles_…`). `obra_destino`
coincide con `asdict(ObraEntrada)` (`ide`, `codigo`, `nombre`, `empresa`), y
`_obra` no tiene guarda propia, pero el cruce de arriba usa la serialización
real: no hay verde falso como el de la pasada 1 de F-088. Las cuatro claves
que la regla lee de la obra viajan desde el front.

## El test de los textos y roturas a mano

En una copia del scratchpad (árbol real intacto), 20 roturas, **las 20 caen
por un test que no es el fallo fijo de la copia** (`r24`, que busca `docs/`,
no copiados):

- `app.js` (6): texto cambiado, clave añadida, clave quitada, otras comillas,
  otra unión de método y origen, función renombrada; y `TEXTOS_ORIGEN` (2):
  texto cambiado, clave quitada ⇒ las 8 tiran `…_los_textos_son_los_de_app_js`.
- `_origen` sin el origen (1) y `_parte_accion` / hoja «Incidencias» (11):
  sin año en cada rama, sin mes, sin excluir delegación, sin `es_postventa`,
  sin modo pruebas, las dos variantes del respaldo, primer candidato en vez de
  único, delegado ignorado, Parte fija vacía ⇒ caen.

## Decisión 4 (rótulo en omitidas y en VAR): procede

El `acceptance` dice «en cada acción y vinculado, lo mismo que el modal
(`rotuloOrigen`…)» y da **una sola** condición de vacía: sin `partida_metodo`.
El texto es el de esa función; que el modal no lo pinte en esas filas es de su
maquetación (VAR como estilo «partida fija»; la omitida, con el motivo). No
engaña: la omitida por su partida (`_no_valida`) sale sin método, luego vacía;
con método solo quedan las que ya la tenían resuelta (parte cerrado, ya
registrada), y ese origen es cierto. Basta con decirlo en la PARADA 2.

## Checkpoints

- **C1** [x] `bash harness/init.sh` tal cual (lo pedido), en `8fe41c1`: exit
  0, «ENTORNO LISTO», cero `[KO]`; raíz `2344 passed, 47 skipped` (25:33), sin
  flakies. Los tres servicios salieron **por caché**, así que los he ejecutado
  aparte y enteros: api `2054 passed`, front `850 passed`, transfer
  `2364 passed`. [x] Ficheros base.
- **C2** [x] Una activa (`F-089`). [x] Rama correcta. [x] `current.md`
  describe la feature (observación 3). [x] No cierra ninguna.
- **C3** [x] Solo `application/`, sin infraestructura. [x] Ruta en la primera
  línea. [x] Sin `print`, TODO, secretos ni dependencias. [x] Las tres
  trampas: no toca la escala del %; la postventa va a su obra; no escribe.
  Límite de servicio: los textos quedan en api y front, es lo que pide el
  `acceptance`, con test que los ata.
- **C3 bis** N/A: no toca `docs/referencia/`. **C3 ter** [x] «arregla los 2
  defectos» lleva fecha y origen; lo demás se presenta como del líder.
- **C3 quater** N/A: no cambia endpoint, cuerpo ni nombre; `dedicacion.md`
  (§5) no describe estas columnas.
- **C4** [x] Cada criterio con test (tabla). [x] Sin red ni BBDD. [x] Sin
  MANUAL prevista, y consta. [x] Dobles comparados por máquina.
- **C4 bis** [x] Rigor declarado. [x] Fase RED: reproducida por mí con el
  código de `276b93d` en una copia: `21 failed, 1 passed` (10 de r2 y 11 de
  r3), con las trazas del informe. [x] Cobertura 100,0 % (22/22). [x]
  «Evidencias» completa; su fila de mutantes remite a la campaña. Mutación,
  RM1-RM7 y supervivientes: N/A por nivel (informativa); sus totales, al
  resumen final. Capa e2e: N/A (`CAPA E2E: N/A`, ningún servicio la declara).
- **C5** [x] Commits `F-089 T1`-`T3`; `tasks.md` N/A (`sdd: false`). [x]
  Árbol limpio. [x] `features.json` coherente (`in_review`, `rigor`, `branch`).
  [x] Informe del implementer en 112/220.

## Cobertura de los `acceptance`

| Criterio | Test |
|---|---|
| 1 · `init.sh` en verde | C1 |
| 2 · Origen como el modal | `test_f089_r2_origen_de_accion_y_vinculado_como_el_modal` (10 casos) |
| 2 · Mismos textos que `app.js` | `test_f089_r2_los_textos_son_los_de_app_js` |
| 3 · Delegado y otro que no | `test_f089_r3_un_delegado_y_otro_que_no_lo_es_cada_uno_el_suyo` |
| 3 · Obra y postventa | `test_f089_r3_lineas_de_obra_y_de_postventa_cada_una_el_suyo` |
| 3 · Año y mes; vacía si ninguno | `…_el_parte_es_el_de_su_ano_y_mes`, `…_si_ninguno_casa_vacia_…`, `…_postventa_dudosa_vacia` |
| 3 · Pruebas y las dos hojas | `…_modo_pruebas_…`; `_partes_de` compara las dos hojas en cada caso |

## `ef06eed`

Coherente: mismos tags en los tres ficheros; T9 `[x]`, con lo no probado dicho.

## Observaciones (ninguna bloquea)

1. **Para el humano · «Ya estaba registrada» y partes cerrados.** La Parte es
   la del periodo a la que iría la línea, no aquella en la que ya vive: si su
   parte está cerrado, sale el nuevo, que puede no existir todavía
   (`existe: false`, código previsto) ni llegar a crearse. Pasa 1 vez en la
   suite del transfer. Cumple el `acceptance` al pie de la letra, es lo que el
   transfer publica y ya pasaba antes; el `pf` no trae el parte real de una
   acción, así que arreglarlo toca el transfer. Decir en la PARADA 2.
2. El transfer sí **publica** `obra_postventa`; la recorta el front
   (`CLAVES_PF_OBRA`). Mandarla quitaría la deducción. Nada que hacer ahora.
3. `current.md`, entrada de F-089: dice «EN REVIEW» y, al final, «queda pasar
   a review». Quitar esa frase al mover el estado; y en `history.md` (F-088)
   los hallazgos siguen «por decidir»: ya los decidió el humano.
4. `infra/imagenes.json`: el `digest` no cambia con el tag desde hace varios
   despliegues. Viene de antes; no es de esta feature.
