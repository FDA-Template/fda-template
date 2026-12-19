# Resultado de WP-026

**APTO técnico para PR y revisión humana.** La [verificación](verificacion.log)
sobre 46d3d6fcaa8ced96ab599f222912400eaf91d23d registró siete comandos con
salida 0. Pasaron 17 pruebas de selección y 50 regresiones, sin omisiones.
Cumplidos los cinco criterios. [Gasto adicional](cost.md) de 0 EUR, cuota
desconocida y sin cierre económico. La integración y aceptación son humanas.

**Revisión independiente R0.** GPT-6.3 Astra high, contexto nuevo, en lectura
y con revisión de seguridad. Dictamen APTO en e4ccfc13465f0d0bf0cead9533dbd25e5db66b0c.
Ningún ciclo de corrección consumido. La revisora contrastó las peticiones y
permisos, la precisión de las reservas, el gasto de fallos, la entrada acotada,
las pruebas originales y las evidencias. No encontró acceso a red, credenciales
ni permisos reales en el selector. Revisión estática, sin ejecutar la candidata.
Entre la versión verificada y R0 solo se añadió el registro de verificación.
La evidencia de cierre incluye además la prueba del saldo sobre R0.

| Criterio | Resultado | Evidencia |
|---|---|---|
| A | Cumple | Las pruebas interceptan siete peticiones por recorrido y contrastan modelo, permiso y límite. [Comparación](perfiles.json) de ahorro, equilibrado, intensivo y vuelta a ahorro. La revisión de plan o final incompatible impide la primera llamada. |
| B | Cumple | El saldo protege los límites futuros y la reserva adicional. Se prueban igualdad y diferencia mínima de 0,000000000001 EUR, variación del límite de revisión, saldo cero, proveedor ausente o inactivo, tarifa y tipo de cambio. La [comprobación de los dos techos](saldo.log) reproduce el ejemplo del manual. |
| C | Cumple | Siete recibos sintéticos en equilibrado, 56 000 tokens y 0,15 USD, equivalentes a 0,12 EUR con el cambio ficticio. Se comprueban grupos, caché, fallo facturado, importe desconocido, contexto no cotizable, exceso y discrepancias de modelo, permiso o precio. |
| D | Cumple | WP ajeno, perfil desconocido, duplicados, tamaños, importes, permisos ajenos al esquema y tipos inválidos rechazados. [Sondas de aislamiento](previa.md) y pruebas de la salida sin texto libre. |
| E | Cumple | Los 50 identificadores previstos de costes, diagnóstico y consumo coinciden en orden con los ejecutados. Cero omisiones, errores y fallos. Alcance, reposo, [manual](../../docs/manual/14-seleccion-modelos.md), [ruta](../../docs/03-hoja-de-ruta.md) y revisión conformes. |

**Límites y deuda.** El ensayo local trata la política como entrada de
confianza del operador. Los recibos y las tarifas de contraste proceden del
ejemplo controlado. Las cifras no demuestran ahorro ni rendimiento en vivo.
El ensayo cubre una pasada fija sin reintentos, conserva margen para corregir y
no acredita la identidad de un proveedor externo ni impone permisos reales.
Adoptar un ejecutor requeriría su propia decisión, controles de permisos,
límites efectivos y contraste independiente de telemetría y consumo.
Continúa la pausa de producto.

El primer commit solo añade el contrato. Después cambia su estado sin ampliar
rutas. Se contrastó el diff completo con main y se aplicó check_scope desde la
[base contractual](CONTRACT_BASE). Se conservaron los casos originales y el
ejemplo. El bloque JSON por líneas del verificador del manual preserva espacios
y saltos de línea de su salida.
