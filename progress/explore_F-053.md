<!-- progress/explore_F-053.md -->
# F-053 · Exploración en Sigrid (solo lectura)

Leído el **2026-12-04** por el spec-author con `sigrid-api` (`POST /api/sql/read`,
base `ruesma`), **solo `SELECT`**, a través de `SigridWriteClient._read` de la
copia principal del transfer. Ninguna escritura. Sin nombres de personas ni
importes: los delegados son **A** (`res.ide` 537323) y **B** (`res.ide`
2080292). Los scripts quedaron fuera del repositorio.

## 1. El parte de GASTOS GENERALES (COSTE DELEGACION) de 2026

| Campo | Valor |
|---|---|
| `con.ide` = `hmo.ide` | 2732743 |
| `con.cod` / `emp` / `tip` / `est` | `PT26/00109` / 1 / 35 / **1 (En registro)** |
| `con.res` | `Parte GASTOS GENERALES (COSTE DELEGACION)` (sin tilde) |
| `con.fec` | 20261231 |
| `hmo.obride` / `cenide` | obra **GG** (`ide` 496687, «GENERALES», empresa 1) / centro GG (496414) |
| `hmo.ano` / `hmo.mes` | **2026 / 12** |
| `hmo.reside`, `caaide`, `cenmul`, `cla`, `synckey` | 0, 0, 0, 0, vacía |

- **Es el único parte «COSTE DELEGACION» de la historia**: en 2024 y 2025 no
  existe. La obra GG tiene además **un parte mensual por mes**
  («Parte GASTOS GENERALES», `PT26/00037` … `PT26/00429`): en 2026 los de
  enero-junio están cerrados (est 3) y julio-noviembre En registro.
- **La plataforma YA escribe en la obra GG**: `PT26/00396` (octubre) tiene
  39 líneas con `synckey porcentajes:` y `PT26/00429` (noviembre, «Parte
  GENERALES», el título que pone el transfer) 4. **Riesgo vigente**: para
  GG y diciembre de 2026 el único parte En registro hoy es `PT26/00109`, así
  que `elegir_parte` (`estado_parte.py`) mandaría ahí las líneas normales de
  GG de diciembre, y el alta protegida no crearía otro (ya hay uno En
  registro en ese periodo).
- `partes` no escribe en GG: ninguna `synckey partes:` en sus partes de 2026.

## 2. Sus líneas (`hmores`, 822 a 2026-12-04)

- **Todas de los dos delegados y sus 8 vinculados** (822 de 822). Ninguna
  lleva `synckey`: todas metidas a mano por Administración.
- **Meses**: enero a octubre de 2026. **`hmores.ano`/`mes` son los de la
  línea (1-10), no los del `hmo` (12)**. `fec` = último día del mes salvo 6
  líneas de A (30/01 y 27/02); siempre dentro de su mes.
- **Obra y centro**: `hmores.obride` = la obra del reparto (≠ GG en 820 de
  822), `cenide` = el centro de **esa** obra (822/822).
- **Partida**: la de delegación **de esa obra** (822/822 menos las 2 de
  incidencia), descripción «COSTES ESTRUCTURA. DELEGACIÓN», hija de `CP`
  «COSTES PROPORCIONALES»: código `CP.7` en casi todas, `CP.07` en
  0725/0727. Su cuenta (`obrparpar.caaide`) es `<obra>.CP0007`.
- **Cuenta analítica de la línea** (`hmores.caaide`): **la del recurso**, no
  la de la partida: subcuenta `CIMO01` (MDEL), `CICO13` (OTEL), `CICO01`
  (OGAS), `CICO15` (CO), `CIMP09` (MESVE y KM), en el centro de la obra. Es
  la regla de F-037 (`#regla-analitica`) tal cual.
- **Horas**: titular `MDEL` («DELEGADO ZONA»); vinculados `OTEL`, `OGAS`,
  `CO` (caja), `KM` y `MESVE` (vehículo de A). B tiene además un par
  `CIV`/`CIZ` de julio (vacaciones), sin partida ni cuenta.
- **Unidades**: `can` = el % **sobre 1** (0,05 … 0,40) en MDEL, OTEL, OGAS y
  MESVE (cada mes suma 1 por recurso); `pre` = `reshor.pre` del recurso y
  hora (158/158 MDEL, OTEL, OGAS; 109/109 MESVE); `tot = can × pre` en
  822/822. Caja (`CO`): 191 con fracción y 41 con `can` 1 (`pre` = la
  cantidad); KM: `pre` ≠ `reshor`. Es lo que ya escribe el transfer: P3 y
  F-069/F-080.
- **`tex`**: el nombre del mes en mayúsculas («ABRIL», «SEPTIEMBRE»…), o el
  de las vacaciones en la incidencia.
- `fac` 0, sin enlaces; `pos` todas distintas (64 … 48194).

## 3. Cómo se identifica hoy a un delegado

- **Hora `MDEL`**: exactamente **dos** recursos de Sigrid la tienen en
  `reshor`, A y B, y en los dos es su hora **por defecto** (`res.horide`) y
  su **único** código `M*`. Persona (`res.cla` 1), empresa 1, sin baja.
- **Tipo de recurso** (`auxrestip`) `99` «DELEGADO»: los mismos dos y nadie
  más. Es la `categoria` que trae el sync de la api (`tip.res`).
- **Vinculados** (campo «Recurso Asociado», `conext.cod` 5, el de
  `sync.vinculados`): A → `CA0031` (CAJA, CO), `CO0001` (CO, OGAS),
  `VE0038` (VE, MESVE), `TF0014` (TF, OTEL); B → `CA0143` (CAJA, CO),
  `CO0084` (CO, OGAS), `TF0235` (TF, OTEL), `VP0076` (VP, KM). Son
  exactamente los recursos de las líneas de §2.
- **Historia**: en 2025 iban con hora `MJG`, a proyecto, en el parte de cada
  obra (`CI.1.1` casi siempre). En enero de 2026 B aún tiene 3 líneas `CP.7`
  en el parte de la 0692 (cerrado). Desde 2026 todo va a `PT26/00109`.
- **La plataforma nunca ha registrado a un delegado**: ninguna línea suya ni
  de sus vinculados con `synckey porcentajes:` desde 2025.

## 4. ¿Tienen las obras CP.7 o CP.07?

Obras de la empresa 1 con algún parte de trabajo en 2026: **55**.

| Caso | Obras |
|---|---|
| `CP.7`, hoja activa, cuenta `CP0007` | 46 (0404 de pruebas, `VAR` y `POSTV2` incluidas) |
| `CP.07`, hoja activa, cuenta `CP0007` | 6 (0725-0730) |
| `CP.7` **sin cuenta** | 1: **0654-B** |
| Sin `CP.7`/`CP.07`, pero con `03.07` «COSTES ESTRUCTURA. DELEGACIÓN» y cuenta `0699.CP0007` | 1: **0699** |
| Ninguna | 1: **GG** (la propia obra de gastos generales) |

- Ninguna obra tiene dos. Ni el código solo (falla la 0699) ni la cuenta
  sola (falla la 0654-B) las cubren todas; las dos juntas, sí (design D4).
- La obra que aparece en el parte y no tiene partes en 2026 (0594) también
  tiene `CP.7` con su cuenta.

## 5. Lo que el transfer de hoy lee mal con este parte

- `partes_del_periodo`, `partes_de_periodos`, `lineas_mensuales_del_periodo`
  y `lineas_por_synckey_del_periodo` filtran por `hmo.ano`/`hmo.mes` y toman
  la obra del **parte** (`hmo.obride`). Con el parte de delegación eso
  significa: en enero-noviembre sus líneas no se ven; en **diciembre** se
  ven **todas las del año** como si fueran de la obra GG. Afecta a traer de
  Sigrid (F-054: entradas en GG, `no_traducible`) y a las sobrantes del
  registro (propondría poner a 0 las líneas de enero a octubre).
- `stmt_insert_linea` ya escribe `hmoide` aparte de `obride`/`cenide` y
  `ano`/`mes` de la línea: sirve tal cual.

## 6. Segunda pasada (2026-12-04, tras la respuesta del humano)

### 6.1 D1: el delegado por su categoría

- `auxrestip` («Clasificación de recursos») tiene 40 filas y **40 códigos
  distintos**; `cod` `99` = «DELEGADO» (`ide` 38), con **2** personas
  (`res.cla` 1): A y B. Ningún otro tipo contiene «DELEG».
- La api ya la sincroniza: `sync.empleados.sql` de `config.yaml` hace
  `LEFT JOIN auxrestip AS tip ON tip.ide = res.restipide` y guarda
  `tip.res AS categoria` (la **descripción**, no el código) en
  `trabajador.categoria`; `registro_sigrid.py` la manda en cada línea
  (`LineaEntrada.categoria`, hoy solo para casar la partida).
- `horas_de_recursos` del transfer ya hace `LEFT JOIN res`: el código del
  tipo (`auxrestip.cod`) cabe en la **misma** lectura, sin petición nueva.

### 6.2 D2: cómo se distingue el parte de delegación

- Partes de trabajo de la obra GG desde 2022 (52, todos de la empresa 1):
  uno por mes «Parte GASTOS GENERALES» (en 2023 solo marzo, julio y
  diciembre); «Parte GASTOS GENERALES RETENCIONES» en 12/2023 (con líneas
  de 12 meses, todas de la obra GG) y en 1-2/2024; y `PT26/00109`. **No hubo
  parte de delegación en 2024 ni en 2025.**
- **En todo Sigrid** solo un parte de trabajo lleva «DELEGACI» en la
  descripción: `PT26/00109`.
- Comparadas columna a columna las cabeceras de `PT26/00109` y de los
  mensuales de GG (12/2024, 12/2025, 10/2026, 11/2026): `con` coincide en
  `emp`, `tip` 35, `serie`, `subtip`, `tex`, `doc`, `obr`… (vacíos o 0) y
  `hmo` en `cenide` (GG), `obride`, `reside` 0, `cenmul` 0, `cla` 0,
  `synckey` vacía. **Solo difieren** `con.res` (la descripción), `con.ico`
  (`#0000FF.0`, un color puesto a mano), `con.fec`/`hmo.mes` (12, igual que
  el mensual de diciembre) y `tiemod` (se creó en abril de 2026, de ahí su
  número bajo).
- El mes 12 y la fecha 31/12 **no** lo distinguen (los mensuales de
  diciembre y el de retenciones de 2023 también la tienen). Lo único fiable
  es la **descripción**; un parte recién creado no tiene líneas, así que la
  marca «líneas de otras obras» (820/822) no sirve para reconocerlo.
- Intercalación de `con.res`: `Modern_Spanish_CI_AS` (sin mayúsculas, **con
  acentos**): `LIKE '%COSTE DELEGACI%'` casa «DELEGACION» y «DELEGACIÓN».
- Numeración: el alta del transfer usa `PT<AA>/NNNNN`, correlativo por
  empresa (`siguiente_cod_pt`), el mismo de `PT26/00109`.

## 7. Lo que esta exploración no ve (verificación MANUAL)

- Si los delegados tienen asignaciones en la BBDD `dedicacion` (local hoy).
- Que Administración no cambie la descripción del parte del año (D2).
- Si `PT26/00109` es la forma definitiva o «solo informativa» (correo de
  Dir. Admón. del 2026-10-08: «este coste se está asumiendo en CP»).
