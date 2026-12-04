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
- «de delegación (marca 'COSTE DELEGACI'): 1», y es `PT26/00109`, `est` En registro.
- «… en 2026, en cualquier parte: 0» (ninguna línea de delegado registrada
  por la plataforma).

Si sale más de un parte con la marca, o `PT26/00109` cerrado: **parar** y
avisar al líder (las líneas de los delegados se omitirían por ambiguas o por
`parte_cerrado`).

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
conformidad. Limpiar las líneas solo con el OK del humano:

```
.venv/Scripts/python.exe prueba_escritura_porcentajes.py limpiar
.venv/Scripts/python.exe prueba_escritura_porcentajes.py limpiar --confirmar
```

El primero es el dry-run. El parte de pruebas de la 0404 se queda para las
pruebas siguientes (el script no borra cabeceras).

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
