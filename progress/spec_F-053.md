<!-- progress/spec_F-053.md -->
# F-053 · Informe del spec-author (2026-12-04)

Spec en `specs/F-053-delegados-gastos-generales/` (rama
`feature/F-053-delegados-gastos-generales`, worktree `porcentajes-f053`):
`requirements.md` R1-R29 (150 líneas), `design.md` (239), `tasks.md` T1-T19
y M1-M6. Exploración en `progress/explore_F-053.md` (§1-§5 primera pasada,
§6 segunda, tras la respuesta del humano). No se ha tocado `features.json`
ni `current.md`, ni se ha ejecutado `init.sh`.

## Segunda versión (2026-12-04): decisiones del humano aplicadas

Respuesta del humano: «f53 d1, el empleado tiene categoria delegado. d2
investiga en sigrid. d3 b. d5 b. a lo demas».

- **D1 (b)**: delegado = recurso con tipo de `auxrestip` en `DELEGADO_TIPOS`
  (hoy `99`, «DELEGADO», exactamente los dos). Se usa el **código** y no la
  `categoria` que manda la api: el código es único (40 de 40), la
  descripción es editable y la api la manda tal como quedó en el último
  sync; el transfer ya lee `res` en `horas_de_recursos`, así que el código
  entra en esa lectura sin petición nueva. Configurable.
- **D3 (b)**: el transfer crea el parte de delegación del año si falta. Alta
  nueva (`stmts_crear_parte_delegacion`, design §6.7), distinta de la de
  `partes`, que no se toca: cabecera como `PT26/00109` (obra GG y su centro,
  `hmo.mes` 12, `con.fec` 31/12, En registro, descripción del ajuste),
  código `PT<AA>/NNNNN` de `siguiente_cod_pt`, `hmo.synckey`
  `porcentajes:delegacion:A`; condición con bloqueo (código libre y ningún
  parte de delegación de esa obra y año, por marca o `synckey`, en cualquier
  estado y mes), relectura, un reintento y «varios ⇒ ambiguo, no escribir».
  En pruebas lo crea en la 0404. Está en Frontera y Riesgos.
- **D5 (b)**: sin partida de delegación, Regla C (aviso «sin partida» a
  confirmar) y `paride = 0` en el parte de delegación.
- **D4, D6-D16 (a)**, con D13 ajustada: la prueba crea el parte de la 0404
  (ya no hace falta crearlo a mano; desaparece la antigua M1).
- Tabla §9 con «Decidido» = 2026-12-04 y la cita en todas menos D2.

## Decisión que sigue abierta: D2 (cómo se reconoce el parte)

Lo que dice Sigrid (exploración §6.2): en toda la base solo un parte de
trabajo lleva «DELEGACI» en la descripción, `PT26/00109`; no lo hubo en 2024
ni en 2025. Comparada columna a columna con los mensuales de GG, su
cabecera **solo** difiere en la descripción, el color `con.ico` (puesto a
mano) y la fecha de modificación: el mes 12 y la fecha 31/12 los tienen
también los mensuales de diciembre, y un parte recién creado no tiene
líneas de otras obras.

- (a) **recomendada**: obra GG + `hmo.ano` + marca `COSTE DELEGACI` en
  `con.res`, en cualquier mes; y la `hmo.synckey` del alta también en la
  condición de no duplicar.
- (b) (a) más mes 12 y fecha 31/12: no distingue más y, si Administración lo
  crea en otro mes, el transfer haría un segundo.
- (c) solo la `synckey` del alta: no reconoce `PT26/00109`.
- (d) por tener líneas de otras obras: no reconoce uno recién creado.
- (e) el color: puesto a mano.

Con Administración solo queda confirmar que **no cambiará la descripción**
del parte del año (si la cambia, el transfer crearía otro).

## Frontera

Sí: el transfer **crea** una cabecera de parte al año en la obra GG (escritura
nueva de cabeceras en producción) y escribe y edita líneas en el parte de
delegación; añade variables al transfer. Documento:
`azure-apps/dedicacion.md` (§1, §3, §7, §8), en commit aparte al desplegar.
Aviso a `partes` (lo da el humano): un alta de parte nueva que no es la suya,
y su copia de `estado_parte.py` tendría el riesgo de diciembre en GG si
alguna vez escribe allí (hoy no).

## Fallo de hoy, independiente de F-053

En diciembre de 2026 el único parte En registro de GG es `PT26/00109`: las
líneas normales de GG de diciembre caerían ahí. Lo cubre R22; mientras no se
despliegue, M6 (que Administración cree antes el mensual de diciembre).
