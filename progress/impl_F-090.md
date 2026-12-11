<!-- progress/impl_F-090.md -->
# F-090 · Informe del implementer (`critico`)

## Fase RED (T1, 2026-12-11, con el código de antes)

```
pytest services/dedicacion-transfer/tests/test_f090_orden_delegacion.py -k "r1_ or r2_ or r3_ or r4_ or r5_ or r6_ or r12_ or r15_"
```

Salida real (recortada: el `E` de cada fallo):

```
r1[otro_mes_sin_synckey]      At index 1 diff: ('T1', 192) != ('prev', 640)
r1[otro_mes_nuestra]          At index 1 diff: ('T1', 192) != ('prev', 640)
r1[otra_obra_sin_synckey]     At index 1 diff: ('T1', 192) != ('prev', 640)
r1[otra_obra_nuestra]         At index 1 diff: ('T1', 192) != ('prev', 640)
r1_dos_lineas_de_un_delegado  At index 0 diff: ('T1', 272) != ('T1', 448)
r2_dos_delegados_por_nombre   At index 0 diff: ('T1', 80) != ('T2', 320)
r3_cada_obra_seguida          At index 1 diff: ('T1', 272) != ('prev', 320)
r4_el_parte_que_otro_crea     At index 0 diff: ('T1', 128) != ('T1', 704)
r5_una_obra_nueva_al_final    At index 0 diff: ('T2', 277) != ('T2', 448)
r6_otro_delegado              At index 0 diff: ('T5', 85) != ('T1', 192)
r6_otra_linea                 At index 0 diff: ('T1', 277) != ('T1', 448)
r6_titular_borrado_a_mano     At index 0 diff: ('T2', 85) != ('v1', 128)
r12_el_ciz                    At index 0 diff: ('T1', 76) != ('T1', 704)
r12_el_cierre_de_racha        At index 0 diff: 76 != 704
r12_el_ciz_titular_registrado At index 0 diff: ('inc:7:fin', 768) != ('inc:7:fin', 964)
r15_en_pruebas                At index 0 diff: ('T1', 80) != ('T1', 192)
16 failed, 1 passed in 2.99s
```

El que pasa es `r4_el_parte_recien_creado_desde_la_primera_linea`: en un parte
vacío no hay ancla (**sin RED**, como prevé T1). El otro R4 (el parte que crea
otra persona a la vez, ya con líneas) sí falla.

**R3, el tramo «Hoy» de design §3**, tal cual lo deja el código de antes:

```
prev 256 · T1 272 · T2 276 · T4 277 · v4 278 · v4 279 · v2 280 · v2 284 · v1 288 · v1 304 · prev 320 · prev 384 · T3 448 · v3 512
```

Coincide número a número con la tabla del diseño.

### Sin RED (T2)

Los 12 tests de R7-R11, R13, R14 y R16 fijan lo que no debe cambiar: pasan con
el código de antes (`12 passed, 17 deselected`) y después de T3. Ninguno monta
su escenario con R1, así que no hay que anotar ninguno como excepción.

### RED de T4 (`test_f090_docs.py`, antes de tocar los documentos)

```
test_f090_docs.py:36: assert 0 == 1            (la excepción no estaba en #regla-orden)
test_f090_docs.py:49: AssertionError: 2026-12-11
test_f090_docs.py:57: AssertionError: assert ('por obra y al final' in '**Cada línea, a su obra.** …')
test_f090_docs.py:65: ValueError: substring not found          ("Desde F-090" en INTEGRACION §1)
4 failed in 0.26s
```

## Documento del ecosistema (T7)

`C:/Users/pgris/PycharmProjects/azure-apps/dedicacion.md`, commit `49cdd0e`
(solo ese fichero), tras `git pull --rebase` sin cambios ni conflicto. **Sin
push**: lo hace el humano. Lleva la nota de cabecera «Pendiente de desplegar
(F-090)», la frase de §1 (fila `sigrid-api`) y la de §7 («Que Administración
reordene…»). Esas dos filas ya no eran copia literal de `INTEGRACION.md`: se ha
añadido lo mismo, marcado «sin desplegar», y se ha quitado de la de §7 el «sin
desplegar a 2026-12-03» de F-079, que está desplegada desde ese día.
