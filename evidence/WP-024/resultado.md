# Resultado técnico de WP-024

**APTO técnico para PR tras C1.** Seis comandos correctos, cero fallidos.
Cinco criterios cumplidos, ninguno incumplido ni sin evaluar. Se conserva la
[verificación inicial](verificacion.log), el [resumen de casos previos](regresion-previa-C1.log)
y la [verificación completa tras C1](verificacion-C1.log) con 31 pruebas.
Ver la [revisión independiente y el cierre de hallazgos](ciclos.md).

| Criterio | Resultado | Evidencia |
|---|---|---|
| A | Cumple | Pruebas de CLI con Codex JSONL y Claude JSON. Incluyen fallo con consumo, ausencia de terminal, caché, razonamiento, subagentes, eliminación del texto de ejemplo y sesión en SHA-256. |
| B | Cumple | Grupos y cruce de fase, capa y modelo, pasos acumulados y tarifa sin mezclar con el importe del instrumento. En la demostración sintética del manual 12, 11 100 tokens, 0,25 USD de origen, 0,0112 USD estimados y total incompleto. Casos de minutos humanos y aceptación con datos y sin ellos. |
| C | Cumple | La suite contrasta inventario, ID y sesión repetidos, WP ajeno, negativos, incoherencias, JSON truncado, claves duplicadas y diferencia con el total externo. El modo estricto distingue avisos de entrada inválida. |
| D | Cumple | Extracto R2 de WP-018 con huella preservada. R2-C1 aporta 4,1209296 USD y R2-C2 aporta 1,5545106 USD pese al fallo. Total de 5,6754402 USD, equivalente a 5,02340255 EUR aproximadamente al tipo histórico. El desglose de Sonnet suma 5,6693732 USD y el de Haiku 0,006067 USD. Sin doble conteo. |
| E | Cumple | Regresiones completas de WP-022, sondas de [aislamiento](previa.md), reposo y alcance conformes. Manual 12 e índice actualizados. La revisión independiente incluye la seguridad de las entradas. |

**Cobertura.** Dos de dos invocaciones y dos importes en la transición histórica
R2, no en la totalidad de WP-018. Se pueden sumar 10 308 818 tokens de los
tres bloques de modelo con contadores completos. Faltan datos de caché de Haiku
en C2. Tiempo humano desconocido. La transición quedó bloqueada. No hay coste
por entrega aceptada. La atribución a implementación y alcance se realizó
retrospectivamente. Se preservó el expediente original.

**Límites y deuda.** Falta observar una ejecución nueva autorizada de principio
a fin. El uso de esta sesión de escritorio no está disponible por invocación.
Se requiere conectar explícitamente stdout y proporcionar el contexto del WP.
El lector no garantiza que el inventario esté completo ni valida la autenticidad
de los datos. No modifica agentes, CI, facturación, permisos o ejecución.
La batería nueva es local. No se afirma ahorro ni cierre económico.

El primer commit solo añadió el WP. Después solo cambió el estado del contrato.
Se contrastó el diff completo con main y se aplicó check_scope desde la
[base contractual](CONTRACT_BASE). Se conservaron los casos originales y se
añadieron regresiones. Los bloques JSON por líneas preservan los espacios y
saltos de línea de las salidas.

**Ficha del 19-12-2026.** Preparación, demostración histórica y decisión
técnica en la misma jornada. Tiempo humano y [cuota](cost.md) desconocidos.
Una cifra conciliada puede coexistir con lagunas en los contadores de tokens.
Pendiente fusión humana y contraste en vivo al disponer de una ejecución con
salida compatible. Continúa la pausa de producto durante el paréntesis.
