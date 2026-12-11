<!-- progress/explore_F-090.md -->
# F-090 · Exploración (líder, 2026-12-11, solo lectura)

## Lo pedido (correo de Administración, 2026-12-11)

- Retenciones: en el parte de gastos generales de delegación «no se han
  volcado los porcentajes en el orden estimado»; algunas líneas cayeron
  «entre meses anteriores» y las bajó a mano al final.
- Dirección de Administración y Control de Costes: en el resto de partes el
  recurso va seguido de sus auxiliares; en este no. Orden que pide:
  **obra → recurso principal → recursos auxiliares**.
- Lo de la caja de obra que falta no es un fallo: aún no la han volcado.

## Cómo está el parte en Sigrid

Lectura de `hmores` del parte de delegación de 2026 (`hmo.ano = 2026`, `con.res`
con «DELEGACION»), por `pos`. Delegados A y B (recursos distintos, sin obras en
común en noviembre).

- **Hasta octubre** lo puso Administración a mano, sin `synckey`: por mes, un
  delegado con todas sus obras por código y después el otro; en cada obra, la
  línea `MDEL` y detrás sus auxiliares. Todo a 64 de distancia.
- **Noviembre** lo registró el transfer (`porcentajes:…`), obra a obra por
  código (los `ide` lo enseñan: 0678, 0692, 0694, 0697, 0702, 0704, 0707…).
  Un tramo, tal cual (`pos` · `ide` · obra · hora):

```
48258 418090 0702 MDEL      48283 418195 0707 OGAS
48270 418167 0707 MDEL      48296 418196 0707 OTEL
48272 418202 0709 MDEL      48309 418197 0707 MESVE
48274 418214 0709 OGAS      48322 418108 0702 OGAS
48276 418215 0709 OTEL      48386 418109 0702 OTEL
48278 418216 0709 MESVE     48450 418110 0702 MESVE
```

El tramo cuadra con el cálculo: la 0707 tiene por ancla el `MDEL` de la 0702
(48258) y no sus auxiliares; hueco hasta 48322, peso 1 + 3 de reserva ⇒ paso
`64 // 5 = 12` ⇒ 48270. La 0709, igual sobre la 0707 (`(48283-48270)//5 = 2`).

## Causa

1. `EjecutarRegistro` de la api (`registro_sigrid.py`, `ejecutar`) llama al
   transfer **una vez por obra y en serie**; el parte de delegación es **uno por
   año para todas las obras** (F-053).
2. `_posiciones_fase_t` (`registro_pipeline.py`) pasa a `ancla_persona` solo los
   `registro_id` de las acciones de esa petición: los vinculados de la obra
   anterior del mismo delegado no cuentan, y su titular sí (por `M*`). El ancla
   se queda en el titular anterior y el bloque entra entre él y sus vinculados.
3. `ancla_persona` no mira el mes: la primera obra del mes toma por ancla el
   último `MDEL` del mes anterior, cuyos auxiliares (de Administración, sin
   `synckey`) no cuentan. El bloque entra en el mes anterior.

En un parte normal (una obra y un mes) no pasa ni lo uno ni lo otro.

## Lo aprobado por el humano (2026-12-11, «ok»)

En el parte de delegación, cada obra nueva va **entera al final**, con el
titular y sus vinculados juntos. Al registrar por código de obra queda obra →
delegado → auxiliares; los delegados salen mezclados porque manda la obra. Solo
el transfer; los demás partes, como en F-079. Lo ya escrito no se mueve.

## Medida para D1: ¿pasa en otros partes? (2026-12-11, solo lectura)

Partes de noviembre con líneas nuestras (los de octubre son de antes de F-079):

- **Postventa (`POSTV2`)**: 198 líneas, 57 titulares, 10 personas con líneas en
  varias obras. **23 titulares con sus auxiliares separados**, y en los 23 lo
  que hay en medio es de la misma persona (la primera causa de este informe).
- **Partes de obra**: uno solo (un titular), por una línea puesta a mano en
  medio. No es este defecto.
- Parte de delegación: 12 de 19, ya con lo que Retenciones ha movido a mano.
