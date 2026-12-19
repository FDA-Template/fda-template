# WP-032 · Resultado de la incorporación y selección automática

**APTO técnico para PR y revisión humana.** Diez comandos con salida 0,
cinco criterios cumplidos y cero ciclos de corrección de dos disponibles.
[Verificación](verificacion.log) de 7d4d7d9c18170a71fdda06bc23e32e0ef97af6cb.
La aprobación técnica no implica fusión ni aceptación de uso.

## Demostración

| Cambio declarado | Previstas | Correctas | Fuera de selección interna | Pendientes |
|---|---:|---:|---:|---:|
| Detector de duplicaciones a riesgo bajo | 1 | 1 | 52 | 0 |
| Biblioteca en WP-032 a riesgo alto | 53 | 53 | 0 | 0 |

El [ejemplo](../../docs/manual/ejemplos/regresiones-auto.json) simula un cambio
posterior. El ID del plan coincide con el ejecutado. La prueba real de
WP-031 comprueba que un retorno fuera de función o dos parámetros con el
mismo nombre invalidan tanto la base como la candidata. Las cuatro variantes
[fallaron antes](../WP-031/regresion-previa-C1.log) y
[pasaron después](../WP-031/verificacion-C1.log). Se suman dos métodos de
[WP-029](../WP-029/ciclos.md) sobre importaciones, con dos variantes cada
uno. Los fallos previos se acreditan con registros versionados. Las revisiones
históricas de C1 no se reconstruyeron ni ejecutaron de nuevo.

En el [cambio de esta entrega](../../tests/regresiones_auto/cambio.json)
se incluyeron las cuatro rutas técnicas de scripts y pruebas. Coordinación
contrastó los 50 ID originales, en el mismo orden del plan previo, y las
tres incorporaciones. Se ejecutaron 53 métodos distintos sin omisiones.
La demostración de riesgo bajo repite uno de ellos. El manual, la plantilla,
el contrato y las evidencias se revisaron aparte. Las cinco pruebas de
interfaz se identifican por separado, sin atribuirles observaciones reales.

## Criterios de aceptación

| Criterio | Resultado | Contraste |
|---|---|---|
| A | Cumple | Tres altas derivadas del inventario y los registros de dos ciclos cerrados. Nueve huellas verificadas. Se rechazan archivos alterados, registros incompletos y altas sin acreditación. |
| B | Cumple | Se comprueban las uniones y dependencias y la progresión de 8 a 20 y 53 pruebas al variar el riesgo de un cambio de diagnóstico. La ejecución de la biblioteca amplía la cobertura sin retirar casos. |
| C | Cumple | El plan no carga clases ni ejecuta pruebas. Una ruta desconocida incluso con otra cubierta, un fallo, un error o una omisión no permiten éxito global. El ID pendiente queda identificado. |
| D | Cumple | 11 pruebas propias y 14 de la biblioteca anterior superadas. Se rechazan claves repetidas, tamaños, rutas e identificadores inválidos sin eco. [Sondas del aislamiento](previa.md) correctas. |
| E | Cumple | Reposo, alcance, manual, plantilla, hoja de ruta, contraste de duplicaciones y revisión independiente conformes. [Coste](cost.md) de 0 EUR adicionales con cuota desconocida y sin cierre económico. |

El detector analizó cinco raíces, de 20 a 22 archivos y de 196 a 213
funciones. Sin avisos nuevos ni resultados omitidos. En la candidata se
excluyeron cuatro entradas y once funciones triviales. Se conserva la
decisión de ampliar la biblioteca anterior.

## Revisión R0 y cierre de coordinación

GPT-6.3 Astra high en contexto independiente y solo lectura, con revisión de
código y seguridad sobre 84d9fef5f503247e8a469e2666ad0809ae67c3b2. **APTO técnico**
sin hallazgos bloqueantes ni vulnerabilidades identificadas en el perímetro
revisado. Contrastó los registros históricos y las fuentes fijadas sin ejecutar
la candidata. Verificó el contrato, la aceptación sin cambios, los 16 archivos
entonces presentes y las diez salidas. Solo se añade esta acta tras R0.

Coordinación comprobó el diff desde e2ab204fd0191c440804a36d756fcce027ad8184 frente al
[contrato fijado](CONTRACT_BASE). Su primer commit solo agrega el WP.
El verificador de alcance usa ese commit como base. Tras la revisión de
código solo hay evidencias. La integración queda en manos del operador.

**Límites y deuda.** El mapa de impacto es parcial. Se invoca con rutas
declaradas y debe contrastarse con el cambio real. Nuevas fuentes, cambios
de huellas o formatos de corrección distintos requieren revisión. Sin
estimación de ahorro ni cambios del ejecutor. El punto 6 exige autorización
propia. Negocio Belleza permanece en pausa.
