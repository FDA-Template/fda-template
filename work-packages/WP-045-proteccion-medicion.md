# WP-045 — Comparar la protección de ramas y medir la intervención

estado: in_progress
prioridad: P0
base_git: 77840e2f09b9fe32a972d169f6535f7ff3473381
rama: wp/WP-045-proteccion-medicion
riesgo: alto
presupuesto_max_eur: 0
max_ciclos_correccion: 2

## Resultado contratado

Política local de ramas principales, viabilidad, permisos, coste y reversión. Medir intervención, ciclos y recurrencia distinguiendo una causa de seis incidencias. Ninguna activación ni afirmación remota. El alcance corresponde a una instancia supervisada de la propia FDA. El anexo de apertura autoriza añadir exclusivamente la fila del capítulo propio a la tabla del índice en docs/manual/MANUAL.md. QA comprobará enlace entrante y demás bytes del índice. [Capítulo de operación](../docs/manual/28-proteccion-medicion.md). [Instancia y autoridad](../evidence/WP-045/instancia.md).

## Archivos permitidos

- work-packages/WP-045-proteccion-medicion.md
- evidence/WP-045/instancia.md
- docs/manual/28-proteccion-medicion.md
- scripts/proteccion_medicion.py
- tests/proteccion_medicion/test_proteccion_medicion.py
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

## Interfaz local

`python3 -IB scripts/proteccion_medicion.py WP politica|medir < entrada.json`. Herramienta pura sobre stdin. La única fuente de resultados de política es la simulación local. Sin Git de escritura, llamadas a proveedores, consultas a cuentas o mutaciones. El manual compara política escrita, revisión local de alcance y regla de repositorio/rama principal con PR, aprobación independiente y control requerido. Explica qué puede imponer cada opción, derechos necesarios, viabilidad según plan y permisos, posibles excepciones/bypass, trabajo/coste adicional desconocido, reversión al estado anterior por el operador y evidencia necesaria para verificarlo. Los precios, permisos y activaciones efectivos requieren evidencia externa específica. No atribuirlos al ejemplo.

`politica` acepta exactamente `{"wp":"WP-900","origen":"sintetico","principal":"main","destino":"main","via":"push","revision":false,"controles":true}`. Ramas como nombres simples ASCII alfanuméricos, guion o guion bajo de 1..64 caracteres. `via` admite push o pr. `revision` es aprobación independiente y `controles` es comprobación de todos los controles requeridos, ambos booleanos. En destino principal, solo pr + revisión + controles produce `{"simulado":"permitir"}`; los demás producen `{"simulado":"denegar"}`. Otra rama produce `{"simulado":"fuera_de_politica"}`. Código 0 para las tres decisiones correctamente simuladas. El manual incluye un push directo, una PR sin revisión y una PR conforme para main y explica cómo fijar otra principal.

`medir` acepta exactamente `{"wp":"WP-900","origen":"sintetico","lotes":[{"id":"L1","intervenciones":2,"minutos":7,"correcciones":1,"incidencias":["A","A"]}]}`. Origen es sintetico o real y afecta a todo el conjunto; cada invocación se informa por separado. Sin mezclar cohortes ni incluir identificadores de proyectos reales. Lotes observados en orden cronológico, IDs de lote únicos y códigos de causa con patrón `[A-Za-z0-9_-]{1,32}`. 1..100 lotes. Intervenciones, minutos, correcciones son totales observados del lote, enteros no negativos o null. Incidencias es lista de hasta 1000 códigos, uno por incidencia con causa comprobada, o null si se desconoce. Un lote solo cuenta como recurrencia cuando una causa documentada reaparece en otro lote posterior. Nunca contar seis repeticiones en un mismo lote como seis causas o recurrencias.

Salida exacta `{"origen":"sintetico","lotes":1,"intervenciones":2,"minutos":7,"correcciones":1,"incidencias":2,"causas":1,"recurrencias":0}` (0). Intervenciones, minutos y correcciones se suman por separado. Cada total desconocido devuelve null si falta alguna medición necesaria para él. Incidencias cuenta entradas; causas cuenta códigos distintos del conjunto; recurrencias suma por lote cuántas causas distintas ya estaban en lotes anteriores. Un lote con incidencias null deja los tres totales causales null. Una lista vacía medida vale cero. Uso, origen, tipos, duplicados JSON o campos inválidos: `{"estado":"invalido"}` (2). El ejemplo y las pruebas publicados contienen solo datos sintéticos. Las mediciones reales se mantienen separadas bajo su custodia. El manual identifica como desconocido todo denominador ausente, describe comparabilidad antes/después e indica qué mejoras futuras podrían comprobarse.

## Casos de aceptación

Probar ambas principales main/trunk, push, PR sin revisión, controles fallidos, PR conforme y otra rama. Mostrar que los resultados se etiquetan como simulación y que el programa no consulta ni altera un servicio, repo o rama. Seis incidencias A en L1 dan 6 incidencias, 1 causa y 0 recurrencias; [A,A,B] en L2 produce totales 9, 2 y 1. Contrastar lista vacía y null, minutos nulos con correcciones conocidas, valor negativo con otro campo desconocido, WP discordante, simulación con origen real, duplicados y lotes repetidos. Verificar dos invocaciones de medición, con cohortes distintas y sin estado entre ellas.

Para esta CLI usar Python 3.11 estándar en local, argumentos posicionales únicos, WP-NNN explícito, JSON UTF-8 de esquema cerrado, claves únicas, enteros distintos de booleanos y entradas acotadas (máximo 128 KiB por documento propio). OID y SHA-256 usan hexadecimales minúsculos completos. Salida JSON única y mínima, sin eco de entradas, trazas ni instrucciones ejecutables. Los archivos externos de datos deben ser regulares, sin enlaces y custodiados fuera del control de autoría. La réplica Git, cuando corresponda, debe ser local, completa y saneada.

## Memoria y reutilización

En 77840e2f09b9fe32a972d169f6535f7ff3473381, la consulta de las nueve señales recuperó individualmente ERR-001 a ERR-009, sin omisiones. «Calcular una media» dio sin_coincidencias. ERR-001 prueba negativa con un solo cambio y ERR-005 comprobar cifras negativas incluso si otra medida es desconocida. ERR-002 conserva todos los ciclos observados. Los demás avisos describen operaciones distintas y quedan como antecedentes. Registro SHA-256 b5a6f0cd31ac4d39a0830414db820b48b1ab04f9632e1ac704bea56199f816a3. Consulta de reutilización «Informe» en scripts, tests/metricas: 20 archivos, plan 06da58ca37a9a0a91f20cb4f6eeaeb1c0fc2f0864c313055aacec3999663bc2f. Tomar de scripts/metricas.py y tests/metricas el tratamiento de desconocidos y el contraste de causas entre grupos. Su esquema por entrega no permite modelar directamente varias incidencias de la misma causa en un lote ni simular una política de rama. Conservar su interfaz y añadir el cálculo por lote independiente. El plan de selector en esta base devolvió 1, 0 casos y 5 rutas sin cobertura. Este resultado precede a la adición de la ruta del índice. Recalcular el impacto con la lista definitiva y exigir prueba directa por cada hueco sobre la candidata.

## Verificación

QA entrega test_proteccion_medicion.py. Coordinación congela los bytes y su SHA-256 fuera de autoría y transporta el mismo archivo a tests/proteccion_medicion/test_proteccion_medicion.py. Fijar casos diferenciadores y ejecutar el mismo oráculo antes de autoría sobre la base y después sobre cada OID presentado. Registrar lo que falta en la base, control válido y negativos, salidas, códigos, recuentos, SHA y revisión. Registrar sin reinterpretar el selector, incluyendo selección vacía. Conservar fuera de la candidata la cobertura directa exacta (incluidos contrato, instancia, capítulo y pruebas cuando existan). El revisor examina la relación entre cada ruta y su prueba. En copia aislada de la revisión examinada, ejecutar headless:

```bash
python3 -IB -m unittest discover -s tests/proteccion_medicion -v
python3 -IB scripts/regresiones_auto.py WP-045 ejecutar < "${IMPACTO_CUSTODIADO:?}"
python3 -IB scripts/duplicaciones.py WP-045 77840e2f09b9fe32a972d169f6535f7ff3473381 "${OID:?}" scripts tests/proteccion_medicion
python3 -B scripts/check_scope.py WP-045 "${CONTRACT_BASE:?}...${OID:?}"
python3 -IB evidence/WP-000/checks/check-manual.py
bash tests/governance/check-active.sh
python3 -IB "${COPIA_PERFIL:?}/scripts/ciclo_supervisado.py" WP-045 "${EXPECTATIVA:?}" "${OBSERVACION:?}" "${HUELLA_CICLO:?}"
python3 -IB "${COPIA_FDA:?}/scripts/cumplimiento.py" "${REPLICA_GIT:?}" "${CUSTODIA:?}" "${SHA256_MANIFIESTO:?}"
```

La primera revisión completa y la de seguridad son intervenciones independientes GPT-6.3 Astra high de lectura sobre el mismo OID y QA congelada. Revalidación enfocada tras una corrección abierta y registrada previamente. El dictamen final WP-039 exige CONFORME/0 sobre ese OID desde la distribución externa, ambos rangos de alcance y expediente según manual 24. Un cambio posterior exige nueva verificación y ancla. Coordinación conserva resultado y recibos externamente; ningún OID acredita su propio futuro registro.

## Límites y reversión

Mandato local supervisado de Iván. Codex coordina y custodia. Astra 6.2 en planificación, QA y autoría separadas. Astra 6.3 high en revisión y seguridad de lectura separadas. Una pasada inicial y máximo dos correcciones abiertas previamente. Suscripción sin API de pago, cuota sin atribuir, 0 € adicionales, 15 min por intervención. Solo datos públicos o sintéticos. Sin red de pruebas, credenciales, contactos, producción, autonomía, instalación, permisos, CI, hooks, ACTIVE, cambios de ADR, perfil, distribución o memoria ni acciones remotas. Iván reserva publicación, fusión y aceptación. Datos de entrada como datos inertes. Intervenciones y consumos observables bajo custodia, con desconocidos explícitos. Segundo ciclo agotado, vulnerabilidad, deriva, ambigüedad, prueba imposible o incumplimiento de presupuesto/autoridad detienen la presentación. Para revertir conservar evidencia y retomar la base en copia limpia, sin reescribir historia. Aplican manuales 05, 09, 23 y 24 y las reglas de alcance y secretos.
