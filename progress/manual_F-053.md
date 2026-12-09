<!-- progress/manual_F-053.md -->
# F-053 · Verificaciones MANUAL (pendientes, todas del humano)

Ningún agente ha lanzado ninguna de estas. El implementer no ha escrito nada
en Sigrid, ni real ni en modo pruebas (regla dura del encargo). Todas se
lanzan desde `services/dedicacion-transfer` **de la copia principal**, con
su `.venv`, una vez integrada la rama. Los `res.ide` 537323 y 2080292 son los
dos delegados de `tasks.md`. Los `registro_id` de prueba son ficticios
(993001…, fuera de los de incidencias y testigos).

```
cd services/dedicacion-transfer
```

## M1 · R29 · Antes de nada: el estado real (SOLO LECTURA)

```
.venv/Scripts/python.exe prueba_escritura_porcentajes.py delegacion --ano 2026 --permitir-modo-real
```

`--permitir-modo-real` aquí significa «mira la obra GG real», no «escribe»:
la fase solo hace tres `SELECT` parametrizados (partes del año de GG, líneas
del de la marca por mes y recurso, y cuántas `porcentajes:` de delegados).

Esperado:
- «de delegación (marca 'COSTE DELEGACI' o synckey del alta): 1», y es `PT26/00109`, `est` En registro.
- «… en 2026, en cualquier parte: 0» (ninguna línea de delegado registrada
  por la plataforma).

Si sale más de un parte con la marca, o `PT26/00109` cerrado: **parar** y
avisar al líder (las líneas de los delegados se omitirían por ambiguas o por
`parte_cerrado`).

**Tiempo de «traer de Sigrid» de 11/2026 (review O1, SOLO LECTURA).** Las dos
lecturas de `existentes` llevan con F-053 un `OR` y un `LIKE` sobre `con.res`
que pueden perder el índice de `hmo(ano, mes)`. Se miden con la consulta de
`dev` (el mismo cliente sin la marca, que es exactamente el SQL de antes) y
con la de F-053, alternadas, en PowerShell:

```
@'
import time
import prueba_escritura_porcentajes as s
from config.settings import get_settings
st = get_settings()
for vuelta in (1, 2):
    for nombre, con_marca in (("dev  ", False), ("F-053", True)):
        c = s._cliente(st)
        if not con_marca:
            c._marca_deleg = None
        t0 = time.perf_counter()
        n = len(c.lineas_mensuales_del_periodo(1, 2026, 11))
        v = len(c.lineas_por_synckey_del_periodo(1, 2026, 11, "porcentajes:vin:"))
        print(vuelta, nombre, n, "mensuales", v, "vinculados",
              round(time.perf_counter() - t0, 1), "s")
'@ | .venv/Scripts/python.exe -
```

Esperado: F-053 con las mismas filas que `dev` (más las de los delegados que
haya en el parte de delegación de noviembre, hoy ninguna) y un tiempo del
mismo orden. Si F-053 pasa de 60 s o de tres veces el de `dev`: **parar** y
avisar al líder antes de desplegar (`sigrid-api` corta a 230 s y esta lectura
corre en cada «Traer de Sigrid» y en las sobrantes).
Si cualquiera de las dos lecturas con la marca **falla** (error de SQL o de
`sigrid-api`), **parar** antes de desplegar: es la primera ejecución real de la
concatenación `? + CAST(m.ano AS VARCHAR(4))` de D2 bis (review O9).

## M2 · R28 · Preflight en pruebas (no escribe)

Requisito: `OBRA_PRUEBAS_FORZAR=true` en el `.env` local del transfer (lo
pone el humano; ningún agente toca `.env`).

```
.venv/Scripts/python.exe prueba_escritura_porcentajes.py preflight --ano 2026 --mes 11 --obra 0694 --recurso 537323 --recurso 2080292 --porcentaje 0.2
.venv/Scripts/python.exe prueba_escritura_porcentajes.py preflight --ano 2026 --mes 11 --obra 0725 --recurso 537323 --recurso 2080292 --porcentaje 0.2 --registro 993101
```

Esperado (cada uno):
- «Propuesta recurso N: CP.7 (delegacion)» en la 0694 y `CP.07` en la 0725.
- El aviso de alta del parte de delegación **de la 0404** de 2026 (en pruebas
  no se mira GG).
- Acciones `insertar` con la partida de delegación de la obra de origen, la
  cuenta del recurso y `can` 0,2. Nada escrito.

## M3 · R28 · Ejecutar en pruebas (ESCRIBE en la 0404: autorización expresa)

Solo con autorización expresa del humano para esta acción concreta.

```
.venv/Scripts/python.exe prueba_escritura_porcentajes.py ejecutar --confirmar --ano 2026 --mes 11 --obra 0694 --recurso 537323 --recurso 2080292 --porcentaje 0.2
.venv/Scripts/python.exe prueba_escritura_porcentajes.py ejecutar --confirmar --ano 2026 --mes 11 --obra 0725 --recurso 537323 --recurso 2080292 --porcentaje 0.2 --registro 993101
.venv/Scripts/python.exe prueba_escritura_porcentajes.py verificar --ano 2026 --mes 11 --obra 0694 --recurso 537323 --recurso 2080292 --porcentaje 0.2
.venv/Scripts/python.exe prueba_escritura_porcentajes.py delegacion --ano 2026
```

Esperado:
- **Un** parte de la 0404 con la marca: `hmo.mes` 12, `fec` 20261231, En
  registro, `synckey porcentajes:delegacion:2026`, descripción con la marca
  de pruebas.
- Cada línea: `obride` 0404, `ano/mes` 2026/11, `fec` 20261130, `can` 0,2,
  `pre` = `reshor.pre` del recurso, `synckey porcentajes:…`, `tex` con
  `PRUEBA-PORC`.
- **Repetir** los dos `ejecutar` no crea otro parte ni duplica líneas (todo
  `ya_registrado`).

## M4 · R28 · Revisión con Administración y limpieza

Revisar M3 en la pantalla de Sigrid con Administración y anotar aquí su
conformidad. El parte que crea el transfer se reconoce también por su
`hmo.synckey` (D2 bis): Administración puede cambiar su descripción. Pedirles
solo (D2, design §9) que **no quiten «COSTE DELEGACI»** de la descripción de
`PT26/00109`, que crearon a mano y no tiene `synckey`: sin la marca, el
transfer dejaría de verlo y crearía otro parte de delegación de 2026
(`docs/INTEGRACION.md` §7). Limpiar las líneas solo con el OK del humano:

```
.venv/Scripts/python.exe prueba_escritura_porcentajes.py limpiar
.venv/Scripts/python.exe prueba_escritura_porcentajes.py limpiar --confirmar
```

El primero es el dry-run. El parte de pruebas de la 0404 se queda para las
pruebas siguientes (el script no borra cabeceras).

**Lo que deja M3 en la 0404 (review O4).** El parte de delegación de pruebas
vive en **12/2026 de la 0404** (`hmo.mes` 12). Mientras siga ahí y la 0404 no
tenga otro parte En registro de diciembre, las pruebas normales (no de
delegados) de 12/2026 en modo pruebas saldrán omitidas «sin mensual» (R22) y
el transfer **no** creará el mensual de diciembre de la 0404 (no hay alta si
el único En registro es el de delegación). Para probar diciembre en la 0404
hay que crear antes su mensual de diciembre en Sigrid (Administración) o
cerrar ese parte de pruebas; noviembre y los demás meses no se ven afectados.

Conformidad de Administración: _pendiente_.

## M5 · R29 · Tras desplegar transfer → api → front (real, sin ejecutar)

1. Esperar a que la cola recalcule las propuestas de los delegados: su celda
   Partida enseña «partida de delegación».
2. Lanzar el preflight real de 11/2026 de los dos delegados desde el modal de
   registro, **sin ejecutar**.
3. Revisarlo con Administración antes de ejecutar.

Esperado: acciones al parte `PT26/00109` (sin alta), la partida CP de
delegación de cada obra y la cuenta del recurso en el centro de cada obra.

## M6 · R22 · Antes de registrar diciembre de 2026

Administración crea el parte mensual de GG de diciembre. Comprobarlo:

```
.venv/Scripts/python.exe prueba_escritura_porcentajes.py delegacion --ano 2026 --permitir-modo-real
```

Esperado: un mensual de diciembre En registro de GG **aparte** de
`PT26/00109`. Sin él, las líneas normales de GG de diciembre se omiten con el
motivo que pide el mensual (no hay alta).

## Prueba de humo del líder, 2026-12-05 (a petición del humano, SOLO LECTURA)

Ya con F-053 en `dev`, desde la copia principal. `OBRA_PRUEBAS_FORZAR=false` solo en esos procesos y **solo** fases que no escriben
(`preflight` y lecturas): el transfer local sigue en modo pruebas. Nada escrito en Sigrid.

- **Delegado probado:** recurso 537323 (MO/0017, tipo 99). Su 2026 está entero en el PT26/00109 de GG a la CP.7/CP.07 de cada obra, a mano
  (`nuestras` 0); en 11/2026 no tiene nada.
- **Preflight 11/2026**, `--obra 0702 --porcentaje 0.25` y `--obra 0727 --porcentaje 0.05`: las dos a `escribir` en el **PT26/00109**
  (`existe=True`, sin alta), partida **CP.7** (`paride` 387740) y **CP.07** (`paride` 417001), método `delegacion`, cuentas 0702.CIMO01 y
  0727.CIMO01, `pre` 9000, `tot` 2250 y 450. Igual que las líneas de octubre de Administración (mismos `paride`, `pre`, `tot` y cuenta). **CUMPLE.**
- **`delegacion --ano 2026 --permitir-modo-real`:** 12 partes de GG en 2026; de delegación, solo el PT26/00109 (mes 12, est 1). **CUMPLE.**
- **M1 (O9, primera ejecución real de la concatenación de D2 bis):** sin error y con las mismas filas (20 mensuales, 23 vinculados). Tiempo, tres
  vueltas alternadas: mensual 1,0-1,3 s (`dev`) frente a 3,9-4,5 s (F-053), unas 3,5 veces; el par, ~2,2 s frente a ~6 s (2,7 veces). El total
  queda bajo el umbral y la lectura mensual sola lo supera: **el humano decidió abrir mejora (F-086)**, no bloquea el despliegue.

## Verificaciones del líder tras desplegar, 2026-12-07 (a petición del humano: «verifica tú m2 a m5»)

- **Confirmación del humano (2026-12-07):** el PT26/00109 de GG es el parte en el que debe escribir la feature de delegados, o crearlo si no
  existe. Es lo implementado (D2, D2 bis). En Sigrid (SOLO LECTURA), los dos delegados (537323 y 2080292) tienen 2026 entero hasta octubre
  ahí, a mano (109 y 51 líneas, CP.7/CP.07 de cada obra, hora MDEL); hasta 12/2025 iban al mensual de cada obra. Noviembre, libre.
- **M2: CUMPLE** (modo pruebas, `/health` del transfer local `modo_pruebas: true`). 0694: CP.7; 0725: CP.07; aviso de alta del parte de
  delegación de la 0404 (PT26/00430); `escribir` con `can` 0,2, cuenta 0404.CIMO01. Nada escrito.
- **M3: CUMPLE**, lanzada por el líder con autorización expresa del humano («m3 lánzalo pero si vas a escribir hazlo en el año 2100»),
  modo pruebas, **año 2100** en vez de 2026 (no gasta numeración de 2026 ni bloquea diciembre de 2026 en la 0404). Creado en la 0404 el
  **PT00/00001** (`hmo` 2889089): mes 12, `fec` 21001231, En registro, `synckey porcentajes:delegacion:2100`, descripción con la marca y
  `(PRUEBA-PORC)`. Cuatro líneas (`hmores` 417411-417414): `obride` 0404, 2100/11, `fec` 21001130, `can` 0,2, `pre` 9000, CP.7 (0694) y
  CP.07 (0725), `synckey porcentajes:9930xx/9931xx`, `tex` `PRUEBA-PORC`. Repetir los dos `ejecutar`: todo `ya_registrado`, ni parte ni
  líneas nuevas. Comandos: los de M3 con `--ano 2100`. Limpieza (`limpiar --confirmar`) solo con OK del humano; la cabecera se queda.
- **M5:** el preflight real (SOLO LECTURA) quedó hecho en la prueba de humo del 2026-12-05; falta verlo en la app desplegada (lo hace el humano).
- **M6:** el humano dice que el parte de diciembre «es el que has encontrado» (el PT26/00109). Preflight real SOLO LECTURA de un
  trabajador normal (1079538) al 65 % en GG en 12/2026: **omitido**, «el único parte En registro de la obra GG en 12/2026 es el de
  delegación PT26/00109: no se registra en él ni se crea otro» (R22). **CERRADA por el humano el 2026-12-09 («ok»):** comportamiento aceptado. Los delegados y sus vinculados van al PT26/00109; los
  trabajadores normales de GG en diciembre esperan al mensual de diciembre, que Administración crea cada mes (PT25/00473 en 2025,
  PT26/00429 en noviembre). Que el transfer lo cree él, solo con una mejora aparte que cambie R22. Antes: **NO ENCONTRADO** el 2026-12-07 pese a que el humano lo dio por creado: en GG (empresa 1) solo hay de 2026 los mensuales de enero a
  noviembre y el PT26/00109; ningún parte de diciembre aparte.
- **Vinculados de los delegados (2026-12-07, a petición del humano: «también los recursos derivados»):** preflight real SOLO LECTURA
  (`OBRA_PRUEBAS_FORZAR=false` solo en ese proceso, sin `ejecutar`) de 537323 al 25 % en la 0702 con sus cuatro vinculados (gasoil
  CO0001, teléfono TF0014, vehículo VE0038, caja CA0031). En 11/2026, titular y los cuatro a `escribir` en el **PT26/00109**, partida CP.7
  (método `titular`), horas OGAS, OTEL, MESVE y CO. En 1/2027, los mismos al **parte de delegación de 2027**, con el aviso de alta
  («la obra GG no tiene parte de delegación de 2027: se creará … antes de las líneas»). Es R17 + D2: **CUMPLE**, nada que cambiar. En
  Sigrid el PT26/00109 tiene además, a mano, los vinculados de los dos y 4 oficiales de 1ª albañil en 9/2026 (MO/0021, 0027, 0035, 0036):
  R22 supone que nadie más lo usa; las líneas ajenas no afectan al transfer (solo reconoce las `porcentajes:`).
