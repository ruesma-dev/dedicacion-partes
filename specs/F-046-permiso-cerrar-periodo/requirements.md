# F-046 · Cerrar y reabrir el periodo, solo para ciertos usuarios

Pedida por el humano el 2026-10-07 («que cerrar y abrir solo sea posible en
ciertos usuarios») y confirmada por negocio el 2026-11-22 (punto 6): «abrir y
cerrar solo ciertos usuarios (Juan, Carmen y Miguel Ángel)». Hoy cualquiera
pulsa «Cerrar periodo» y «Reabrir».

Servicios: **api** (decide el permiso y guarda quién) y **front** (solo oculta
los botones según lo que dice la api). El transfer no cambia. Detalle en
`design.md`; las decisiones D1-D8 (design §13) están **abiertas** y estos
requisitos se escriben con la recomendada (a) en todas: si el humano elige
otra, la spec se rehace antes de implementar.

## 0. Glosario

- **Usuario**: el valor de `X-Usuario` que recibe la api, que escribe el proxy
  del front desde `X-MS-CLIENT-PRINCIPAL-NAME` de Easy Auth (la cuenta de
  Entra, normalmente `nombre@dominio`); sin cabecera, `local`
  (`deps.py::obtener_usuario`, hoy).
- **Autorizados**: las cuentas de la variable `USUARIOS_CIERRE_PERIODO` de la
  api (D2, D3). Sus valores reales **no entran en el repositorio** (R3).
- **Clave de usuario**: `domain/deshacer.py::clave_usuario` (sin espacios en
  los extremos, sin distinguir mayúsculas), la misma de deshacer (F-027).

## 1. Configuración (api)

R1. El sistema debe leer los autorizados de `USUARIOS_CIERRE_PERIODO`: cuentas
separadas por comas o puntos y coma, cada una sin espacios en los extremos y
sin entradas vacías; una variable vacía o ausente es **ninguna** cuenta (D7).
(capa: unit)

R2. El sistema debe considerar autorizado a un usuario si y solo si su clave de
usuario coincide con la de alguna cuenta de la lista (` Ana.Perez@x ` casa con
`ana.perez@x`; `ana` no casa con `ana.perez@x`). (capa: unit)

R3. El repositorio no debe contener ninguna cuenta real: el `.env.example` de
la api declara `USUARIOS_CIERRE_PERIODO=local` y `infra/` toma el valor de la
copia local ignorada (`00_vars_dedicacion.local.ps1`), nunca de un literal con
`@`. (capa: unit)

## 2. Cerrar y reabrir (api)

R4. CUANDO un autorizado pide `POST /api/v1/periodos/{a}/{m}/cerrar`, el
sistema debe dejar el periodo `CERRADO` y responder 200 con el `PeriodoOut` de
hoy. (capa: unit)

R5. CUANDO un autorizado pide `POST /api/v1/periodos/{a}/{m}/reabrir`, el
sistema debe dejar el periodo `ABIERTO` y responder 200 con el `PeriodoOut` de
hoy. (capa: unit)

R6. SI quien pide cerrar o reabrir no está autorizado, ENTONCES el sistema debe
responder **403** con `{"error": "Cerrar y reabrir el periodo está reservado a
los usuarios autorizados; «<usuario>» no lo está."}` sin cambiar el periodo ni
hacer `commit`. El mensaje no enumera a los autorizados. (capa: unit)

R7. SI la lista de autorizados está vacía, ENTONCES el sistema debe responder
403 a cualquiera que pida cerrar o reabrir, `local` incluido. (capa: unit)

R8. El sistema debe comprobar el permiso **antes** que la existencia del
periodo: un no autorizado recibe 403 también para un periodo inexistente; un
autorizado, el 404 de hoy. (capa: unit)

R9. SI la petición no trae `X-Usuario`, ENTONCES el sistema debe tratarla como
`local`, como hoy, y solo la deja cerrar o reabrir si `local` está en la lista.
(capa: unit)

R10. El sistema no debe exigir permiso nuevo en ninguna otra ruta: con un
usuario no autorizado, guardar la fila de un trabajador en un periodo abierto
sigue respondiendo como hoy. (capa: unit)

## 3. Quién y cuándo (api)

R11. CUANDO un autorizado cierra un periodo, el sistema debe guardar en
`periodo` `cerrado_en` (la hora, como hoy) y `cerrado_por` (el usuario tal
cual llega, sin normalizar). (capa: unit)

R12. CUANDO un autorizado reabre un periodo, el sistema debe guardar
`reabierto_en` y `reabierto_por`, y dejar `cerrado_en` y `cerrado_por` a nulo
(como hoy `cerrado_en`). Un cierre posterior no borra `reabierto_*`. (capa:
unit)

R13. Las columnas `cerrado_por`, `reabierto_en` y `reabierto_por` deben
declararse en `orm_models.py`, nulables, y el arranque debe añadirlas a una base
ya creada por `esquema.py` (sin DDL a mano). (capa: unit)

R14. CUANDO se cierra o se reabre con éxito, el sistema debe escribir un log
INFO con la acción, el periodo y el usuario (`[periodo] cerrado 11/2026 por
<usuario>`); un 403 queda en el WARNING de siempre de los errores de dominio.
(capa: unit)

R15. El `PeriodoOut` y el resto de respuestas no deben cambiar por R11-R12:
quién cerró no se enseña en pantalla (D6). (capa: unit)

## 4. Lo que sabe y enseña el front

R16. El sistema debe incluir en la respuesta de `GET …/cuadrante` el campo
`puede_cerrar_periodo` (booleano) del usuario que pregunta, con la regla de
R1, R2 y R9, tanto con el periodo abierto como cerrado. (capa: unit)

R17. MIENTRAS el cuadrante no traiga `puede_cerrar_periodo: true` (`false` o
la clave ausente), el front debe ocultar «Cerrar periodo» y «Reabrir»; el
aviso «Periodo cerrado: solo lectura.» se sigue enseñando con el mes cerrado
(D5). (capa: unit)

R18. MIENTRAS el cuadrante traiga `puede_cerrar_periodo: true`, el front debe
enseñar «Cerrar periodo» con el mes abierto y «Reabrir» con el mes cerrado,
como hoy. (capa: unit)

R19. SI la api responde 403 a cerrar o reabrir, ENTONCES el front debe enseñar
su mensaje en el aviso de error, como cualquier otro error, sin recargar el
periodo. `app.js` no guarda ninguna lista de usuarios. (capa: unit)

R20. El resto de la cabecera (copiar mes, sincronizar, completar, registrar,
exportar) debe pintarse igual con y sin permiso. (capa: unit)

## 5. Documentación y despliegue

R21. `docs/ARCHITECTURE.md` debe llevar la regla `#regla-cierre` (quién,
cómo se compara, 403, quién y cuándo, lista vacía) y `docs/INTEGRACION.md` la
variable en §3 y el 403 y `puede_cerrar_periodo` en §5 y en la cadena de
identidad. (capa: unit)

R22. `infra/create_api_dedicacion.ps1` debe pasar `USUARIOS_CIERRE_PERIODO` a
la Container App desde la variable de la copia local, y avisar sin abortar si
viene vacía; `infra/README_dedicacion.md` debe llevar el paso MANUAL para la app
ya creada (design §9). (capa: unit)

R23. `azure-apps/dedicacion.md` debe nombrar la variable (sin valores) en §3 y
la decisión de cierre en la cadena de identidad, en un commit aparte del
repositorio del ecosistema (design §12). Verificación: revisión del reviewer
(C3 quater).

R24. El humano debe probarlo en local con un usuario autorizado y otro no
(design §10, M1). Verificación: MANUAL (humano).

## 6. Tests anteriores que cambian (lista CERRADA)

- `services/dedicacion-api/tests/test_f034_rutas.py`: `CAMPOS_CUADRANTE` gana
  `"puede_cerrar_periodo"` (R16). Su criterio, «la respuesta del cuadrante
  tiene exactamente estos campos», no cambia.

Cualquier otro test en rojo por esta feature ⇒ **PARA** y `blocked`.
