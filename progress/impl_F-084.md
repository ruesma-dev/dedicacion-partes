# F-084 · Informe del implementer (`critico`)

## Fase RED

### T1 · El parte anterior (R24-R28), con el código de antes

```
pytest services/dedicacion-transfer/tests/test_f084_parte_anterior.py
24 failed, 4 passed in 1.40s
```

Parte de esos 24 fallan solo porque `LineaHistorial` no tiene `hide` ni `fec`
(`TypeError`), que no dice nada de la regla. Por eso se repitió añadiendo
**únicamente** los dos campos, con `previa_en_obra` y las lecturas sin tocar:

```
r24_gana_la_ultima_escrita_no_la_de_mas_can            assert 2105 == 2108
r24_no_suma_can                                        assert 2105 == 2108
r24_la_fec_manda_sobre_el_ide                          assert None == 2105
r24_regularizacion_con_fec_atrasada                    assert 2108 == 2105
r24_una_linea_sin_can_positivo_no_cuenta[0|-0.5|None]  assert 2108 == 2105
r24_can_positivo_por_pequeno_que_sea_cuenta            assert 2105 == 2108
r24_solo_lineas_sin_can_positivo_va_al_casamiento[0|-1] assert Propuesta(paride=2105, …) is None
r24_misma_clave_en_dos_partidas_no_propone             assert 2105 is None
r24_el_empate_de_clave_es_solo_el_de_la_ultima         assert None == 2109
r24_de_la_fila_de_sigrid_a_la_propuesta                assert (2105, 'parte_anterior') == (2108, 'parte_anterior')
r26_origen_sin_las_de_otra_partida_del_mes             assert (2105, 'parte… · obra 0694') == (2108, …)
r27_el_historial_del_vinculado_tambien_la_ultima       assert (2105, 'parte… · obra 0694') == (2108, …)
r28_historial_partidas_lee_ide_y_fec                   "…p.res AS par_res FROM hmores h…" != "…p.res AS par_res, h.ide AS hide, h.fec AS fec FROM…"
r28_historial_de_vinculados_lee_ide_y_fec              ídem
r28_mapea_ide_y_fec[entero|texto]                      assert (0, 0) == (987654, 20260930)
19 failed, 9 passed in 1.06s
```

**Sin RED** (pasan con el código de antes): R25
(`la_ultima_de_baja_no_busca_otra_anterior`), R26
(`origen_con_las_lineas_de_ese_mes_y_esa_partida`), la parte de R27 que dice que
el paso (3) no cambia y `misma_clave_en_la_misma_partida_si_propone`. El segundo
test de R26 sí falla: su partida ganadora es la de R24.
