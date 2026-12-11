<!-- README.md -->
# dedicacion-api

Backend del registro mensual de **% de dedicación por trabajador y obra**
(sustituye a `Plantilla_Dedicacion_Ruesma_vXX.xlsx`). FastAPI + PostgreSQL,
arquitectura hexagonal, maestros sincronizados desde Sigrid vía `sigrid-api`.

## Arranque local

```
copy .env.example .env    (rellenar credenciales)
pip install -r requirements.txt
python main.py            (crea la BBDD "dedicacion" si no existe, puerto 8090)
```

**Arranca siempre por `python main.py`.** El esquema se pone al día ahí y solo
ahí: `main.py` crea las tablas que faltan y añade a las que ya existen las
columnas que declara `infrastructure/db/orm_models.py`, derivando el DDL con
`infrastructure/db/esquema.py` y registrando en el log cuántas sentencias
aplicó (contra una base al día, cero). Construir la app (`build_app`) **no
toca la base de datos**, así que apuntar `uvicorn` directamente a la app se
salta esa puesta al día. El mecanismo solo añade columnas: cualquier otro
cambio de esquema es una migración que escribe una persona.

## Endpoints (prefijo /api/v1)

| Método | Ruta | Uso |
|---|---|---|
| GET  | /health | Estado del servicio |
| GET  | /sync/preview | Ver qué devolverán las consultas de Sigrid (sin persistir) |
| POST | /sync | Sincronizar empleados activos, obras y el catálogo de empresas (`auxemp`) |
| GET  | /empresas | Empresas del selector: nombre de Sigrid, `de_baja` y la por defecto |
| GET/POST | /periodos | Listar / crear-obtener periodo (idempotente) |
| POST | /periodos/{a}/{m}/cerrar · /reabrir | Estado del periodo |
| POST | /periodos/{a}/{m}/copiar-anterior | Rellena SIN CARGA con el último periodo con datos |
| GET  | /periodos/{a}/{m}/cuadrante | Trabajadores + líneas + estados + resumen; encola las propuestas pendientes de un periodo abierto y publica `propuestas_en_curso` (F-055) |
| GET  | /periodos/{a}/{m}/propuestas | Propuestas guardadas de las líneas automáticas y si quedan en curso (F-055, `docs/ARCHITECTURE.md#regla-partida`); solo lee |
| PUT  | /periodos/{a}/{m}/trabajadores/{ide}/asignaciones | Sustitución atómica de las líneas |
| POST | /periodos/{a}/{m}/trabajadores/{ide}/deshacer | Deshacer (multi-nivel, con auditoría) |
| POST | /periodos/{a}/{m}/trabajadores/{ide}/copiar-anterior | Repetir mes anterior de un trabajador |
| GET  | /periodos/{a}/{m}/trabajadores/{ide}/partidas?obra_ide=&es_postventa= | Selector de partida de una línea: catálogo con su mayor, propuesta, elegida y botón preelegido, que calcula el transfer (`docs/ARCHITECTURE.md#regla-partida`); 502 si no responde |
| PUT  | /periodos/{a}/{m}/trabajadores/{ide}/partida | Cambiar la partida elegida de una línea (`null` = automática), con evento deshacible |
| POST | /periodos/{a}/{m}/completar | Completar al 100 % en una obra a un lote de trabajadores (`docs/ARCHITECTURE.md#regla-completar`); no toca Sigrid |
| (las seis escrituras) | asignaciones, partida, deshacer, copiar-anterior ×2, completar | Encolan las propuestas pendientes de los trabajadores escritos y publican `propuestas_en_curso` (F-055) |
| GET  | /periodos/{a}/{m}/export.xlsx | Excel con el modelo de negocio: Obras y Postventa agrupadas por trabajador (combinadas, bandas y línea gruesa), cada una solo con sus líneas y con el total y el estado de esa parte (sin línea agregada de la otra; quien no tiene nada de una parte no sale en su pestaña), y Detalle con todas las líneas y el total de cada trabajador, la postventa intercalada; columna Comentarios en las tres hojas con los comentarios de la línea y de sus vinculados y, en la primera fila de cada trabajador, los de sus cantidades del mes (F-087); convenio Postv- |
| POST | /periodos/{a}/{m}/registro/enviado.xlsx | Excel de lo que el modal «Registrar en Sigrid» manda a registrar (`{preflight, pisar_claves, cero_claves}`), con las hojas Incidencias y Se envía a registrar, nombre `registro_sigrid_AAAAMM_empN_AAAAMMDD-HHMMSS.xlsx` (hora de Madrid); solo para el front; no escribe ni llama al transfer ni a Sigrid; 422 si el cuerpo no vale (F-088); «Origen de la partida» dice lo del modal y la Parte de cada trabajador es solo la suya: el de delegación de su año o el mensual de su obra de destino, vacía si ninguno casa (F-089) |

## Pendiente de decidir con datos reales

- Filtro de obras "no cerradas": la consulta de `config/config.yaml` trae hoy
  todas las obras con su `con.est`; usar `GET /sync/preview` (campo
  `obras.por_estado`) para ver la codificación real y ajustar el `WHERE`.
- Consulta de empleados activos: basada en último `emphis.fecbaj = 0`;
  validar el total contra nóminas (~156) con el mismo preview.
