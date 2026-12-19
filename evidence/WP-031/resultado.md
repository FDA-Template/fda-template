# Resultado de WP-031

**APTO técnico para PR y revisión humana.** La [verificación final](verificacion-C1.log)
sobre 5f41533971cffdbe15fa9704846e0d0b3029ef80 registra once comandos con salida
0 y 104 pruebas satisfactorias. Cinco criterios cumplidos. [Astra aprobó tras
un ciclo](ciclos.md). [Coste](cost.md) de 0 EUR adicionales con cuota
desconocida y sin cierre económico.

## Qué encontró

- En scripts de las PR 92 y 93 se pasó de una a dos apariciones de la lógica
  de validación de claves repetidas. El detector localizó [objeto en diagnóstico](../../scripts/diagnostico.py#L19)
  y [objeto en regresiones](../../scripts/regresiones.py#L31). Se invierte el
  orden de la igualdad de longitudes. Revisar la diferencia entre los errores
  que producen sus validadores antes de extraer una función común. Sin cambios
  en esas funciones ni autorización de refactorización.
- Entre la integración de PR 98 y la candidata de C1 pasaron de 132 a 140
  las funciones analizadas en scripts. Sin avisos nuevos ni omisiones. El
  [contraste ampliado](ampliacion-C1.log) incluyó las pruebas del cambio.
  De 22 a 25 archivos y de 252 a 280 funciones analizadas. Sin avisos nuevos.
  Se excluyeron tres entradas y dieciséis funciones triviales en la candidata.

## Medición previa a cualquier bloqueo

| Etiqueta de referencia | Con aviso | Sin aviso | Total |
|---|---:|---:|---:|
| Duplicación | 6 | 1 | 7 |
| Similitud legítima | 1 | 7 | 8 |

Detección del 85,7 % y tasa de falsas alarmas del 12,5 % sobre los
[quince pares fijados](../../tests/duplicaciones/casos.json). La fórmula de
la media con paso intermedio se omitió. La comisión y el descuento con
porcentaje idéntico deben poder cambiar independientemente. Es una falsa
alarma de reutilización aunque las operaciones actuales coincidan. La muestra
es pequeña y dirigida. Conservar los avisos sin veto y medir en uso real.

## Evaluación

| Criterio | Resultado | Evidencia |
|---|---|---|
| A | Cumple | [Pruebas](../../tests/duplicaciones/test_duplicaciones.py) y medición de copias sintácticas, cambios de nombres, métodos asíncronos, altas simultáneas y diferencias relevantes de operadores, literales, atributos y referencias externas. |
| B | Cumple | Comparación de revisiones fijadas, movimientos, borrados, modificación interna, duplicación heredada, recuento adicional, orden y tope con omisiones visibles. |
| C | Cumple | Medición reproducible, histórico con un aviso y salida 0, análisis propio y ampliación con las pruebas. Sin bloqueo por hallazgos. |
| D | Cumple tras C1 | [Preparación](previa.md), controles de Git, raíces, enlaces, tamaños, salida truncada, ausencia de ejecución y [regresión de compilación](regresion-previa-C1.log). |
| E | Cumple | 18 pruebas propias, 20 de reutilización, 16 de descubrimiento y los 50 ID previstos de regresión sin omisiones. Reposo, alcance, coste, plantilla, [manual](../../docs/manual/19-duplicaciones.md), [ruta](../../docs/03-hoja-de-ruta.md) y revisión conformes. |

## Límites, aprendizaje y siguiente paso

La comprobación requiere incluir el comando en la verificación de cada WP
Python y repetirlo tras corregir. Solo abarca revisiones confirmadas en Git,
raíces autorizadas y funciones completas elegibles. Los cambios de estructura
pueden ocultar copias. Un resultado sin avisos no demuestra ausencia de deuda.
El fallo H1 es candidato para la memoria en una actualización autorizada.
No se modifica el ejecutor ni se activa un bloqueo automático.

Pendientes revisión y fusión humanas. Sigue el punto 5, incorporar y
seleccionar regresiones automáticamente, con autoridad propia. Se mantiene la
pausa de producto. Sin estimación de ahorro ni validación sobre datos privados.
