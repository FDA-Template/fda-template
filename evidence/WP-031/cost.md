# WP-031 · Coste de localizar duplicaciones

```
estado_coste: no_disponible
causa: La sesión de escritorio no ofrece desglose de tokens, cuota e importe por fase del detector.
wp_id: WP-031
operador: @ivanes189
presupuesto_eur: 0
```

El operador aceptó el 19-12-2026 autoría de Codex y cuota desconocida para
verificación técnica y PR de esta entrega. El límite adicional de 0 EUR se
respetó. No se contrató ningún proveedor ni se invocaron modelos de pago.

| Actividad | Fuente y límites de la medición |
|---|---|
| Planificación de Codex | Consultas locales de memoria, descubrimiento y reutilización. Sin cuota atribuible al análisis. |
| Implementación y QA | El detector lee objetos Git locales. La prueba de quince casos y los dos contrastes no requieren llamadas de IA. Los tiempos de proceso no miden horas humanas. |
| Revisión de código y seguridad | Astra en lectura independiente. Sin contadores de uso por pase. |
| Publicación | Coordinación Codex. Sin datos de coste de sesión ni minutos del operador. |

Las tasas de detección y falsas alarmas no permiten calcular un ahorro.
Se conserva la incertidumbre de cuota y consumo. No hay cierre económico ni
autorización para enlazar automáticamente otra mejora.
