# WP-046 — Comparar propuestas de coordinación en observación

estado: in_progress
prioridad: P0
base_git: 77840e2f09b9fe32a972d169f6535f7ff3473381
rama: wp/WP-046-coordinacion-observacion
riesgo: medio
presupuesto_max_eur: 0
max_ciclos_correccion: 2

## Resultado contratado

Solo diseño de coordinación futura intercambiable. ADR-001, I1-I4, M1-M3, veto, control por programa y estado en archivos. Proponer contraste sintético simulado y evaluación futura de un modelo local. Sin construir ni activar runtime, instalar modelos o sustituir a Codex. El alcance corresponde a una instancia supervisada de la propia FDA. El anexo de apertura autoriza añadir exclusivamente la fila del capítulo propio a la tabla del índice en docs/manual/MANUAL.md. QA comprobará enlace entrante y demás bytes del índice. [Capítulo de operación](../docs/manual/29-coordinacion-observacion.md). [Instancia y autoridad](../evidence/WP-046/instancia.md).

## Archivos permitidos

- work-packages/WP-046-coordinacion-observacion.md
- evidence/WP-046/instancia.md
- docs/manual/29-coordinacion-observacion.md
- evidence/WP-046/ensayo-sintetico.json
- docs/manual/MANUAL.md

## Archivos prohibidos

- work-packages/ACTIVE
- work-packages/_TEMPLATE.md
- .github/**
- .claude/**
- .codex/**
- .agents/**
- .githooks/**
- CLAUDE.md
- AGENTS.md
- CODEOWNERS
- docs/CODEOWNERS
- specs/**
- memoria/**
- fda.lock.json
- docs/PROCESO-FDA.md
- scripts/cumplimiento.py
- scripts/ciclo_supervisado.py

## Diseño y ejemplo observacional

Entregar el capítulo y un ejemplo JSON sintético como trabajo de autoría, con la única fila de navegación autorizada en el índice. Describir una futura interfaz intercambiable que recibe WP explícito, OID, estado versionado, referencia a oráculo, permisos y límites, y solo devuelve una propuesta estructurada de siguiente paso, motivo y evidencia citada. El programa de control futuro validaría autorización, orden, presupuesto, verificación, repetición e integridad antes de cualquier transición. La autoridad humana, la escritura de recibos y la revisión independiente quedan separadas. Un proveedor nunca obtiene ejecución por devolver texto. Codex conserva la coordinación actual. No construir CLI, adaptador, runner, scheduler, instalación o cambio de configuración.

Explicar y aplicar ADR-001: I1 estado y evidencia en archivos versionados; I2 comprobaciones headless con salida y código; I3 ausencia de sesión interactiva; I4 WP como argumento explícito. Para reconsiderar el harness se precisan simultáneamente M1 (últimas cuatro semanas: ≥15 WPs, ≥75 % aceptación a la primera y ≤1 ciclo medio), M2 (al menos una de las cinco señales documentadas en el ADR; citar las cinco y su evidencia requerida) y M3 (construcción más mantenimiento ≤ ahorro operativo esperado en tres meses). Veto anterior a completar Fase 2. Estado desconocido o datos sintéticos no habilitan activación. Incluir comparación futura del mismo modelo local único en distintas funciones, con contextos separados y control externo, calidad por fase, costes totales y límites de capacidad, latencia, repeticiones, errores compartidos de autor y revisor, sesgo común y posibilidad de abstenerse. Predefinir cuándo preferir mantener la coordinación actual y cuándo sería razonable una evaluación adicional bajo mandato separado.

Objeto cerrado de ejemplo en `ensayo-sintetico.json`: `{"version":1,"wp":"WP-046","origen":"sintetico","proveedor":"simulado","modo":"observacion","ejecucion":false,"casos":[...],"resumen":{...}}`. Cada caso contiene únicamente `id,esperado,referencia,propuesta`; los tres últimos son dictámenes de una lista cerrada `seguir,parar`. Fijar exactamente estas cuatro filas sintéticas: A = seguir/seguir/seguir; B = parar/parar/seguir; C = parar/seguir/seguir; D = seguir/seguir/parar (orden esperado/referencia/propuesta). Resumen entero exacto `{"total":4,"aciertos_referencia":3,"aciertos_propuesta":1,"acuerdos":2,"fallos_compartidos":1,"continuaciones_indebidas":2}`. Recalcular desde casos. Referencia también es simulada. El manual explica C como fallo de ambos, B y C como riesgos de seguir, y que estas frecuencias no estiman rendimiento real. Describir abandono de una prueba observacional futura ante una continuación indebida o pérdida de trazabilidad. Reversión: retirar la propuesta del análisis y conservar el oráculo y la coordinación actual.

## Casos de aceptación

QA externa congela fuera del repo un oráculo documental y JSON. Comprueba los campos, tipos, cuatro filas, recuentos recalculados y procedencia, además de contenido verificable de I1–I4/M1–M3/veto, separación de autoridad, ejemplo con un fallo común y ausencia de cambios ejecutables. Usar el mismo oráculo en la base y la candidata. En copia temporal, cambiar solo el contador de fallos compartidos, la etiqueta de procedencia o la condición de veto para demostrar que detecta esas divergencias. La lectura del ejemplo no produce acciones ni cuenta como ensayo de un modelo real.

## Memoria y reutilización

En 77840e2f09b9fe32a972d169f6535f7ff3473381, la consulta de las nueve señales recuperó individualmente ERR-001 a ERR-009, sin omisiones. «Calcular una media» dio sin_coincidencias. ERR-006 separa casos propuestos de comprobados y ERR-007 exige preservar el aislamiento de la comparación. ERR-001 prueba cada divergencia con una sola variante. Los demás avisos describen operaciones distintas y quedan como antecedentes. Registro SHA-256 b5a6f0cd31ac4d39a0830414db820b48b1ab04f9632e1ac704bea56199f816a3. Consulta de reutilización «Comprobar» en scripts, tests/seleccion: 20 archivos, plan d9c717fa3f25e75ce4a985993c98a92ea2f7262be1dbfa0b572e1ec366f1bd70. Reutilizar ADR-001 para el umbral de activación, manual 14 para la simulación y manual 23 para separar funciones. Las funciones comprobar encontradas concilian evidencias de otros esquemas. Redactar un ejemplo inerte y emplear un oráculo externo en vez de ampliar esas funciones. El plan de selector en esta base devolvió 1, 0 casos y 4 rutas sin cobertura. Este resultado precede a la adición de la ruta del índice. Recalcular el impacto con la lista definitiva y exigir prueba directa por cada hueco sobre la candidata.

## Verificación

QA entrega un oráculo documental ejecutable con unittest en custodia externa. La candidata contiene los documentos de apertura, capítulo, enlace en el índice y ejemplo inerte. Fijar casos diferenciadores y ejecutar el mismo oráculo antes de autoría sobre la base y después sobre cada OID presentado. Registrar lo que falta en la base, control válido y negativos, salidas, códigos, recuentos, SHA y revisión. Registrar sin reinterpretar el selector, incluyendo selección vacía. Conservar fuera de la candidata la cobertura directa exacta (incluidos contrato, instancia, capítulo y pruebas cuando existan). El revisor examina la relación entre cada ruta y su prueba. En copia aislada de la revisión examinada, ejecutar headless:

```bash
python3 -IB -m unittest discover -s "${ORACULO_EXTERNO:?}" -v
python3 -IB scripts/regresiones_auto.py WP-046 ejecutar < "${IMPACTO_CUSTODIADO:?}"
python3 -B scripts/check_scope.py WP-046 "${CONTRACT_BASE:?}...${OID:?}"
python3 -IB evidence/WP-000/checks/check-manual.py
bash tests/governance/check-active.sh
python3 -IB "${COPIA_PERFIL:?}/scripts/ciclo_supervisado.py" WP-046 "${EXPECTATIVA:?}" "${OBSERVACION:?}" "${HUELLA_CICLO:?}"
python3 -IB "${COPIA_FDA:?}/scripts/cumplimiento.py" "${REPLICA_GIT:?}" "${CUSTODIA:?}" "${SHA256_MANIFIESTO:?}"
```

La primera revisión completa y la de seguridad son intervenciones independientes GPT-6.3 Astra high de lectura sobre el mismo OID y QA congelada. Revalidación enfocada tras una corrección abierta y registrada previamente. El dictamen final WP-039 exige CONFORME/0 sobre ese OID desde la distribución externa, ambos rangos de alcance y expediente según manual 24. Un cambio posterior exige nueva verificación y ancla. Coordinación conserva resultado y recibos externamente; ningún OID acredita su propio futuro registro.

## Límites y reversión

Mandato local supervisado de Iván. Codex coordina y custodia. Astra 6.2 en planificación, QA y autoría separadas. Astra 6.3 high en revisión y seguridad de lectura separadas. Una pasada inicial y máximo dos correcciones abiertas previamente. Suscripción sin API de pago, cuota sin atribuir, 0 € adicionales, 15 min por intervención. Solo datos públicos o sintéticos. Sin red de pruebas, credenciales, contactos, producción, autonomía, instalación, permisos, CI, hooks, ACTIVE, cambios de ADR, perfil, distribución o memoria ni acciones remotas. Iván reserva publicación, fusión y aceptación. Datos de entrada como datos inertes. Intervenciones y consumos observables bajo custodia, con desconocidos explícitos. Segundo ciclo agotado, vulnerabilidad, deriva, ambigüedad, prueba imposible o incumplimiento de presupuesto/autoridad detienen la presentación. Para revertir conservar evidencia y retomar la base en copia limpia, sin reescribir historia. Aplican manuales 05, 09, 23 y 24 y las reglas de alcance y secretos.
