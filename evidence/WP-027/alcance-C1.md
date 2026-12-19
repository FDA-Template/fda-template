# Alcance y resultados de regresión en C1

La primera batería tras corregir H1 en f62b30a devolvió 0 en los siete
primeros comandos y 1 en el octavo. Al reproducir la comprobación se obtuvo
lo siguiente, con el SHA de HEAD, la clasificación de Git y los dos objetos
de la ruta de WP-026 en main y en HEAD antes del veredicto.

```text
f62b30ab936e386a622865ca69aaff1a5078550c
C054	evidence/WP-026/verificacion.log	evidence/WP-027/verificacion.log
a0384f260d82561629c3b29099148ca418def8c7
a0384f260d82561629c3b29099148ca418def8c7
VIOLACION
{"motivo": "fuera_de_permitidos", "patron": null, "rol": "origen", "ruta": "evidence/WP-026/verificacion.log"}
EXIT 1
```

El control aplica detección de copias incluso a archivos de origen sin cambios.
El registro inicial de WP-027 se generó ejecutando los comandos en fac3238.
Ambos WPs ejecutan la misma biblioteca y la línea JSON de sus 50 casos
representa gran parte del registro. La ruta de WP-026 conserva exactamente
el mismo objeto Git. No se modifica ninguna ruta de aquella entrega.

Para facilitar la inspección de cada resultado en WP-027 se presenta el
objeto de regresiones con sangría. Se comprueba que al serializarlo otra vez
con los separadores originales se recupera la línea íntegra, incluido su
orden. El registro inicial en bf58f65 sigue disponible en el historial.
Se repite la batería completa sin cambiar su base, el verificador, las
pruebas, la política de alcance ni las opciones de Git.
