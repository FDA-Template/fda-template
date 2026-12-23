# WP-043 — Prevenir regresiones antes de presentar la candidata

estado: in_progress
prioridad: P0
base_git: 77840e2f09b9fe32a972d169f6535f7ff3473381
rama: wp/WP-043-prevencion
riesgo: alto
presupuesto_max_eur: 0
max_ciclos_correccion: 2

## Resultado contratado

Exigir la consulta vigente y la selección real de regresiones. Demostrar ERR-008, ERR-009 y consulta neutra. Impedir que un hueco pase sin prueba directa verificable por ruta sobre la revisión. El alcance corresponde a una instancia supervisada de la propia FDA. El anexo de apertura autoriza añadir exclusivamente la fila del capítulo propio a la tabla del índice en docs/manual/MANUAL.md. QA comprobará enlace entrante y demás bytes del índice. [Capítulo de operación](../docs/manual/26-prevencion.md). [Instancia y autoridad](../evidence/WP-043/instancia.md).

## Archivos permitidos

- work-packages/WP-043-prevencion.md
- evidence/WP-043/instancia.md
- docs/manual/26-prevencion.md
- scripts/prevencion.py
- tests/prevencion/test_prevencion.py
- docs/manual/09-piloto-supervisado.md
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

## Interfaz de presentación

`python3 -IB scripts/prevencion.py WP OID FDA CUSTODIA ANCLA`. Coordinación fija OID y el SHA-256 ANCLA de `CUSTODIA/entrada.json` por canal externo. FDA es una copia limpia, saneada e inmutable de la base del mandato, separada de candidata y custodia. El operador de pruebas fija esa distribución y sus herramientas antes de ejecutar. Código de terceros, ejecutables, comandos o rutas de herramientas no se toman del JSON.

Entrada cerrada `{"wp":"WP-900","oid":"<40 hex>","tarea":"rutas de gobierno","riesgo":"alto","cambios":["docs/guia.md"],"recibo_sha256":"<64 hex o null>"}`. Coordinación obtiene `cambios` de la unión de rutas previstas y reales en ambos tramos Git sobre OID y ancla la entrada. Aplican tipos y límites de memoria y selector. Verificar la huella del registro vigente fijada en la instancia. Invocar realmente desde FDA, en aislamiento, `scripts/memoria_errores.py WP` con versión 1, WP y tarea del encargo, además de las tres consultas individuales «rutas de gobierno», «permiso ejecutable» y «calcular una media». Validar identidad, estado, cero omisiones, origen y referencia actuales de ERR-008 y ERR-009 y respuesta neutra vacía. Ejecutar realmente los tres métodos de cumplimiento del manual 16: `test_c1_gobierno_permitido_por_contrato`, `test_c1_transiciones_de_permiso`, `test_c1_ejecutable_nuevo`, con unittest, exigiendo tres métodos aprobados, sin omisiones. Ejecutar `scripts/regresiones_auto.py WP ejecutar` con versión 1, WP, riesgo y cambios fijados. Cotejar modo, identidad, estado, códigos, recuentos, posiciones sin cobertura y resultados individuales. Un fallo u omisión seleccionada bloquea incluso con prueba directa. Únicamente el código 1 explicado íntegramente por huecos admite cobertura adicional. Nunca reinterpretar el dictamen histórico del selector como verde.

Para huecos el SHA del recibo es obligatorio. `recibo.json` contiene exactamente `{"wp":"WP-900","oid":"<40 hex>","salida_sha256":"<64 hex>","total":1,"correctas":1,"rutas":["docs/guia.md"]}`. QA externa produce `salida.json` durante las pruebas independientes de OID, de forma `{"wp":"WP-900","oid":"<40 hex>","casos":[{"id":"D1","rutas":["docs/guia.md"],"resultado":"ok"}]}`. Coordinación verifica y custodia estos bytes y el vínculo entre pruebas reales y rutas. Comprobar ambos SHA, identidades, 1..10000 casos únicos por ID, todos ok, enteros exactos coincidentes y positivos. La unión de rutas de los casos debe igualar las del recibo y cubrir cada hueco del selector. Rutas del recibo limitadas a cambios, sin duplicados. Un SHA o una etiqueta de éxito sin estos bytes y ancla independiente nunca acredita ejecución. Si se aporta recibo, validarlo también sin huecos. Delimitar en el manual la responsabilidad de QA y el origen independiente del ancla.

Única salida `{"estado":"apto"}` (0) con todo verificado, `{"estado":"pendiente"}` (1) por regresión o falta de cobertura/recibo, `{"estado":"invalido"}` (2) por uso, esquema, identidad, lectura de una fuente declarada, huella o distribución inválidos. Sin eco de rutas ni tareas. En el manual 09, enlazar el capítulo y requerir estas comprobaciones antes de presentar bajo esta instancia. Mantener el selector, memoria y política históricos intactos.

## Casos de aceptación

Ejecutar control real con las dos señales y neutra, los tres métodos y selector en modo ejecutar. Usar al menos un cambio desconocido. Probar sin recibo, con cobertura completa y con una de dos rutas ausente. Desde un control válido alterar por separado OID, ancla, bytes de salida, recuento, ID duplicado, resultado, WP o registro vigente. Comprobar que una aserción conforme de la entrada no sustituye al proceso real, y que selecciones fallidas, incompletas por causa distinta de huecos o solo planificadas impiden presentar. Conservar código y salida efectivos de cada control y respuesta a la consulta del encargo.

Para esta CLI usar Python 3.11 estándar en local, argumentos posicionales únicos, WP-NNN explícito, JSON UTF-8 de esquema cerrado, claves únicas, enteros distintos de booleanos y entradas acotadas (máximo 128 KiB por documento propio). OID y SHA-256 usan hexadecimales minúsculos completos. Salida JSON única y mínima, sin eco de entradas, trazas ni instrucciones ejecutables. Los archivos externos de datos deben ser regulares, sin enlaces y custodiados fuera del control de autoría. La réplica Git, cuando corresponda, debe ser local, completa y saneada.

## Memoria y reutilización

En 77840e2f09b9fe32a972d169f6535f7ff3473381, la consulta de las nueve señales recuperó individualmente ERR-001 a ERR-009, sin omisiones. «Calcular una media» dio sin_coincidencias. ERR-001 una sola diferencia, ERR-006 una previsión no acredita ejecución, ERR-008 rutas protegidas y ERR-009 ambos sentidos de modo y nuevo ejecutable. Ejecutar los casos originales y el control neutro. Los demás avisos describen operaciones distintas y quedan como antecedentes. Registro SHA-256 b5a6f0cd31ac4d39a0830414db820b48b1ab04f9632e1ac704bea56199f816a3. Consulta de reutilización «Validar registro» en scripts, tests/memoria: 21 archivos, plan c3db0518ed29f0e297082f5e7d6fe9ab2966e3358c113df9709a84e83398531a. Reutilizar por sus interfaces reales memoria_errores.py (su validar_registro devuelve la lista de casos), regresiones_auto.py y la suite de cumplimiento. El selector histórico carece de entradas para las rutas nuevas. Los recibos de cobertura_local.py no concilian bytes de salida y recuentos, de ahí la comprobación suplementaria. Evitar duplicar la taxonomía y los métodos de regresión. El plan de selector en esta base devolvió 1, 0 casos y 6 rutas sin cobertura. Este resultado precede a la adición de la ruta del índice. Recalcular el impacto con la lista definitiva y exigir prueba directa por cada hueco sobre la candidata.

## Verificación

QA entrega test_prevencion.py. Coordinación congela los bytes y su SHA-256 fuera de autoría y transporta el mismo archivo a tests/prevencion/test_prevencion.py. Fijar casos diferenciadores y ejecutar el mismo oráculo antes de autoría sobre la base y después sobre cada OID presentado. Registrar lo que falta en la base, control válido y negativos, salidas, códigos, recuentos, SHA y revisión. Registrar sin reinterpretar el selector, incluyendo selección vacía. Conservar fuera de la candidata la cobertura directa exacta (incluidos contrato, instancia, capítulo y pruebas cuando existan). El revisor examina la relación entre cada ruta y su prueba. En copia aislada de la revisión examinada, ejecutar headless:

```bash
python3 -IB -m unittest discover -s tests/prevencion -v
python3 -IB scripts/regresiones_auto.py WP-043 ejecutar < "${IMPACTO_CUSTODIADO:?}"
python3 -IB scripts/duplicaciones.py WP-043 77840e2f09b9fe32a972d169f6535f7ff3473381 "${OID:?}" scripts tests/prevencion
python3 -B scripts/check_scope.py WP-043 "${CONTRACT_BASE:?}...${OID:?}"
python3 -IB evidence/WP-000/checks/check-manual.py
bash tests/governance/check-active.sh
python3 -IB "${COPIA_PERFIL:?}/scripts/ciclo_supervisado.py" WP-043 "${EXPECTATIVA:?}" "${OBSERVACION:?}" "${HUELLA_CICLO:?}"
python3 -IB "${COPIA_FDA:?}/scripts/cumplimiento.py" "${REPLICA_GIT:?}" "${CUSTODIA:?}" "${SHA256_MANIFIESTO:?}"
```

La primera revisión completa y la de seguridad son intervenciones independientes GPT-6.3 Astra high de lectura sobre el mismo OID y QA congelada. Revalidación enfocada tras una corrección abierta y registrada previamente. El dictamen final WP-039 exige CONFORME/0 sobre ese OID desde la distribución externa, ambos rangos de alcance y expediente según manual 24. Un cambio posterior exige nueva verificación y ancla. Coordinación conserva resultado y recibos externamente; ningún OID acredita su propio futuro registro.

## Límites y reversión

Mandato local supervisado de Iván. Codex coordina y custodia. Astra 6.2 en planificación, QA y autoría separadas. Astra 6.3 high en revisión y seguridad de lectura separadas. Una pasada inicial y máximo dos correcciones abiertas previamente. Suscripción sin API de pago, cuota sin atribuir, 0 € adicionales, 15 min por intervención. Solo datos públicos o sintéticos. Sin red de pruebas, credenciales, contactos, producción, autonomía, instalación, permisos, CI, hooks, ACTIVE, cambios de ADR, perfil, distribución o memoria ni acciones remotas. Iván reserva publicación, fusión y aceptación. Datos de entrada como datos inertes. Intervenciones y consumos observables bajo custodia, con desconocidos explícitos. Segundo ciclo agotado, vulnerabilidad, deriva, ambigüedad, prueba imposible o incumplimiento de presupuesto/autoridad detienen la presentación. Para revertir conservar evidencia y retomar la base en copia limpia, sin reescribir historia. Aplican manuales 05, 09, 23 y 24 y las reglas de alcance y secretos.
