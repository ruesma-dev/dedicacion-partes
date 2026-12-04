<!-- specs/F-053-delegados-gastos-generales/design.md -->
# F-053 · Diseño

## 0. Nivel de rigor

**`critico`**. Disparador 2 de «Niveles de rigor» (`CHECKPOINTS.md`): escribe
en producción (Sigrid, base `ruesma`, transfer en modo real desde el
2026-10-01) en un parte que mantiene Administración a mano (`PT26/00109`).
También el 1: las líneas llevan importe (`tot`) y entran en el asiento
analítico del parte. Datos en `progress/explore_F-053.md`.

## 1. Servicios, límite y contrato

- **`dedicacion-transfer`**, la única pluma: decide quién es delegado (con las
  horas que ya lee), a qué parte va, qué partida vale y qué propone.
- **`dedicacion-api`**: solo acepta `delegacion` como método de propuesta
  guardada (`registro_sigrid.es_metodo_de_propuesta`). Las líneas siguen
  viajando por obra; el transfer las desvía. Sin columna ni ruta nueva.
- **`dedicacion-front`**: solo el rótulo del método (`rotuloOrigen`).
- **Contrato api ↔ transfer**: sin claves nuevas. Cambia el contenido: un
  valor nuevo de `partida_metodo` y motivos nuevos en `omitidas`.
- Nada de esto pertenece a otro servicio: es registrar en Sigrid el % que ya
  se captura. No se propone extraer nada.
- Despliegue: transfer → api → front; tras el transfer, la cola recalcula las
  propuestas de los delegados (D6, tasks M6).

## 2. Ficheros a crear

| Ruta | Qué |
|---|---|
| `services/dedicacion-transfer/application/services/delegacion.py` | Reglas puras (§5) |
| `services/dedicacion-transfer/tests/test_f053_reglas.py` | R1-R3, R5, R6, R9, R11, R21 sobre `delegacion.py` |
| `services/dedicacion-transfer/tests/test_f053_cliente.py` | R7, R10, R22 sobre el SQL y el mapeo del cliente (`_read` sustituido) |
| `services/dedicacion-transfer/tests/test_f053_pipeline.py` | R4-R6, R10-R11, R13-R21, R23-R24 con `ClienteFalso` |
| `services/dedicacion-transfer/tests/test_f053_propuesta.py` | R8, R9, R13 en `proponer` y `propuesta-lote` |
| `services/dedicacion-api/tests/test_f053_metodo.py` | R12 (api) |

## 3. Ficheros a modificar

| Ruta (bajo `services/dedicacion-transfer/` salvo que diga otra) | Qué cambia |
|---|---|
| `config/settings.py` y `.env.example` | §4 |
| `domain/models/registro_models.py` | `ParteSigrid.res` (opcional, `None`); `PartidaValida.caa_cod` (opcional); `LineaSigrid.obride`, `ano`, `mes` (opcionales); `AccionLinea.delegado: bool = False` y `destino` admite `"delegacion"` |
| `infrastructure/sigrid/sigrid_write_client.py` | §6 |
| `application/services/lecturas_lote.py` | La lectura de partes de delegación, una por lote (R7); las de §6 con sus columnas nuevas |
| `application/pipelines/registro_pipeline.py` | §7 |
| `application/pipelines/registro_vinculados.py` | El vinculado toma el parte, la obra y el alcance de su titular (§7.4) |
| `application/services/partida_definida.py` | Delegado sin definida ⇒ motivo propio, no Regla C (R11) |
| `application/services/porcentajes_existentes.py`, `reglas_obra_cero.py` | Nada si §6.4 traduce bien; solo si un test de R22 lo pide |
| `prueba_escritura_porcentajes.py` | `preflight`/`ejecutar`/`verificar` con `--obra X --recurso N [--porcentaje P]`: una línea de ese recurso (tasks M3-M4) |
| `README.md` | Remite a `#regla-delegacion` |
| `tests/test_f002_fuente_unica.py` | Ancla `#regla-delegacion` en la lista |
| `services/dedicacion-api/application/registro_sigrid.py` | `delegacion` en `es_metodo_de_propuesta` (R12) |
| `services/dedicacion-front/static/js/app.js` | `delegacion: "partida de delegación"` en `rotuloOrigen` (R12) |
| `docs/ARCHITECTURE.md` | Regla 27 `#regla-delegacion`; una línea en `#regla-analitica`, `#regla-partida`, `#regla-obra-cero` y `#regla-traer-sigrid` que remite a ella; tabla de accesos |
| `docs/INTEGRACION.md` | Variables nuevas del transfer |
| `azure-apps/dedicacion.md` (otro repo) | R26, §10 |

## 4. Configuración (transfer)

| Variable | Defecto | Qué |
|---|---|---|
| `DELEGADO_HORAS` | `MDEL` | Horas `M*` de delegado, separadas por comas; vacía = F-053 apagada (R2) |
| `DELEGACION_OBRA_COD` | `GG` | Obra del parte de delegación (en la empresa de la línea) |
| `DELEGACION_PARTE_MARCA` | `(COSTE DELEGACION)` | Texto que lleva su `con.res`; se compara en mayúsculas y sin tildes |
| `DELEGACION_PARTIDAS` | `CP.7,CP.07` | Códigos de la partida de delegación (`normalize_code`) |
| `DELEGACION_SUBCUENTA` | `CP0007` | Subcuenta de su cuenta (`obrparpar.caaide`) |

Validación al arrancar (R3): con horas, obra y marca no vacías; con al menos
un código o la subcuenta. Ningún valor es secreto.

## 5. `application/services/delegacion.py` (puro, sin E/S)

- `es_delegado(hora_cod: str | None, horas: frozenset[str]) -> bool` (R1).
- `es_parte_de_delegacion(res: str | None, marca: str) -> bool`: contiene la
  marca, mayúsculas y sin tildes.
- `sin_partes_de_delegacion(partes: list[ParteSigrid], marca) -> list`: lo
  que se pasa a `elegir_parte` para las líneas normales (R21).
- `parte_de_delegacion(partes_del_ano, ano, *, marca, est_registro)
  -> ParteDestino | str`: el único En registro con la marca, o el motivo
  (falta, cerrado, ambiguo) (R5, R6). Los cerrados se publican en
  `ParteDestino.cerrados` como hace `elegir_parte`.
- `es_partida_de_delegacion(p: PartidaValida, codigos, subcuenta) -> bool`:
  hoja activa y (código normalizado en `codigos` o subcuenta de `caa_cod` =
  `subcuenta`) (D4).
- `partida_de_delegacion(nodos, cuentas, codigos, subcuenta)
  -> Propuesta | str`: la única hoja activa que cumple lo anterior, con
  método `delegacion` y `origen` = su código; si no, el motivo (R8, R9).
- Constantes de motivo: `MOTIVO_SIN_PARTE`, `MOTIVO_PARTE_AMBIGUO`,
  `MOTIVO_SIN_PARTIDA`, `MOTIVO_PARTIDA_NO_DELEGACION`, `MOTIVO_SIN_MENSUAL`.

Se reutilizan `cuenta_analitica.subcuenta` y `text_match.normalize_code`
(solo se importan; las copias no cambian): no se reescriben.

## 6. Cliente de Sigrid (`sigrid_write_client.py`)

Todas parametrizadas, solo `SELECT`; `truncated` sigue siendo error.

1. `partes_del_periodo` y `partes_de_periodos`: añaden `con.res AS res`
   (→ `ParteSigrid.res`). Sin otro cambio de filtro.
2. **Nueva** `partes_de_delegacion(pares: Iterable[tuple[int, int]],
   obras: dict[int, int]) -> dict[tuple[int, int], list[ParteSigrid]]`:
   para cada (empresa, año), los partes de trabajo de obra de la obra de
   delegación de esa empresa con `hmo.ano` = año (todos los meses y estados,
   con `res`). Una lectura (`IN` sobre obras y años). La marca se filtra en
   Python (§5), no en SQL: así el acento no depende de la intercalación.
   La obra de delegación se busca con `obra_por_codigo` (código y empresa,
   `#regla-empresa`); sin ella, las líneas de delegado se omiten (R5).
3. `validar_partidas`: añade `pc.cod AS caacod` (`LEFT JOIN con pc ON pc.ide =
   p.caaide AND ISNULL(p.caaide,0) <> 0`) → `PartidaValida.caa_cod` (R10).
4. `lineas_mensuales_del_periodo` (traer y sobrantes, R22): las líneas de un
   parte con la marca se toman por `h.ano`/`h.mes` y con la obra
   `h.obride` (y su `con.cod`); las demás, como hoy. La marca viaja como
   parámetro `LIKE ?` sobre `con.res`, con el valor de §4 tal cual (la
   descripción real no lleva tilde; lo vigila un test con la de
   `PT26/00109`). La obra de pruebas sigue contando aparte como hoy.
5. `lineas_del_parte` y `lineas_de_partes`: añaden `hmores.obride`,
   `hmores.ano`, `hmores.mes` (→ `LineaSigrid`), para filtrar el parte de
   delegación por obra y mes (R18).
6. `stmt_insert_linea` **no cambia**: ya separa `hmoide` de la obra y escribe
   `ano`/`mes` de la acción. `stmts_crear_parte` **no se toca** (copia de
   `partes`).

## 7. Pipeline (`registro_pipeline.py`)

### 7.1 Marcar (pasos 3-4)

Tras `ReglasPorcentajes.decidir`, `a.delegado = es_delegado(a.hora_codigo, …)`
para cada acción `escribir` de obra normal, postventa o VAR. Sin delegados en
la petición, ningún paso de abajo lee nada más (R2, R7).

### 7.2 Partida (paso 4)

- Delegado con definida: vale si `validar_partidas` la da en la obra de
  registro (en VAR, la obra VAR; en postventa, la de postventa: R13) y
  `es_partida_de_delegacion`. Si no, `partida_no_valida` con
  `MOTIVO_PARTIDA_NO_DELEGACION`, nombrando la partida (R10). La línea VAR
  de un delegado no exige `var_paride` (D10).
- Delegado sin definida: omitida con `MOTIVO_SIN_PARTIDA` (R11); no entra en
  el paso 6 bis.

### 7.3 Parte (paso 5)

- Una lectura `partes_de_delegacion` para los (empresa, año) de los
  delegados (R7); en pruebas, la obra es la de pruebas (R24).
- El delegado va a `parte_de_delegacion(...)`; si es un motivo, se omite
  (R5, R6). Su `ParteDestino` va con `obra_cod` = el de la obra de delegación
  y se reutiliza para todas las líneas de ese año (una entrada en `partes`).
- Los no delegados: `elegir_parte(sin_partes_de_delegacion(...))` (R21). Si
  descartar deja el periodo sin En registro **y** lo descartado tenía uno En
  registro, no se calcula código nuevo ni se intenta el alta: se omiten con
  `MOTIVO_SIN_MENSUAL` (D11). Lo mismo en `poner_a_cero.py` y en el lote.

### 7.4 Idempotencia, conflictos y capacidad (pasos 6-7 bis)

- Paso 6 sin cambios (global, R17).
- Lo leído del parte de delegación se filtra a `obride` = obra de registro y
  `ano`/`mes` = los de la línea, y se suma a las líneas de los partes del
  periodo de esa obra; con ese conjunto corren `campos_identidad`,
  `emparejar_ceros`, el pisado y `evaluar_capacidad` sin cambiar su código
  (R18-R20). El cerrado es el de `parte.cerrados`.
- Vinculados (`registro_vinculados.py`): el parte, la obra y ese mismo
  conjunto de líneas son los de su titular (R15).

### 7.5 Escritura (pasos 9-10)

- Paso 9: nunca crea un parte de delegación (R5); `_crear_parte` no se
  llama para `destino == "delegacion"`.
- Paso 10: `stmt_insert_linea(hmoide = parte de delegación, obra = obra de
  registro, ano/mes de la línea, …)`; las ediciones con la guarda de
  `#regla-cero`. `posiciones_de_partes` lee el parte de delegación como un
  parte más (`#regla-orden`: «cada parte, aparte»).
- La traza (`escritas`, `parte_cod`) lleva el código del parte de
  delegación; la api lo guarda como cualquier otro.

### 7.6 Propuesta (`proponer`)

Si alguna línea normal es de un recurso con hora de delegado (una lectura de
`horas_de_recursos` solo si `DELEGADO_HORAS` no está vacío), su propuesta es
`partida_de_delegacion` sobre el catálogo que ya se lee y
`cuentas_del_presupuesto` (una lectura, solo si hay delegados) (R8, R9).
Sus vinculados reciben la del titular por el paso `titular` de hoy.

## 8. Lo que NO se toca

- `estado_parte.py`, `cuenta_analitica.py`, `partida_catalog.py`,
  `partida_matcher.py`, `text_match.py`: copias de `partes`.
- `stmts_crear_parte` (idéntica a la de `partes`) y cualquier `UPDATE` de
  `con`/`hmo`.
- `orm_models.py` y el esquema de PostgreSQL; la lógica de `app.js`.
- Incidencias (`reglas_incidencias.py`, `rachas.py`): como hoy (R23, D16).
- Lo metido a mano de enero-octubre: solo se edita si alguien registra ese
  mes y confirma el pisado (R19, D15).

## 9. Decisiones

| Decisión | Opciones | Recomendado | Decidido |
|---|---|---|---|
| D1 Cómo se reconoce a un delegado | (a) su hora `M*` está en `DELEGADO_HORAS` (`MDEL`; solo A y B la tienen); (b) tipo de recurso «DELEGADO» (`auxrestip` 99); (c) lista de `res.ide` en configuración | (a) | |
| D2 Cómo se reconoce el parte | (a) obra `GG` + año (`hmo.ano`) + marca en la descripción; (b) código del parte por año en configuración (`PT26/00109`); (c) obra + año + mes 12 | (a) | |
| D3 Quién crea el parte del año siguiente | (a) Administración, como en 2026; sin él, las líneas se omiten con motivo; (b) el transfer, con un alta nueva (distinta de la de `partes`) | (a) | |
| D4 Qué es la partida de delegación | (a) hoja activa con código `CP.7`/`CP.07` **o** cuenta `CP0007`, única; (b) solo el código (falla la 0699, que la llama `03.07`); (c) solo la cuenta (falla la 0654-B, sin cuenta) | (a) | |
| D5 Obra sin partida de delegación (hoy solo GG) | (a) omitir con motivo; (b) aviso «sin partida» a confirmar, `paride = 0`; (c) registrar como hoy, en el parte de la obra | (a) | |
| D6 Partida: propuesta o fija | (a) propuesta `delegacion` en la celda; al registrar, la definida tiene que ser de delegación (otra elegida se omite y se corrige); (b) fija en el transfer, ignorando la elegida (lo registrado no sería lo que enseña la celda) | (a) | |
| D7 Unidades | (a) `can` = % sobre 1 (0,20), como P3 y como las 822 líneas a mano; (b) `can` = % (20) | (a) | |
| D8 `tex` de la línea | (a) el de siempre: comentario o vacío (en pruebas, la marca); (b) el nombre del mes en mayúsculas si no hay comentario, como Administración | (a) | |
| D9 Alcance de pisado y capacidad | (a) partes del periodo de la obra + líneas del parte de delegación con esa obra y mes; (b) solo el parte de delegación | (a) | |
| D10 Delegado en una entrada VAR o en postventa | (a) la partida de delegación de la obra de registro (VAR o postventa): hay una línea a mano en `VAR.CP0007`; (b) omitirla con motivo | (a) | |
| D11 GG en diciembre para los demás | (a) descartar el parte de delegación; sin otro En registro, omitir con motivo («falta el parte mensual»), sin alta; (b) cambiar el alta protegida para que lo ignore (se separa de la de `partes`) | (a) | |
| D12 Traer de Sigrid y sobrantes | (a) leer el parte de delegación por mes y obra de la línea (traer trae los repartos de enero-octubre; sobrantes ve lo de cada mes); (b) solo excluirlo (los delegados ni se traen ni tienen sobrantes) | (a) | |
| D13 Cómo se prueba | (a) en un parte de delegación de la obra de pruebas, que el humano crea una vez en Sigrid (0404, 31/12/2026, marca en la descripción); (b) en el parte mensual de la 0404 (no prueba la elección del parte); (c) en `PT26/00109` con `PRUEBA-PORC` (toca el parte real) | (a) | |
| D14 Lo registrado antes de F-053 | (a) «ya registrada» se queda donde esté, sin moverla; antes de desplegar se comprueba que no hay ninguna (hoy, ninguna) y no se registra a los delegados hasta entonces; (b) moverla de parte (`UPDATE` de `hmoide`) | (a) | |
| D15 Lo metido a mano (enero-octubre, sin `synckey`) | (a) no se toca salvo que se registre ese mes desde la plataforma: pisado a confirmar (edita en su sitio); (b) adoptarlo poniéndole nuestra `synckey` | (a) | |
| D16 Incidencias de un delegado | (a) como hoy, en el parte de su obra (fuera de F-053); (b) también al parte de delegación, como la de julio a mano | (a) | |

Necesitan a Administración (correo del 2026-12-01; Dir. Admón. dijo que «lo
explicará»): D2, D3, D5, D8, D10 y D16.

## 10. Frontera

**¿Cruza la frontera del proyecto? Sí.**

- **Sigrid** (recurso compartido): el transfer escribe y edita líneas en el
  parte anual de delegación de la obra GG, que mantiene Administración, con
  `hmores.obride` distinta de la del parte; lee los partes de GG del año, la
  cuenta de las partidas que valida y, para traer y sobrantes, las líneas de
  ese parte por su mes. Nunca toca cabeceras ni borra.
- **Variables nuevas** del transfer (§4), sin secretos.
- **Documento**: `C:\Users\pgris\PycharmProjects\azure-apps\dedicacion.md`
  (§1 fila `sigrid-api`, §3 variables, §7 «Si tocan algo de otros»: que
  Administración no cree el parte del año, que cambie su descripción o la
  cierre; §8 modo pruebas). `pull --rebase`, commit aparte, push del humano.
- **Aviso a `partes`** (lo da el humano): su copia de `estado_parte.py`
  elegiría `PT26/00109` para GG en diciembre si alguna vez escribe allí; hoy
  no escribe en GG (ninguna `synckey partes:`).

## 11. Riesgos y alternativas descartadas

- **Diciembre de 2026 en GG** (R21) es un fallo de hoy, no de F-053: si se
  registra diciembre de GG antes de desplegar, esas líneas caen en
  `PT26/00109`. Mitigación manual: que Administración cree el mensual de
  diciembre antes (tasks M7).
- Cambiar `elegir_parte` o el alta: descartado, son copia de `partes`.
- Partida fija como VAR: descartada en D6 (b).
- Leer el presupuesto en el preflight: descartado; basta la lectura por
  `ide` con la cuenta (F-074 la quitó por lenta).
