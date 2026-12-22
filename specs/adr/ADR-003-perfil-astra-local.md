# ADR-003. Perfil Astra local temporal

**Decisión del operador del 21 de diciembre de 2026.** Autoriza WP-038 y los encargos separados WP-035, WP-036 y WP-037. Acota para estas instancias la elección de runtime de ADR-001 y el reparto de DEC-010 y DEC-018. Se conservan I1 a I4, los antecedentes y la pausa ordinaria.

| Aspecto | Decisión local |
|---|---|
| Asignación | GPT-6.2 Astra planifica, redacta y realiza QA en contextos distintos. GPT-6.3 Astra high revisa en lectura, incluida seguridad, y revalida correcciones. Ante fallo se detiene el encargo. Sin sustitución, Claude, agentes históricos ni complementos en cuarentena. |
| Llamada al cliente | Solo el modelo contratado recibe la tarea aislada de su fase. Registrar la llamada efectiva. El cliente queda separado del código probado. El reparto de funciones por sí solo no demuestra aislamiento del cliente. |
| Aislamiento de prueba | Usar copias independientes, material público o ficticio y pruebas sintéticas sin red, credenciales ni datos de usuario. Custodiar y comprobar contrato y oráculo fuera de la candidata. |
| Permisos | Solo ramas y commits locales con contrato y evaluación congelados. Autoría y QA producen contenido en lectura. Codex coordina, transporta y verifica, sin aportar implementación. Sin cambios en `ACTIVE`, permisos, runtime, CI, hooks, cuentas o despliegues. Sin push, PR ni fusión delegada. |
| Coste | Máximo 0 EUR adicionales, solo cuota de suscripción. Anotar contadores disponibles y lagunas. El uso sin medir queda sin atribución económica. |

Se autoriza un pase inicial y hasta dos correcciones por WP, abiertas antes de cada intento. El expediente acredita exclusivamente la instancia supervisada. Integrar, adoptar la mejora como política o reanudar producto requiere otra decisión del operador.
