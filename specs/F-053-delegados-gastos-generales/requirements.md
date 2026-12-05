<!-- specs/F-053-delegados-gastos-generales/requirements.md -->
# F-053 · Delegados: su reparto va al parte de GASTOS GENERALES del año

Rigor **`critico`** (design §0). Sobre todo `dedicacion-transfer`; en la api y
el front, solo el rótulo de un método de propuesta nuevo (design §1).
Pedido por Dir. Admón. (2026-10-08) y concretado por Administración
(2026-12-01): las líneas de los dos delegados van a UN parte por año, cada
una a su obra e imputada a la partida CP.7/CP.07 de esa obra. Absorbe F-082.

**Decididas el 2026-12-04** D1 (b), D3 (b), D5 (b) y D2, D4, D6-D16 (a)
(D2 con el «ok» del humano a la recomendación; design §9). Los R con «(D2)»
siguen la (a).

## 0. Lo que hay (`progress/explore_F-053.md`)

- `PT26/00109`, obra **GG**, `hmo` 12/2026, «Parte GASTOS GENERALES (COSTE
  DELEGACION)», En registro; 822 líneas de enero a octubre, a mano, sin
  `synckey`. Es el único parte de delegación de la historia.
- Cada línea: `obride`/`cenide` de su obra, partida CP.7/CP.07 de esa obra,
  cuenta del **recurso** (F-037), `ano`/`mes`/`fec` de su mes, `can` = % sobre
  1, `pre` = `reshor.pre`, `tex` = nombre del mes.
- Delegados: los dos recursos de tipo `99` «DELEGADO»; nunca registrados aquí.
- La plataforma ya escribe en GG cada mes: en diciembre, hoy, sus líneas
  caerían en `PT26/00109`.

## 1. Glosario

- **Delegado**: recurso cuyo tipo (`auxrestip.cod` de `res.restipide`) está
  en `DELEGADO_TIPOS` (hoy `99`) (D1).
- **Parte de delegación del año A**: parte de trabajo de obra (`con.tip` del
  ajuste, sin recurso) de la obra `DELEGACION_OBRA_COD` (`GG`) en la empresa
  de la línea, con `hmo.ano` = A y `DELEGACION_PARTE_MARCA` en su `con.res`
  o la `hmo.synckey` del alta del transfer, sea cual sea el mes (D2, D2 bis). En modo pruebas, la obra es la de pruebas.
- **Partida de delegación de la obra X**: hoja activa del presupuesto de X con
  código en `DELEGACION_PARTIDAS` (`CP.7`, `CP.07`) **o** cuenta de subcuenta
  `DELEGACION_SUBCUENTA` (`CP0007`); ha de ser **única** (D4).

## 2. Requisitos

**Identificar**

- R1. CUANDO una línea de % llega al preflight, el transfer debe marcarla de
  delegado si y solo si el tipo de su recurso está en `DELEGADO_TIPOS`,
  leído en la misma lectura de horas (sin petición nueva) (D1).
- R2. MIENTRAS `DELEGADO_TIPOS` esté vacío, o la línea no sea de delegado,
  el registro debe decidir y escribir exactamente como antes de F-053.
- R3. SI la configuración está incompleta (tipos sin obra, marca o
  descripción, o una descripción sin la marca), ENTONCES el transfer no
  debe arrancar.

**Parte de destino y su alta**

- R4. CUANDO se registra una línea de delegado del mes M del año A, el
  transfer debe escribirla en el parte de delegación del año A, con
  `obride`/`cenide` de su obra de registro, `ano`/`mes` = M y `fec` = último
  día de M (P2).
- R5. SI el año A no tiene parte de delegación, ENTONCES el preflight debe
  anunciar su alta y el ejecutar crearlo antes de las líneas: cabecera como
  `PT26/00109` (obra de delegación y su centro, `hmo.ano` A, `mes` 12,
  `con.fec` 31/12/A, En registro, `DELEGACION_PARTE_DESCRIPCION`), código
  `PT<AA>/NNNNN` de la empresa y `hmo.synckey` `porcentajes:delegacion:A` (D3).
- R6. El alta debe ser condicional y bloqueante: no inserta si el código está
  ocupado o si ya hay un parte de delegación de esa empresa, obra y año (en
  cualquier estado); después relee, usa el que haya y, si no hay ninguno,
  reintenta UNA vez con otro código y, si no, falla sin insertar líneas.
- R7. El parte creado debe reconocerse después por la marca **o** por su
  `hmo.synckey`, aunque se renombre (D2 bis).
- R8. SI el parte de delegación del año está cerrado, ENTONCES la línea se
  omite (`parte_cerrado`) nombrándolo, sin alta ni complementario; SI hay
  dos o más, ENTONCES se omite por ambiguo. Nunca «el primero».
- R9. El transfer debe leer los partes de delegación **una vez** por
  petición o lote, y ninguna si no hay delegados; `truncated` es error.

**Partida**

- R10. CUANDO se calcula la propuesta de una línea de obra normal de un
  delegado, el transfer debe proponer la partida de delegación de la obra,
  método `delegacion`, antes que los pasos de `#regla-partida` (D6).
- R11. SI la obra no tiene partida de delegación, o tiene varias, ENTONCES no
  hay propuesta y el motivo lo dice (`CP.7/CP.07`, la obra) (D4).
- R12. CUANDO se registra una línea de delegado con partida definida, esta
  debe ser una partida de delegación de su obra de registro (lectura por
  `ide` de F-055 con la cuenta); SI no lo es, ENTONCES se omite
  `partida_no_valida` nombrándola (D6).
- R13. SI la línea de delegado llega sin partida definida, ENTONCES el
  preflight debe dar el aviso «sin partida» a confirmar (Regla C); confirmado,
  se escribe con `paride = 0` en el parte de delegación (D5).
- R14. La api debe guardar `delegacion` como método de propuesta y el front
  rotularlo «partida de delegación».
- R15. En una entrada VAR o de postventa, la partida de delegación es la de
  la obra de registro, no `var_paride` ni la de postventa (D10).

**Qué se escribe**

- R16. La línea de delegado lleva la hora, `can` (% sobre 1, P3), `pre`,
  `tot`, la cuenta de `#regla-analitica` en el centro de su obra, la
  `synckey` `porcentajes:{registro_id}`, el `tex` de siempre y la `pos` de
  `#regla-orden` en el parte de delegación (D7, D8).
- R17. Sus vinculados van al mismo parte, con la obra, el mes, el `can` y la
  partida del titular, su hora y `synckey` (`#regla-vinculado`).
- R18. El transfer nunca debe emitir `DELETE`, modificar una cabecera
  existente ni tocar la línea de otro recurso.

**Lo que ya está (idempotencia)**

- R19. La idempotencia por `synckey` (y `hmores.ide`) sigue siendo global:
  una línea de delegado ya registrada en cualquier parte sale «ya
  registrada» y no se mueve (D14).
- R20. Pisado, línea al 0 % y capacidad cuentan las líneas de los partes del
  periodo de su obra **más** las del parte de delegación con esa `obride` y
  ese `ano`/`mes` (D9).
- R21. Una línea a mano del parte de delegación que coincide en recurso,
  mes, hora y partida es un pisado a confirmar que la edita en su sitio
  (`#regla-cero`); en un parte cerrado, `parte_cerrado` (D15).

**Que el parte de delegación no contamine lo demás**

- R22. Al elegir el parte de una obra y mes para una línea que no es de
  delegado, el transfer debe descartar los partes de delegación antes de
  `elegir_parte` (que no cambia); SI el único En registro del periodo era de
  delegación, ENTONCES esas líneas se omiten con un motivo que pide el
  mensual a Administración, sin intentar el alta (D11).
- R23. Las lecturas de líneas mensuales (traer de Sigrid y sobrantes) toman
  las del parte de delegación por el mes y la obra **de la línea** (D12).
- R24. Las incidencias de un delegado se registran como hoy (D16).

**Modo pruebas**

- R25. DONDE `OBRA_PRUEBAS_FORZAR` esté activo, el parte de delegación es el
  de la obra de pruebas (se crea igual, con la marca de pruebas de la
  descripción), las líneas van con la obra y la marca de `#regla-pruebas` y
  el parte real de GG no se escribe ni se crea (D13).

**Documentación**

- R26. `docs/ARCHITECTURE.md` debe enunciar `#regla-delegacion` y el resto
  remitir a ella (`test_f002_fuente_unica`).
- R27. `azure-apps/dedicacion.md` debe recoger lo que se lee, se escribe y se
  crea en Sigrid, las variables del transfer y lo que se rompe (§1, §3, §7,
  §8), en un commit aparte.

**Verificación con Sigrid (MANUAL, humano)**

- R28. En modo pruebas, el preflight y el ejecutar de una línea de cada
  delegado crean el parte de delegación de la 0404 y escriben en él lo de
  §0; repetir no crea otro ni duplica; se revisa con Administración y se
  limpia (tasks M1-M4).
- R29. Antes de desplegar en real, el humano comprueba que no hay líneas de
  delegados registradas por la plataforma; tras desplegar, el preflight real
  de 11/2026 se revisa con Administración antes de ejecutar (tasks M5-M6).
