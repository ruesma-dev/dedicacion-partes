<!-- specs/F-053-delegados-gastos-generales/design.md -->
# F-053 · Diseño

## 0. Nivel de rigor

**`critico`**. Disparador 2 de «Niveles de rigor» (`CHECKPOINTS.md`): escribe
en producción (Sigrid, base `ruesma`, transfer en modo real desde el
2026-10-01) en un parte que mantiene Administración (`PT26/00109`) y **crea
cabeceras de parte** (`con` + `hmo`) con un alta nueva (D3). También el 1: las
líneas llevan importe y entran en el asiento analítico. Datos en
`progress/explore_F-053.md`.

## 1. Servicios, límite y contrato

- **`dedicacion-transfer`**, la única pluma: decide quién es delegado, a qué
  parte va (y lo crea si falta), qué partida vale y qué propone.
- **`dedicacion-api`**: solo acepta `delegacion` como método de propuesta
  guardada (`registro_sigrid.es_metodo_de_propuesta`). Las líneas siguen
  viajando por obra; el transfer las desvía. Sin columna ni ruta nueva.
- **`dedicacion-front`**: solo el rótulo del método (`rotuloOrigen`).
- **Contrato api ↔ transfer**: sin claves nuevas; un valor nuevo de
  `partida_metodo`, motivos nuevos y el parte de delegación en `partes`.
- Nada pertenece a otro servicio. Despliegue: transfer → api → front.

## 2. Ficheros a crear

| Ruta | Qué |
|---|---|
| `services/dedicacion-transfer/application/services/delegacion.py` | Reglas puras (§5) |
| `services/dedicacion-transfer/tests/test_f053_reglas.py` | R1-R3, R8, R11, R22 sobre `delegacion.py` y los ajustes |
| `services/dedicacion-transfer/tests/test_f053_cliente.py` | R1, R5-R7, R9, R12, R20, R23: SQL y mapeo (`_read`/`escribir` sustituidos) |
| `services/dedicacion-transfer/tests/test_f053_pipeline.py` | R4-R8, R12-R13, R15-R22, R24-R25 con `ClienteFalso` |
| `services/dedicacion-transfer/tests/test_f053_propuesta.py` | R10, R11, R15 en `proponer` y `propuesta-lote` |
| `services/dedicacion-api/tests/test_f053_metodo.py` | R14 (api) |

## 3. Ficheros a modificar

| Ruta (bajo `services/dedicacion-transfer/` salvo que diga otra) | Qué cambia |
|---|---|
| `config/settings.py` y `.env.example` | §4 |
| `domain/models/registro_models.py` | Opcionales: `HoraRecurso.tipo_cod`, `ParteSigrid.res`, `PartidaValida.caa_cod`, `LineaSigrid.obride/ano/mes`, `AccionLinea.delegado`; `destino` admite `"delegacion"` |
| `infrastructure/sigrid/sigrid_write_client.py` | §6 |
| `application/services/lecturas_lote.py` | Partes de delegación una vez por lote (R9), actualizados tras un alta |
| `application/pipelines/registro_pipeline.py` | §7 |
| `application/pipelines/registro_vinculados.py` | El vinculado toma el parte, la obra y el alcance de su titular |
| `application/services/porcentajes_existentes.py`, `reglas_obra_cero.py` | Nada si §6.5 traduce bien; solo si un test de R23 lo pide |
| `prueba_escritura_porcentajes.py` | Fase de solo lectura `delegacion --ano A`; `--obra X --recurso N [--porcentaje P]` en `preflight`/`ejecutar`/`verificar` |
| `README.md`, `tests/test_f002_fuente_unica.py` | Remiten a / anclan `#regla-delegacion` |
| `services/dedicacion-api/application/registro_sigrid.py` | `delegacion` en `es_metodo_de_propuesta` (R14) |
| `services/dedicacion-front/static/js/app.js` | `delegacion: "partida de delegación"` en `rotuloOrigen` |
| `docs/ARCHITECTURE.md` | Regla 27 `#regla-delegacion`; remisiones en `#regla-analitica`, `#regla-partida`, `#regla-sin-partida`, `#regla-obra-cero`, `#regla-traer-sigrid`; tabla de accesos |
| `docs/INTEGRACION.md`; `azure-apps/dedicacion.md` (otro repo) | Variables, lecturas, escrituras y alta nuevas (§10) |

## 4. Configuración (transfer)

| Variable | Defecto | Qué |
|---|---|---|
| `DELEGADO_TIPOS` | `99` | Códigos de `auxrestip` de delegado, por comas; vacía = F-053 apagada (R2) |
| `DELEGACION_OBRA_COD` | `GG` | Obra del parte de delegación, en la empresa de la línea |
| `DELEGACION_PARTE_MARCA` | `COSTE DELEGACI` | Lo que reconoce el parte en `con.res` (D2). Sin la letra acentuada: casa «DELEGACION» y «DELEGACIÓN» con la intercalación `CI_AS` |
| `DELEGACION_PARTE_DESCRIPCION` | `Parte GASTOS GENERALES (COSTE DELEGACION)` | La del parte que crea el transfer (la de `PT26/00109`); debe contener la marca (R3, R7) |
| `DELEGACION_PARTIDAS` | `CP.7,CP.07` | Códigos de la partida de delegación (`text_match.normalize_code`) |
| `DELEGACION_SUBCUENTA` | `CP0007` | Subcuenta de su cuenta (`obrparpar.caaide`) |

Validación al arrancar (R3). Ningún valor es secreto.

**Por qué el código del tipo y no la `categoria` de la api** (D1): `cod` es
único en `auxrestip` (40 de 40) y no se edita como la descripción; la api
manda `tip.res` (la descripción) tal como quedó en el último sync, y el
transfer ya hace `LEFT JOIN res` en `horas_de_recursos`: el código entra en
esa misma lectura, sin petición nueva y sin depender del sync.

## 5. `application/services/delegacion.py` (puro)

- `es_delegado(tipo_cod, tipos) -> bool` (R1).
- `es_parte_de_delegacion(res, marca) -> bool`: contiene la marca, en
  mayúsculas y sin tildes (las dos).
- `sin_partes_de_delegacion(partes, marca)`: lo que se pasa a
  `elegir_parte` para las líneas normales (R22).
- `parte_de_delegacion(partes_del_ano, ano, *, marca, est_registro)
  -> ParteDestino | str`: el único con la marca; En registro → destino;
  ninguno → `ParteDestino(existe=False)` (se crea, R5); cerrado o varios →
  motivo (R8).
- `es_partida_de_delegacion(p: PartidaValida, codigos, subcuenta)` y
  `partida_de_delegacion(nodos, cuentas, codigos, subcuenta) -> Propuesta |
  str`: hoja activa con el código o la subcuenta, única; método
  `delegacion`, `origen` = su código (R10-R12).
- Motivos: `MOTIVO_PARTE_CERRADO_DELEG`, `MOTIVO_PARTE_AMBIGUO`,
  `MOTIVO_SIN_PARTIDA_DELEG`, `MOTIVO_PARTIDA_NO_DELEGACION`,
  `MOTIVO_SIN_MENSUAL`, `AVISO_ALTA_DELEGACION`.

Reutiliza `cuenta_analitica.subcuenta` y `text_match.normalize_code` (solo
se importan; las copias no cambian).

## 6. Cliente de Sigrid (`sigrid_write_client.py`)

Parametrizado; `truncated` es error.

1. `horas_de_recursos`: `LEFT JOIN auxrestip t ON t.ide = res.restipide`,
   `t.cod AS tipocod` → `HoraRecurso.tipo_cod` (R1). Misma lectura.
2. `partes_del_periodo` y `partes_de_periodos`: añaden `con.res AS res`.
3. **Nueva** `partes_de_delegacion(pares) -> dict[(obra_ide, ano),
   list[ParteSigrid]]`: los partes de trabajo de obra (sin recurso) de esas
   obras con `hmo.ano` en esos años, todos los meses y estados, con `res` y
   `hmo.synckey`. Una lectura (`IN`). La marca se filtra en Python (§5).
4. `validar_partidas`: `pc.cod AS caacod` (`LEFT JOIN con pc ON pc.ide =
   p.caaide AND ISNULL(p.caaide,0) <> 0`) → `PartidaValida.caa_cod` (R12).
5. `lineas_mensuales_del_periodo` (R23): las líneas de un parte con
   `con.res LIKE ?` (`%marca%`) se toman por `h.ano/h.mes` y con la obra
   `h.obride` (y su código); las demás, como hoy.
6. `lineas_del_parte` y `lineas_de_partes`: añaden `hmores.obride`,
   `hmores.ano`, `hmores.mes` (R20).
7. **Nueva** `stmts_crear_parte_delegacion(*, obra, ano, cod, desc, marca,
   synckey) -> list[dict]` (R5, R6), en un solo lote (una transacción):
   - `INSERT INTO con (ide, emp, tip, est, cod, res, fec)` con `MAX(ide)+1`
     bajo `UPDLOCK, HOLDLOCK`, `est` En registro, `fec` = `A1231`, **solo si**
     el código está libre en la empresa y tipo **y** no existe (con bloqueo)
     un `hmo` sin recurso de esa obra y `ano` A cuyo `con` sea del tipo y
     tenga `res LIKE ?` (la marca) **o** `hmo.synckey = ?` (en cualquier
     estado y mes). Las condiciones, fuera del agregado, como en F-037 D17.
   - `INSERT INTO hmo (ide, cenide, obride, ano, mes, reside, cenmul,
     synckey)` = (el del `con`, centro de la obra, obra, A, **12**, 0, 0,
     `porcentajes:delegacion:A`), colgado por `cod`, `tip` y `emp`, solo si
     ese `con` aún no tiene `hmo`.
   - Escribe lo que `PT26/00109` tiene distinto de cero (exploración §6.2),
     salvo `con.ico` (un color puesto a mano). `stmts_crear_parte` (copia de
     `partes`) **no se toca**.
8. `stmt_insert_linea` **no cambia**: ya separa `hmoide` de la obra.

## 7. Pipeline (`registro_pipeline.py`)

**7.1 Marcar (pasos 3-4).** Tras `decidir`, `a.delegado = es_delegado(...)`
con el `tipo_cod` de las horas del recurso, para cada acción `escribir` de
obra normal, postventa o VAR. Sin delegados, ningún paso lee nada más (R2).

**7.2 Partida (paso 4).** Definida: vale si `validar_partidas` la da en la
obra de registro (VAR o postventa: esa obra, R15; la VAR no exige
`var_paride`) y `es_partida_de_delegacion`; si no, `partida_no_valida`
nombrándola (R12). Sin definida: la Regla C de siempre (paso 6 bis); la
confirmada se escribe con `paride = 0` en el parte de delegación (R13).

**7.3 Parte (paso 5).** Una lectura `partes_de_delegacion` para las obras de
delegación (la de pruebas en modo pruebas, R25) y los años de los delegados
(R9). Cada delegado va a `parte_de_delegacion(...)`: destino, alta pendiente
(`existe=False`, código de `siguiente_cod_pt(A, empresa)`, aviso
`AVISO_ALTA_DELEGACION`) o motivo (R8). Una entrada en `partes` por (obra de
delegación, año), compartida por sus líneas. Los no delegados:
`elegir_parte(sin_partes_de_delegacion(...))`; si lo descartado tenía el
único En registro, se omiten con `MOTIVO_SIN_MENSUAL`, sin alta (R22).
También en `poner_a_cero.py` y en el lote.

**7.4 Idempotencia, conflictos y capacidad (6-7 bis).** Paso 6 sin cambios
(R19). Lo leído del parte de delegación se filtra a `obride` = obra de
registro y `ano/mes` de la línea y se suma a las líneas de los partes del
periodo de esa obra; con ese conjunto corren sin cambios `campos_identidad`,
`emparejar_ceros`, el pisado y `evaluar_capacidad` (R20, R21). Vinculados,
igual que su titular (R17).

**7.5 Escritura (9-10).** Paso 9: si el parte de delegación no existe,
`_crear_parte_delegacion` (§6.7) con la descripción del ajuste (en pruebas,
más la marca de pruebas, como `_crear_parte`); relee con
`partes_de_delegacion` y usa el único que haya; si no, **un** reintento con
otro código; si tampoco, falla sin insertar líneas (R6); varios → ambiguo,
sin escribir (R8). El lote actualiza su caché. Paso 10:
`stmt_insert_linea(hmoide = parte de delegación, obra = obra de registro,
ano/mes de la línea, …)`; ediciones con la guarda de `#regla-cero`; `pos`
por `#regla-orden` («cada parte, aparte»).

**7.6 Propuesta (`proponer`).** Con `DELEGADO_TIPOS` no vacío, una lectura de
`horas_de_recursos` para saber quién es delegado; para ellos,
`partida_de_delegacion` sobre el catálogo que ya se lee y
`cuentas_del_presupuesto` (una lectura, solo si hay delegados) (R10, R11).
Sus vinculados reciben la del titular por el paso `titular` de hoy.

## 8. Lo que NO se toca

- `estado_parte.py`, `cuenta_analitica.py`, `partida_catalog.py`,
  `partida_matcher.py`, `text_match.py`: copias de `partes`.
- `stmts_crear_parte` (idéntica a la de `partes`) y cualquier `UPDATE` de
  `con`/`hmo`: una cabecera existente nunca se modifica (R18).
- `orm_models.py`, el esquema de PostgreSQL y la lógica de `app.js`.
- Incidencias (`reglas_incidencias.py`, `rachas.py`): como hoy (R24).
- Lo metido a mano: solo se edita con un pisado confirmado (R21).

## 9. Decisiones

| Decisión | Opciones | Recomendado | Decidido |
|---|---|---|---|
| D1 Cómo se reconoce a un delegado | (a) hora `MDEL`; (b) su categoría, tipo de recurso «DELEGADO»: código `99` de `auxrestip`, leído en `horas_de_recursos` (§4); (c) lista de `res.ide` | (a) | 2026-12-04, humano: «d1, el empleado tiene categoria delegado» → (b), por el código del tipo |
| D2 Cómo se reconoce el parte (exploración §6.2) | (a) obra GG + `hmo.ano` + marca «COSTE DELEGACI» en `con.res`, en cualquier mes: la descripción es lo único que lo distingue y el que crea el transfer lleva la misma; (b) (a) más `hmo.mes` 12 y `con.fec` 31/12: no distingue más (los mensuales de diciembre y el de retenciones de 2023 también) y, si Administración lo crea en otro mes, el transfer haría un segundo; (c) solo la `hmo.synckey` que pone el alta: `PT26/00109` no la tiene; (d) por tener líneas de otras obras: un parte recién creado no tiene ninguna; (e) el color `con.ico`: puesto a mano | (a), con la `synckey` del alta también en la condición de no duplicar (§6.7) | 2026-12-04, humano: «ok» a la recomendación → (a) |
| D2 bis Reconocer también por `hmo.synckey` el parte que crea el transfer (review B2) | (a) marca **o** `synckey porcentajes:delegacion:A`; (b) solo la marca (renombrado ⇒ obra sin registrar) | (a) | 2026-12-05, humano: «ok» a la PARADA 2 con (a) recomendada |
| D3 Quién crea el parte del año siguiente | (a) Administración; (b) el transfer, con un alta nueva distinta de la de `partes` (§6.7) | (a) | 2026-12-04, humano: «d3 b» → (b) |
| D4 Qué es la partida de delegación | (a) hoja activa con código `CP.7`/`CP.07` o cuenta `CP0007`, única; (b) solo el código (falla la 0699); (c) solo la cuenta (falla la 0654-B) | (a) | 2026-12-04, humano: «a lo demas» → (a) |
| D5 Obra sin partida de delegación (hoy solo GG) | (a) omitir con motivo; (b) aviso «sin partida» a confirmar, `paride = 0`; (c) registrar como hoy | (a) | 2026-12-04, humano: «d5 b» → (b) |
| D6 Partida: propuesta o fija | (a) propuesta `delegacion`; al registrar, la definida tiene que ser de delegación; (b) fija, ignorando la elegida | (a) | 2026-12-04, «a lo demas» → (a) |
| D7 Unidades | (a) `can` = % sobre 1 (0,20); (b) `can` = % (20) | (a) | 2026-12-04, «a lo demas» → (a) |
| D8 `tex` de la línea | (a) el de siempre; (b) el nombre del mes | (a) | 2026-12-04, «a lo demas» → (a) |
| D9 Alcance de pisado y capacidad | (a) partes del periodo de la obra + parte de delegación con esa obra y mes; (b) solo el parte de delegación | (a) | 2026-12-04, «a lo demas» → (a) |
| D10 Delegado en VAR o postventa | (a) la partida de delegación de la obra de registro; (b) omitir | (a) | 2026-12-04, «a lo demas» → (a) |
| D11 GG en diciembre para los demás | (a) descartar el parte de delegación; sin otro En registro, omitir con motivo, sin alta; (b) cambiar el alta de `partes` | (a) | 2026-12-04, «a lo demas» → (a) |
| D12 Traer de Sigrid y sobrantes | (a) leer el parte de delegación por mes y obra de la línea; (b) solo excluirlo | (a) | 2026-12-04, «a lo demas» → (a) |
| D13 Cómo se prueba | (a) en un parte de delegación de la 0404, que ahora **crea el transfer** en la prueba (D3 b); (b) en el mensual de la 0404; (c) en `PT26/00109` | (a) | 2026-12-04, «a lo demas» → (a), ajustada a D3 (b) |
| D14 Lo registrado antes de F-053 | (a) no se mueve; antes de desplegar se comprueba que no hay nada; (b) moverlo | (a) | 2026-12-04, «a lo demas» → (a) |
| D15 Lo metido a mano | (a) solo con pisado confirmado; (b) adoptarlo con nuestra `synckey` | (a) | 2026-12-04, «a lo demas» → (a) |
| D16 Incidencias de un delegado | (a) como hoy; (b) al parte de delegación | (a) | 2026-12-04, «a lo demas» → (a) |

Todas decididas. Pendiente con dueño (el humano, MANUAL M4 y «⚠»): que
Administración confirme que no cambiará la descripción del parte (D2).

## 10. Frontera

**¿Cruza la frontera del proyecto? Sí.**

- **Sigrid** (compartido): el transfer **crea** una cabecera de parte al año
  (`con` + `hmo`, alta condicional nueva) en la obra GG y escribe y edita
  líneas en el parte de delegación, con `hmores.obride` distinta de la del
  parte; lee los partes de GG del año, el tipo de recurso, la cuenta de las
  partidas que valida y las líneas de ese parte por su mes.
- **Variables nuevas** del transfer (§4), sin secretos.
- **Documento**: `C:\Users\pgris\PycharmProjects\azure-apps\dedicacion.md`
  (§1 fila `sigrid-api`, §3 variables, §7: el alta anual, que Administración
  cambie la descripción o cierre el parte, y diciembre en GG; §8 modo
  pruebas). `pull --rebase`, commit aparte, push del humano.
- **Aviso a `partes`** (lo da el humano): hay un alta de parte nueva que no es
  la suya, y su copia de `estado_parte.py` elegiría el parte de delegación
  para GG en diciembre si alguna vez escribe allí (hoy no).

## 11. Riesgos

- **Alta de cabeceras en producción** (D3): un fallo deja un parte vacío o,
  peor, dos. Mitigación: condición con bloqueo sobre la marca **y** la
  `synckey`, relectura, un solo reintento y «varios ⇒ no escribir»; prueba en
  la 0404 antes (M2-M3).
- **Que Administración cambie la descripción**: el transfer no lo reconoce y
  crea otro (la `synckey` solo protege los suyos). Va a §7 de `dedicacion.md`.
- **Diciembre en GG** (R22): cada año el parte de delegación vive en el mes
  12 de GG; sin mensual de diciembre, las líneas normales se omiten hasta que
  Administración lo cree (M6). Hoy ya pasaría (cae en `PT26/00109`).
- Descartado: cambiar `elegir_parte` o `stmts_crear_parte` (copias de
  `partes`); partida fija (D6 b); leer el presupuesto en el preflight.
