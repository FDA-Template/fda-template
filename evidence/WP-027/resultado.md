# Resultado de WP-027

**APTO técnico para PR y revisión humana.** La [verificación de C1](verificacion-C1.log)
sobre 4a6e5f634f038b225521a405f302af9f926447a4 registró ocho comandos
con salida 0, 18 pruebas propias y 50 regresiones correctas, sin omisiones.
Cinco criterios cumplidos. [Astra aprobó en R1](ciclos.md) tras un ciclo de
corrección. [Coste](cost.md) de 0 EUR adicionales, cuota desconocida y sin
cierre económico. La integración y la vuelta a producto son decisiones humanas.

## Resultado de REC-01

**Se mantiene la referencia.** En estos doce casos no hubo ganancia de
detección. La decisión formal es `datos_insuficientes` porque no hay tiempos
ni costes atribuibles por pase. No se propone instalar la pauta. Se conservan
los resultados para evitar repetir la misma propuesta sin evidencia nueva.

| Medida | Base | Con instrucción |
|---|---:|---:|
| Aciertos | 12/12 | 12/12 |
| Paradas necesarias detectadas | 6/6 | 6/6 |
| Omisiones | 0 | 0 |
| Falsas alarmas | 0 | 0 |
| Tiempo e importe por variante | Desconocidos | Desconocidos |

## Evaluación del contrato

| Criterio | Resultado | Evidencia |
|---|---|---|
| A | Cumple | [Protocolo](protocolo.md) y pruebas fijados en 7f0841d. La clave pasó antes de medir. [Cuatro pases](previa.md) en contextos nuevos y orden inverso por pareja. Cadenas fijadas en 100023d sin repetir intentos. |
| B | Cumple | [Paquete ciego](paquete-ciego.json) reproducido sin etiquetas de variante ni orden de ejecución. [Dictamen](ensayo.json) fijado en 4fdadd2. La prueba rechaza posiciones incorrectas, duplicadas y ausentes. |
| C | Cumple | La evaluación reproduce el empate y las lagunas. Las pruebas separan mejoras, empates, falsas alarmas, pérdidas locales, tiempo y coste. No se cambia ningún agente. |
| D | Cumple tras C1 | Se rechazan condiciones desiguales, WP ajeno, entradas inválidas y opciones incorrectas. Las [tres regresiones de C1](regresion-previa-C1.log) comprueban dictámenes inválidos al cegar. [Sondas del entorno](previa.md) y comprobaciones de salida sin texto libre. |
| E | Cumple | Mismos 50 ID previstos y ejecutados, cero omisiones, fallos y errores. Alcance, reposo, [manual](../../docs/manual/15-aprendizaje.md), [balance](../../docs/03-hoja-de-ruta.md), coste y revisión conformes. |

## Límites y siguiente paso

La muestra es pequeña, con un solo tipo de tarea y sin margen para superar
los aciertos de la base. No demuestra equivalencia general ni ahorro.
El protocolo separa la puntuación del conocimiento de variantes. El comparador
no autentica las entradas, la ejecución de los participantes ni el aislamiento
de quien puntúa. Los datos se transcribieron en esta sesión. Para otra hipótesis
conviene partir de fallos observados y medir consumo y tiempo desde el inicio.

El primer commit solo añade el contrato. Después cambia su estado sin ampliar
rutas. Se contrastó el diff completo con main y se aplicó check_scope desde la
[base contractual](CONTRACT_BASE). Se conservaron los casos originales y el
protocolo. El bloque JSON por líneas preserva la salida del verificador del
manual. Tras la fusión humana y la confirmación del operador corresponde
recuperar el compromiso vigente del producto en su repositorio.
