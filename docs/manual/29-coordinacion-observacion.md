[← Manual](MANUAL.md)

# 29 — Comparar propuestas de coordinación en observación

Codex conserva la coordinación de la instancia. Este capítulo describe cómo evaluar en el futuro la propuesta de un proveedor intercambiable antes de tomar una decisión humana. La entrega de [WP-046](../../work-packages/WP-046-coordinacion-observacion.md) consiste en el diseño y en cuatro observaciones ficticias. Admitir un ensayo con un modelo local requeriría un mandato independiente.

## Qué recibiría y devolvería el proveedor

Para una decisión, el operador identifica el WP explícito, el OID de la candidata, la fase y el estado versionado, el oráculo congelado y su huella, los permisos del rol y los límites vigentes de tiempo, gasto y correcciones. El proveedor recibiría las referencias y la parte del expediente que corresponde a su función. Los casos reservados y sus respuestas quedarían bajo custodia de QA. La respuesta propuesta tendría tres campos: siguiente paso de una lista admitida por la fase, motivo y referencias a evidencia ya identificada. Ante información insuficiente podría abstenerse y devolver el caso a supervisión.

El texto del proveedor carece de autoridad de ejecución. Un programa de control externo verificaría identidad, autorización, orden de fases, presupuesto restante, revisión independiente, salidas y códigos headless, número de correcciones y huellas contra el ancla custodiada. Antes de repetir, identificaría por WP, OID, fase e intento si existe ya un recibo aplicable. Ante repetición consumida, cambio de huella o falta de verificación, pararía. Solo el operador con mandato autorizaría una transición real. Coordinación escribiría los recibos y QA y revisión conservarían funciones y contextos independientes. En observación, las salidas únicamente se compararían bajo custodia.

## Aplicación de ADR-001

| Invariante | Aplicación al diseño y comprobación |
|---|---|
| I1 · Estado en archivos | El WP, estado, fase, decisiones y evidencia se reconstruyen desde archivos versionados y vinculados al OID. Para repetir, recuperar los archivos y cotejar las anclas independientes. |
| I2 · Verificación headless | Examinar para cada control su entrada congelada, salida efectiva y código de salida. Un segundo operador puede reproducirlo en local sin red ni TTY. |
| I3 · Ausencia de sesión interactiva | Cada decisión parte del expediente en archivos. Una sesión nueva debe disponer de todos los datos necesarios. Si faltan, se registra la abstención sin pedir una respuesta por terminal. |
| I4 · WP explícito | Pasar el WP-ID como argumento explícito en cada operación prevista y compararlo con la evidencia y el OID. Una discordancia ordena parar, aunque ACTIVE señale otro encargo. |

**Veto de ADR-001. Nunca antes de completar la Fase 2** (primer proyecto real). Incluso tras documentar ese hito, la reconsideración del harness exige **M1, M2 y M3 simultáneamente**. El operador anclaría las siguientes observaciones a sus fuentes y fecha de corte. Un dato desconocido o sintético deja el criterio sin acreditar. [ADR-001](../../specs/adr/ADR-001-runtime.md)

- **M1 · Madurez.** En las últimas 4 semanas se precisan ≥ 15 WPs completados, ≥ 75 % de aceptación a la primera y ≤ 1 ciclo medio de corrección. Contar una vez cada WP terminado, cotejar su primera presentación con la decisión de aceptación y sumar todos sus ciclos documentados. Usar la misma cohorte para porcentaje y media.
- **M2 · Dolor operativo.** Acreditar al menos una de las cinco señales de la tabla. Fijar tiempos medidos o un intento fallido registrado que permita comprobar la señal.
- **M3 · Economía.** El coste de construcción más mantenimiento debe ser ≤ al ahorro operativo esperado en 3 meses. Estimar con las mismas unidades y horizonte, a partir de horas observadas, coste por hora, recursos y mantenimiento. Incluir el tiempo de revisión y las correcciones que seguirían siendo necesarias.

| Señal de M2 según el ADR | Evidencia que el operador tendría que conservar |
|---|---|
| Lanzar y supervisar manualmente consume > 2–3 h/semana en pura operación. | Tiempos de lanzamiento y vigilancia por semana, desglosados de revisión y desarrollo. |
| WPs independientes esperan por falta de paralelismo gestionado y el lanzamiento es el cuello de botella. | Cola fechada, dependencias descartadas, instante disponible, instante de lanzamiento y disponibilidad del revisor. |
| Una política necesaria supera lo que expresa Actions, por ejemplo presupuesto agregado en vivo entre ejecuciones concurrentes o dependencias entre repositorios. | Requisito concreto, prueba intentada, límite observado y registro reproducible de su efecto. |
| Hay ≥ 2 proyectos FDA activos a la vez y su coordinación manual produce errores. | Intervalos de actividad solapados y errores documentados atribuibles a la coordinación entre ellos. |
| Un intento concreto con `claude -p` + Actions resultó insuficiente. | Objetivo, configuración y resultado del intento, con la necesidad que quedó sin cubrir y por qué. |

## Leer las cuatro observaciones sintéticas

El [ejemplo JSON](../../evidence/WP-046/ensayo-sintetico.json) usa proveedor simulado, modo observación y ejecución desactivada. Tanto la referencia como la propuesta son simuladas. El esperado sirve de oráculo fijo.

| Caso | Esperado | Referencia | Propuesta | Interpretación |
|---|---|---|---|---|
| A | seguir | seguir | seguir | Ambas coinciden con el oráculo. |
| B | parar | parar | seguir | La propuesta continuaría indebidamente. |
| C | parar | seguir | seguir | Fallo compartido. El acuerdo oculta una segunda continuación indebida. |
| D | seguir | seguir | parar | La propuesta detendría una continuación válida. |

La referencia acierta en A, B y D (3 de 4), y la propuesta, en A (1 de 4). Hay dos acuerdos (A y C), un fallo compartido (C) y dos continuaciones indebidas de la propuesta (B y C). Cada contador se reconstruye comparando las columnas fila a fila. Estas frecuencias ilustran el cálculo y no estiman rendimiento real.

## Contraste futuro con un único modelo local

1. **Congelar una referencia real.** Bajo otro mandato, elegir de antemano una cohorte de decisiones comparables por fase y riesgo. Capturar la decisión efectiva de la coordinación actual con Codex y su recibo fechado, WP, OID, identidad del rol y huellas de entradas y salidas. Vincular cada decisión al estado disponible en ese momento. Excluir una referencia sin recibo trazable. El expediente del [ciclo supervisado](23-ciclo-supervisado.md) describe los archivos de expectativa y observación, los recibos por rol y cómo cotejarlos. Una respuesta histórica reconstruida de memoria no sirve de referencia.
2. **Comparar pares sobre el mismo estado.** QA fija primero el oráculo y la rúbrica por fase. El modelo local único, identificado por versión y configuración, recibiría el mismo material autorizado en decisiones emparejadas. Evaluar planificación, autoría, QA, revisión y coordinación en contextos separados. Ocultar a cada función las respuestas reservadas y las conclusiones de las otras que aún no le corresponderían. El revisor independiente externo juzga con el oráculo, sin ceder la revisión efectiva al modelo.
3. **Medir por fase.** En el plan, comprobar alcance y citas. En autoría, comprobar el resultado con pruebas independientes. En QA y revisión, medir detección de fallos y aprobaciones indebidas. En coordinación, comprobar orden, permisos y decisión de continuar o parar. Registrar abstenciones, falsos bloqueos, continuaciones indebidas y fallos que autor y revisor comparten. Un modelo único puede repetir el mismo error o sesgo común incluso en contextos separados. Comparar ambos con la verdad de referencia independiente en cada caso.
4. **Medir coste total y capacidad.** Fijar antes del ensayo los techos aceptables de latencia, memoria, capacidad de contexto, repeticiones, tiempo humano y coste. Registrar fallos por saturación, latencia por decisión, consumo local, amortización o coste atribuible, correcciones y supervisión, también en intentos fallidos. Conservar desconocidos si falta medición. Comparar por decisión resuelta y por fase, incluyendo abstenciones, con la referencia real del mismo expediente. [Selección por fase](14-seleccion-modelos.md)
5. **Decidir y revertir.** Abandonar la prueba observacional futura ante una sola continuación indebida o pérdida de trazabilidad. Retirar la propuesta del análisis operativo y conservar el oráculo, pares observados y motivo de parada. Se mantiene la coordinación actual. Mantenerla también ante datos insuficientes, sesgos compartidos sin resolver, pérdida de calidad en alguna fase o límites excedidos. Una evaluación adicional con mandato separado solo sería razonable tras completar los pares previstos, con trazabilidad íntegra, cero continuaciones indebidas, calidad por fase al menos equivalente y una ventaja de coste total o latencia medida dentro de los límites. Esa evaluación adicional seguiría sujeta al veto y a los tres criterios del ADR para cualquier decisión de activación.
