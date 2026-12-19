# Correcciones de WP-023

| Ciclo | Candidata y revisión de origen | Hallazgos autorizados | Inicio UTC | Estado | Resultado, verificaciones y revalidación | Uso |
|---|---|---|---|---|---|---|
| C1 | 0e3b73fe7132a656b034e99ab8b2750f10c7ad49 · Astra R0 | H1, H2, H3 | 2026-12-19T17:59:10Z | cerrado | 341fe0f62d7dbdfb1a62ff731692956c35b2b0df · verificacion-C1.log · R1 NO APTO, H2 y H3 cerrados, H1 pendiente | Una pasada y una revalidación, cuota desconocida, 0 EUR adicionales |
| C2 | 105d850c728ef96853bdc6a7c5135f35e33a2985 · Astra R1 | H1 | 2026-12-19T18:00:40Z | cerrado | 72ec70c5febc778a249709b8c8ee6f45140b1d9d · verificacion-C2.log · R2 APTO | Una pasada y una revalidación, cuota desconocida, 0 EUR adicionales |

**R0 · NO APTO.** Revisión de GPT-6.3 Astra high, contexto nuevo, solo lectura y
lente de seguridad. Las pruebas y la integración de PR 90 constan en la evidencia.
La revisión estática identifica tres incumplimientos que se corrigen juntos.

- H1. Una fila Markdown sin barras exteriores puede ocultar un intento abierto y
  dejar visibles las pruebas del anterior. Reconocer las dos variantes y probarlo.
- H2. Opciones repetidas de repositorio o revisión pueden sustituir el valor
  anterior. Rechazarlas en cualquier orden antes de consultar Git.
- H3. El manual 09 debe explicitar la pausa de producto y la condición de salida
  de la hoja de ruta. No se amplía la autoridad sobre otros WPs.

**R1 · NO APTO.** La misma revisora comprobó H1 a H3 y sus efectos directos.
H2 y H3 resueltos. La normalización de H1 deja sin detectar una fila truncada
con el número de ciclo entre barras exteriores. Puede reaparecer el éxito de
C1 al encontrar una fila de C2 sin datos. Se acota C2 a rechazar esa entrada y
a su prueba de regresión. La apertura de C1 se registró en 037105e.

**R2 · APTO.** La misma revisora comprobó el residual de H1 y sus efectos
directos sin ejecutar código. C2 se abrió en 7d792cd antes de corregir. En
72ec70c se rechazan las filas truncadas antes de consultar el resultado anterior,
manteniendo las cuatro variantes de tabla admitidas. La evidencia de da5b77f
acredita los cuatro fallos previos y 19 pruebas posteriores correctas, con seis
comandos de salida 0. Dos ciclos consumidos de dos. No se autoriza otra pasada.
