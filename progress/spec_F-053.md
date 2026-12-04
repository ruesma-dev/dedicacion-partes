<!-- progress/spec_F-053.md -->
# F-053 · Informe del spec-author (2026-12-04)

Spec en `specs/F-053-delegados-gastos-generales/` (rama
`feature/F-053-delegados-gastos-generales`, worktree `porcentajes-f053`):
`requirements.md` R1-R28 (150 líneas), `design.md` (246), `tasks.md` T1-T18
y M1-M7. Exploración en `progress/explore_F-053.md` (primer criterio de
aceptación). **16 decisiones abiertas** (design §9); no se ha tocado
`features.json` ni `current.md`, ni se ha ejecutado `init.sh`.

## Lo que dice la exploración (solo lectura en Sigrid, 2026-12-04)

- `PT26/00109` (obra GG, `hmo` 12/2026, En registro): 822 líneas de enero a
  octubre, todas a mano y sin `synckey`, de los dos delegados y sus ocho
  vinculados. Cada línea: obra y centro de su obra, partida «COSTES
  ESTRUCTURA. DELEGACIÓN» de esa obra, cuenta **del recurso** (F-037),
  `ano`/`mes`/`fec` de su mes, `can` = % sobre 1 y `pre` = `reshor.pre`.
- Delegados = los dos únicos recursos con hora `MDEL` (y los dos únicos de
  tipo «DELEGADO»). La plataforma nunca los ha registrado.
- Partida: `CP.7` (46 obras), `CP.07` (6); dos rarezas: la 0654-B tiene
  `CP.7` sin cuenta y la 0699 la llama `03.07` con cuenta `CP0007`. Por eso
  D4 propone «código o cuenta».
- **Fallo de hoy, independiente de F-053**: la plataforma ya registra en la
  obra GG cada mes; en diciembre de 2026 el único parte En registro de GG es
  `PT26/00109`, así que las líneas normales de GG de diciembre caerían ahí.
  También traer de Sigrid y las sobrantes verían en diciembre todas las
  líneas del año como de GG. Lo cubren R21-R22; mientras no se despliegue,
  M7 (que Administración cree antes el mensual de diciembre).

## Decisiones abiertas para el humano (recomendación entre paréntesis)

- D1 cómo se reconoce a un delegado (a: hora `MDEL` configurable).
- D2 cómo se reconoce el parte (a: obra GG + año + «(COSTE DELEGACION)» en la descripción).
- D3 quién crea el parte del año siguiente (a: Administración; sin él, se omite con motivo).
- D4 qué es la partida de delegación (a: código CP.7/CP.07 o cuenta CP0007, única).
- D5 obra sin esa partida (a: omitir con motivo).
- D6 propuesta o fija (a: propuesta `delegacion`, validada al registrar).
- D7 unidades (a: fracción, 0,20).
- D8 `tex` (a: el de siempre; b sería el nombre del mes, como Administración).
- D9 alcance de pisado y capacidad (a: partes de la obra + parte de delegación de esa obra y mes).
- D10 VAR y postventa (a: la partida de delegación de la obra de registro).
- D11 GG en diciembre para los demás (a: descartar el parte de delegación; sin mensual, omitir).
- D12 traer y sobrantes (a: leer el parte de delegación por mes y obra de la línea).
- D13 cómo se prueba (a: parte de delegación en la 0404 creado a mano una vez).
- D14 lo registrado antes de F-053 (a: no se mueve; hoy no hay nada).
- D15 lo metido a mano (a: solo se edita con pisado confirmado).
- D16 incidencias de delegados (a: como hoy).

Necesitan a Administración (la spec no se cierra sin ella): D2, D3, D5, D8,
D10 y D16.

## Frontera

Sí: escribe en el parte anual de GG que mantiene Administración y añade
variables al transfer. Documento a actualizar:
`azure-apps/dedicacion.md` (§1, §3, §7, §8), en commit aparte al desplegar.
Aviso a `partes` (lo da el humano): su copia de `estado_parte.py` tiene el
mismo riesgo de diciembre en GG, aunque hoy no escribe allí.
