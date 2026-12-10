<!-- progress/spec_F-088.md -->
# F-088 · Resumen de la spec (spec-author, 2026-12-10, rehecha el mismo día)

Spec: `specs/F-088-incidencias-registro-excel/`, en la rama
`feature/F-088-incidencias-registro-excel` (worktree `../porcentajes-f088`).
**Rehecha el 2026-12-10** por el cambio del humano: «en lugar de botón, que
descargue el excel automáticamente en la carpeta descargas, en el momento de
registrar» y «además exporta todo lo que ha registrado, no solo
incidencias». La primera versión (botón en el modal, solo incidencias) queda
sustituida. Rigor **`estandar`** (design §0, con la nota de que ahora se toca
`registroEjecutar`, aunque la escritura no cambia). Toca **api y front**; ni
transfer ni Sigrid. Cruza la frontera solo en el contrato documentado:
endpoint interno nuevo `POST …/registro/enviado.xlsx`, solo para el front
(`docs/INTEGRACION.md` §5 y `azure-apps/dedicacion.md`, T8). F-088 sigue en
**`todo`**: el paso a `spec_ready` lo hace el líder.

## Lo que se propone

- Al pulsar «Registrar» en el modal, el front lanza **antes** de `ejecutar`, y
  sin esperarla, la petición del Excel con lo que tiene el modal (`registro.pf`
  recortado y las casillas que viajan a `ejecutar`). La api genera el libro y
  el navegador lo guarda **solo**, en su carpeta de descargas por defecto
  (normalmente «Descargas»; la web no puede forzar la carpeta).
- Si el Excel falla, aviso y nada más: el registro sigue igual (R4, R6).
- **Requisito duro (R4, R9)**: el Excel no llama al transfer ni a Sigrid, no
  repite el preflight ni escribe en PostgreSQL; `ejecutar` sale con el cuerpo
  de hoy y su desenlace no cambia.
- Libro con dos hojas: «Incidencias» (lo que pide atención) y «Se envía a
  registrar» (todas las líneas de trabajadores y vinculados con qué se hará,
  las `CI*` de vacaciones y bajas, los cierres de racha y las sobrantes, con
  la confirmación marcada). Título con fecha y hora de Madrid: «lo pedido, no
  el resultado en Sigrid».
- **F-073**: F-088 le quita la descarga de un Excel en cada registro; F-073 se
  queda con el resultado real (lo escrito, omitido o fallido), la nube, el
  informe guardado y el segundo plano (design §8).

## Decisiones (design §10)

| Dn | Pregunta | Recomendado | Estado |
|---|---|---|---|
| D1 | Cuándo se descarga | (a) al pulsar «Registrar», con lo del modal, sin esperar a `ejecutar` | **Decidida (a)**, humano 2026-12-10 («a») |
| D2 | Organización | (a) dos hojas: «Incidencias» y «Se envía a registrar» | abierta |
| D3 | ¿Va lo que se escribe sin problemas? | (a) sí, en «Se envía a registrar» | abierta (ya pedido por el humano) |
| D4 | Columnas | (a) 13 en «Se envía a registrar» y 12 en «Incidencias» | abierta |
| D5 | Quién genera el Excel | (a) la api (openpyxl) | abierta |
| D6 | De dónde salen los datos | (a) lo que tiene el modal; sin relanzar nada | abierta |
| D7 | Nombre del fichero | (a) `registro_sigrid_AAAAMM_empN_AAAAMMDD-HHMMSS.xlsx`, hora de Madrid en la api (`zoneinfo` + `tzdata`, dependencia nueva de la api) | abierta |

## Riesgos que conviene que vea el humano

- Algún navegador puede pedir permiso la primera vez para descargas
  automáticas (llega segundos después del clic): lo comprueba la MANUAL T9.
- El Excel es lo pedido, no lo escrito: una línea «Se escribe» con un
  conflicto sin confirmar acabará pendiente (sale «sin confirmar»).
- Ahora van todas las `CI*` (bajas incluidas) con nombre: el fichero sale de
  la app y se queda en el equipo.

## Entorno

Worktree `C:\Users\pgris\PycharmProjects\porcentajes-f088` con cuatro
*junctions* sin versionar a los venv de la copia principal (`.venv` y los de
api, front y transfer); quitarlas con `rmdir` antes de borrar el worktree.
F-088 no tiene `branch` en `harness/features.json`: hasta que el líder lo
ponga, `init.sh` no asocia esta rama a la feature (puertas de tamaño,
cobertura y carril en N/A).
