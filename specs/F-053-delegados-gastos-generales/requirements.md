<!-- specs/F-053-delegados-gastos-generales/requirements.md -->
# F-053 · Delegados: su reparto va al parte de GASTOS GENERALES del año

Rigor **`critico`** (design §0). Sobre todo `dedicacion-transfer`; en la api y
el front, solo el rótulo de un método de propuesta nuevo (design §1).
Pedido por Dir. Admón. (2026-10-08) y concretado por Administración
(2026-12-01): las líneas de los dos delegados van a UN parte por año, cada
una a su obra e imputada a la partida CP.7/CP.07 de esa obra. Absorbe F-082.

**D1-D16 ABIERTAS** (design §9). Los R marcados «(Dn)» siguen la opción
recomendada y cambian si el humano elige otra.

## 0. Lo que hay (`progress/explore_F-053.md`)

- `PT26/00109`, obra **GG**, `hmo` 12/2026, «Parte GASTOS GENERALES (COSTE
  DELEGACION)», En registro; 822 líneas de enero a octubre, todas a mano,
  sin `synckey`.
- Cada línea: `obride`/`cenide` de su obra, partida CP.7/CP.07 de esa obra,
  cuenta del **recurso** (F-037), `ano`/`mes`/`fec` de su mes, `can` = % sobre
  1, `pre` = `reshor.pre`, `tex` = nombre del mes.
- Delegados: los dos únicos recursos con `MDEL`; nunca registrados aquí.
- La plataforma ya escribe en la obra GG cada mes: en diciembre, hoy, sus
  líneas caerían en `PT26/00109` (§5 de la exploración).

## 1. Glosario

- **Delegado**: recurso cuya hora mensual (`M*`) de la línea está en
  `DELEGADO_HORAS` (hoy `MDEL`) (D1).
- **Parte de delegación del año A**: parte de trabajo de obra (`con.tip` del
  ajuste, sin recurso) de la obra `DELEGACION_OBRA_COD` (hoy `GG`) en la
  empresa de la línea, con `hmo.ano` = A y `DELEGACION_PARTE_MARCA` en su
  `con.res` (D2). En modo pruebas, la obra es la de pruebas (D13).
- **Partida de delegación de la obra X**: hoja activa del presupuesto de X con
  código normalizado en `DELEGACION_PARTIDAS` (`CP.7`, `CP.07`) **o** con
  cuenta de subcuenta `DELEGACION_SUBCUENTA` (`CP0007`); ha de ser **única**
  (D4).

## 2. Requisitos

**Identificar**

- R1. CUANDO una línea de % llega al preflight, el transfer debe marcarla de
  delegado si y solo si la hora `M*` que le asignan las reglas está en
  `DELEGADO_HORAS`, con las horas que ya lee (sin lectura nueva) (D1).
- R2. MIENTRAS `DELEGADO_HORAS` esté vacío, o la línea no sea de delegado,
  el registro debe decidir y escribir exactamente como antes de F-053.
- R3. SI la configuración de delegación está incompleta (horas sin obra o
  sin marca), ENTONCES el transfer no debe arrancar.

**Parte de destino**

- R4. CUANDO se registra una línea de delegado del mes M del año A, el
  transfer debe escribirla en el parte de delegación del año A, con
  `obride` y `cenide` de su obra de registro, `ano`/`mes` = M y `fec` = último
  día de M (P2).
- R5. SI el año A no tiene parte de delegación En registro, ENTONCES la línea
  se omite con un motivo que nombra la obra de delegación y el año; el
  transfer nunca lo crea ni hace un complementario (D3).
- R6. SI el parte de delegación del año está cerrado, ENTONCES la línea se
  omite (`parte_cerrado`) nombrándolo; SI hay dos o más En registro,
  ENTONCES se omite por ambiguo. Nunca «el primero».
- R7. El transfer debe leer los partes de delegación **una vez** por
  petición o lote (todas las empresas y años de sus líneas de delegado), y
  ninguna si no hay ninguna; un `truncated` es error y no se escribe nada.

**Partida**

- R8. CUANDO se calcula la propuesta (`partidas/propuesta(-lote)`) de una
  línea de obra normal de un delegado, el transfer debe proponer la partida
  de delegación de la obra con método `delegacion`, antes que los pasos de
  `#regla-partida`, sin historial (D6).
- R9. SI la obra no tiene partida de delegación, o tiene varias, ENTONCES no
  hay propuesta y el motivo lo dice (`CP.7/CP.07`, la obra) (D4, D5).
- R10. CUANDO se registra una línea de delegado, su partida definida (elegida
  o propuesta guardada) debe ser una partida de delegación de su obra de
  registro, comprobado con la lectura por `ide` de F-055 ampliada con la
  cuenta; SI no lo es, ENTONCES se omite `partida_no_valida` nombrándola (D6).
- R11. SI la línea de delegado llega sin partida definida, ENTONCES se omite
  con motivo, sin aviso de «sin partida» (Regla C) y sin `paride = 0` (D5).
- R12. La api debe guardar `delegacion` como método de propuesta y el front
  rotularlo «partida de delegación».
- R13. CUANDO la línea es de una entrada VAR o de postventa, la partida de
  delegación es la de la obra de registro (la VAR o la de postventa), no
  `var_paride` ni la partida de postventa (D10).

**Qué se escribe**

- R14. La línea de delegado lleva la hora, `can` (% sobre 1, P3), `pre`,
  `tot`, la cuenta analítica de `#regla-analitica` en el centro de su obra,
  la `synckey` `porcentajes:{registro_id}`, el `tex` de siempre y la
  `pos` de `#regla-orden` en el parte de delegación (D7, D8).
- R15. Sus vinculados deben ir al mismo parte de delegación, con la obra, el
  mes, el `can` y la partida del titular, su propia hora y su `synckey`
  `porcentajes:vin:…`, como `#regla-vinculado`.
- R16. El transfer nunca debe emitir `DELETE`, tocar la cabecera del parte
  de delegación ni la línea de otro recurso.

**Lo que ya está (idempotencia)**

- R17. La idempotencia por `synckey` (y por `hmores.ide`) debe seguir siendo
  global: una línea de delegado ya registrada en cualquier parte, también en
  el parte de obra, sale «ya registrada» y no se mueve (D14).
- R18. Para el pisado, la línea al 0 % y la capacidad de una línea de
  delegado deben contar las líneas de los partes del periodo de su obra
  **más** las del parte de delegación del año con esa `obride` y ese
  `ano`/`mes` (D9).
- R19. CUANDO una línea a mano (sin `synckey`) del parte de delegación
  coincide en recurso, mes, hora y partida, el preflight debe ofrecer el
  pisado a confirmar, que la edita en su sitio (`#regla-cero`); sin
  confirmar no se escribe (D15).
- R20. SI la línea que choca está en un parte de delegación cerrado,
  ENTONCES se omite `parte_cerrado`.

**Que el parte de delegación no contamine lo demás**

- R21. Al elegir el parte de una obra y mes para una línea que no es de
  delegado, el transfer debe descartar los partes de delegación antes de
  `elegir_parte` (que no cambia); SI el único En registro del periodo es uno
  de delegación, ENTONCES esas líneas se omiten con un motivo que pide el
  parte mensual a Administración, sin intentar el alta (D11).
- R22. Las lecturas de líneas mensuales (traer de Sigrid y sobrantes) deben
  tomar las del parte de delegación **por el mes de la línea** y con **la
  obra de la línea**, nunca como líneas de la obra GG del mes del parte
  (D12).
- R23. Las incidencias de un delegado deben registrarse como hoy (D16).

**Modo pruebas**

- R24. DONDE `OBRA_PRUEBAS_FORZAR` esté activo, el parte de delegación es el
  de la obra de pruebas (con la marca y el año), las líneas van con la obra
  de pruebas y la marca de `#regla-pruebas`, y el parte real de GG no se
  lee para escribir ni se escribe (D13).

**Documentación**

- R25. `docs/ARCHITECTURE.md` debe enunciar la regla `#regla-delegacion` y
  el resto de documentos remitir a ella (`test_f002_fuente_unica`).
- R26. `azure-apps/dedicacion.md` debe recoger lo nuevo que se lee y se
  escribe en Sigrid, las variables del transfer y lo que se rompe (§1, §3,
  §7, §8), en un commit aparte.

**Verificación con Sigrid (MANUAL, humano)**

- R27. El preflight y el ejecutar en modo pruebas de una línea de cada
  delegado deben escribir en el parte de delegación de la obra de pruebas lo
  de §0, revisado con Administración, y limpiarse después (tasks M1-M5).
- R28. Antes de desplegar en real, el humano comprueba que no hay líneas de
  delegados registradas por la plataforma y que el parte del año existe; tras
  desplegar, el preflight real de noviembre se revisa con Administración
  antes de ejecutar (tasks M6-M7).
