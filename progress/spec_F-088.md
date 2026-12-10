<!-- progress/spec_F-088.md -->
# F-088 · Resumen de la spec (spec-author, 2026-12-10)

Spec: `specs/F-088-incidencias-registro-excel/` (requirements 150 máx., design
250 máx., tasks T1-T10), en la rama `feature/F-088-incidencias-registro-excel`
(worktree `../porcentajes-f088`). Rigor **`estandar`**, confirmado: ningún
disparador de `CHECKPOINTS.md` (informe de solo lectura; no escribe en Sigrid
ni en PostgreSQL). Toca **api y front**; ni transfer ni Sigrid. Cruza la
frontera solo en el contrato documentado: endpoint interno nuevo, solo para el
front (`docs/INTEGRACION.md` §5 y `azure-apps/dedicacion.md`, T7). F-088
queda en **`todo`**: el paso a `spec_ready` lo hace el líder.

## Lo que se propone (con la (a) de cada Dn)

- Botón «Exportar incidencias (Excel)» en el pie del modal «Registrar en
  Sigrid», a la izquierda de «Cancelar».
- Al pulsarlo, el front manda a la api **lo que el modal ya tiene**
  (`registro.pf`, recortado sin el catálogo de partidas, y las casillas
  marcadas) en `POST /api/v1/periodos/{a}/{m}/registro/incidencias.xlsx`. La
  api clasifica las incidencias, pone nombres leyendo PostgreSQL (solo
  lectura) y devuelve el libro, que el front descarga. El modal sigue abierto.
- **Requisito duro (R4, R10)**: ni el front ni la api llaman a
  `preflight`/`ejecutar`, al transfer ni a Sigrid; la api no hace `commit`.
- Libro: hoja «Incidencias», título «… antes de registrar: aún no se ha
  escrito nada en Sigrid» y 12 columnas (Obra, Nombre obra, Trabajador,
  Vinculado, Destino, Tipo, %, Cód. hora, Partida, Parte, Motivo, Confirmada).

## Hallazgos que pesan en las decisiones

- **Tras «Registrar» no queda modal**: `registroEjecutar` lo cierra y solo
  enseña un aviso con recuentos. Un botón «al terminar» (D1 b) exige cambiar
  ese flujo, y tras un corte del proxy no hay resultado; lo escrito y lo
  omitido de cada registro es el informe de F-073.
- **El preflight de la api no es inocuo**: llama al lote del transfer (lee
  Sigrid; minutos en un mes grande) y escribe en PostgreSQL
  (`_borrar_no_validas`). Por eso D6 (a): exportar lo que el modal ya tiene.
- **«Incidencia» es ambigua aquí**: en la app son las rachas `CI*`
  (vacaciones, bajas). D2 (a) entiende «lo que pide atención» y, de las `CI*`,
  solo las que no se escriben; D2 (b) las metería todas (más datos personales
  en el fichero, design §7).
- El `pf` de un mes entero trae `partidas_obra` (catálogo de cada obra): el
  front lo recorta antes de mandarlo (R3).

## Decisiones abiertas para el humano (design §10)

| Dn | Pregunta | Recomendado |
|---|---|---|
| D1 | Dónde está el botón | (a) solo en la previsualización |
| D2 | Qué es «incidencia» | (a) lo que pide atención (R12) |
| D3 | ¿Incluye lo que se escribe sin problemas? | (a) no |
| D4 | Columnas | (a) las 12 |
| D5 | Quién genera el Excel | (a) la api (openpyxl) |
| D6 | De dónde salen los datos | (a) lo que tiene el modal; sin relanzar nada |
| D7 | Nombre y título | (a) `incidencias_registro_AAAAMM_empN.xlsx`, sin hora |

## Entorno

Worktree `C:\Users\pgris\PycharmProjects\porcentajes-f088` con cuatro
*junctions* sin versionar a los venv de la copia principal (`.venv` y los de
api, front y transfer); quitarlas con `rmdir` antes de borrar el worktree.
