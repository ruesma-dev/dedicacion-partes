# F-086 · Lectura de líneas del mes con el parte de delegación, igual de rápida que antes

Rigor **`critico`** (design §0). Petición del humano del 2026-12-05 («abre
mejora»), tras la prueba de humo de F-053 (`progress/manual_F-053.md`, «Prueba
de humo del líder»). Toca **solo el transfer**, un fichero de producción:
`infrastructure/sigrid/sigrid_write_client.py`. Mediciones SOLO LECTURA del
2026-12-05 en design §2. Los requisitos marcados `[Dn]` siguen la opción
(a) de design §9, **decidida por el humano el 2026-12-05** («ok» al resumen de la spec: D1, D2 y D3 en la a).

## 0. Glosario

- **SQL de F-053**: el de `_mensuales_con_delegacion` y el de
  `lineas_por_synckey_del_periodo` con marca, tal como están en `dev` (commit
  `df92fd7`): `_PERIODO_DELEG` (un `OR` entre el periodo del parte y el de la
  línea) y la obra por `CASE WHEN {_ES_DELEG}`.
- **`_ES_DELEG`**: «el parte es el de delegación» (marca en `con.res` **o**
  `hmo.synckey` del alta de su año, F-053 D2 bis). **No cambia**: ni su texto
  ni sus dos parámetros (`_params_deleg`).
- **Rama del parte**: líneas de partes que no son de delegación, por el
  periodo y la obra **del parte** (`m.ano`/`m.mes`, `m.obride`).
- **Rama de delegación**: líneas del parte de delegación, por el periodo y la
  obra **de la línea** (`h.ano`/`h.mes`, `h.obride`).
- **Lectura sin marca**: la de siempre, con `marca_delegacion` vacía (F-053
  apagada).

## 1. Lectura de las líneas mensuales (`lineas_mensuales_del_periodo`)

- **R1.** DONDE haya marca de delegación, CUANDO se pidan las líneas
  mensuales de un periodo, el transfer debe leerlas en UNA sentencia (por
  trozo de recursos) que une con `UNION ALL` la rama del parte y la rama de
  delegación, sin `OR` entre periodos ni `CASE` en la obra. (capa: unit)
- **R2.** La rama del parte debe filtrar `m.ano = ? AND m.mes = ? AND NOT
  {_ES_DELEG}` y tomar la obra (columna `obride` y `JOIN con co`) de
  `m.obride`; la rama de delegación, `h.ano = ? AND h.mes = ? AND
  {_ES_DELEG}` y `h.obride`. El texto de `_ES_DELEG` es el de hoy, en las dos.
  (capa: unit)
- **R3.** Cada rama debe llevar los filtros de hoy: `c.tip = ?`,
  `ISNULL(m.reside, 0) = 0`, `co.emp = ?`, `ISNULL(h.can, 0) <> 0`, `a.cod
  LIKE 'M%'` solo con `solo_m`, y el `h.reside IN (…)` del trozo cuando hay
  recursos; las mismas columnas y alias que hoy. (capa: unit)
- **R4.** Los parámetros de cada rama deben ir en el orden de sus marcadores
  (`tip`, año, mes, los dos de `_ES_DELEG`, empresa y, si hay, los recursos
  del trozo), primero los de la rama del parte; el número de `?` es igual al
  de parámetros. (capa: unit)
- **R5.** La sentencia debe ordenar con UN `ORDER BY ide` al final, tras las
  dos ramas, y unirlas con `UNION ALL` (nunca `UNION`: `tex` es `text` en
  Sigrid y el `DISTINCT` implícito falla). (capa: unit)
- **R6.** Con recursos, el transfer debe hacer una lectura por trozo de
  `LOTE_PARAMETROS` (como hoy) con el `IN` del trozo **en las dos ramas**; sin
  ningún recurso, no lee. Con un trozo lleno (500), la sentencia lleva 1.012
  parámetros, bajo el tope de ~2.100 de SQL Server. (capa: unit)
- **R7.** Las filas leídas deben traducirse a `LineaMensualSigrid` como hoy
  (`_linea_mensual`, sin cambios): una línea del parte de delegación sale con
  la obra y el código de obra de la línea y con el parte de delegación.
  (capa: unit)

## 2. Lectura de los vinculados registrados (`lineas_por_synckey_del_periodo`)

- **R8.** `[D2]` DONDE haya marca, la lectura de los vinculados registrados
  debe tener la misma forma (R1, R2, R4, R5): dos ramas con `UNION ALL`, cada
  una con sus filtros de hoy (`c.tip`, `m.reside`, `co.emp` y `h.synckey LIKE
  ?`), parámetros por rama (`tip`, año, mes, los dos de `_ES_DELEG`, empresa,
  prefijo con `%`) y `ORDER BY ide`. UNA lectura. (capa: unit)

## 3. Lo que no cambia

- **R9.** MIENTRAS no haya marca, las dos lecturas deben enviar el SQL y los
  parámetros de hoy, carácter a carácter (los tests «sin marca» de F-053 y
  F-054 siguen sin tocar). (capa: unit)
- **R10.** SI la lectura falla o `sigrid-api` responde `truncated`, ENTONCES
  la excepción debe subir sin devolver filas parciales (es UNA lectura; nada
  de leer una rama y no la otra). (capa: unit)
- **R11.** Cada lectura debe apuntarse en las mediciones de F-055 con el
  nombre de hoy (`lineas_mensuales_del_periodo`, una por trozo;
  `lineas_por_synckey_del_periodo`, una). (capa: unit)
- **R12.** `_ES_DELEG`, `_params_deleg`, `_linea_mensual`, las firmas de los
  dos métodos y su contrato (tipos devueltos, campos) no cambian; la
  constante `_PERIODO_DELEG` desaparece (nadie más la usa). (capa: unit)

## 4. Mismo conjunto de filas

- **R13.** Sobre unas tablas de prueba en SQLite en memoria (`hmores`, `hmo`,
  `con`, `auxhor`, `obrparpar`), el SQL nuevo y el de F-053 (congelado en el
  test como oráculo) deben devolver **las mismas filas en el mismo orden**,
  para las dos lecturas, con y sin recursos y con `solo_m` sí y no. Los casos
  (design §7): parte normal con línea de otro mes; parte de delegación por la
  marca y por la `synckey` (renombrado); `synckey` de otro año; línea de
  delegación de otro mes y de una obra de otra empresa; `res`, `synckey` y
  `ano` nulos; `can` 0; otro `tip`; parte de recurso. Solo cambia el
  dialecto (`ISNULL`→`IFNULL`, `? + CAST`→`? || CAST`), igual en los dos.
  (capa: unit)
- **R14.** `[D1]` Los cinco tests de R23 de F-053 que fijan el texto del SQL
  y la lista de parámetros (design §6) deben seguir con su nombre, sus datos
  y sus aserciones de comportamiento (la línea sale con la obra, el código y
  el parte esperados; el renombrado se reconoce por la `synckey`); solo
  cambian las aserciones de texto y parámetros, a la forma de R1-R8. Ningún
  otro test existente cambia. (capa: unit)

## 5. Verificación con Sigrid (MANUAL, humano; SOLO LECTURA)

- **R15.** Con el SQL nuevo, las dos lecturas deben devolver contra Sigrid
  las mismas filas, en el mismo orden, que con `dev`: empresa 1, meses 1, 6,
  10, 11 y 12 de 2026 y 12 de 2025; sin recursos y con los recursos del mes,
  `solo_m` sí y no; y los vinculados (huella SHA-256 de las filas, design
  §8, M1). (capa: integración)
- **R16.** Con el script de M1 de F-053 (11/2026, empresa 1, tres vueltas
  alternadas), la lectura mensual con el SQL nuevo debe tardar como mucho 1,5
  veces la de `dev` sin marca; la de vinculados se anota (design §8, M2).
  (capa: integración)

## 6. Fuera de alcance

- Índices o cualquier cambio en Sigrid (es de otro dueño y no hace falta:
  design §2).
- La lectura de los partes de delegación (`partes_de_delegacion`), el alta,
  el pipeline, la api y el front: no cambian.
- Las copias de `partes` de la lista cerrada de `CLAUDE.md`: no se tocan.
