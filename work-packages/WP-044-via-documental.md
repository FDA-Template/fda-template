# WP-044 — Clasificar cambios documentales por su riesgo real

estado: in_progress
prioridad: P0
base_git: 77840e2f09b9fe32a972d169f6535f7ff3473381
rama: wp/WP-044-via-documental
riesgo: alto
presupuesto_max_eur: 0
max_ciclos_correccion: 2

## Resultado contratado

Proporcionalidad al riesgo observable en los objetos Git. Vía documental breve con autorización, pruebas, revisión independiente y WP-039 de ese OID. Todo cambio sensible o dudoso queda en vía completa o se detiene. El alcance corresponde a una instancia supervisada de la propia FDA. El anexo de apertura autoriza añadir exclusivamente la fila del capítulo propio a la tabla del índice en docs/manual/MANUAL.md. QA comprobará enlace entrante y demás bytes del índice. [Capítulo de operación](../docs/manual/27-via-documental.md). [Instancia y autoridad](../evidence/WP-044/instancia.md).

## Archivos permitidos

- work-packages/WP-044-via-documental.md
- evidence/WP-044/instancia.md
- docs/manual/27-via-documental.md
- scripts/via_documental.py
- tests/via_documental/test_via_documental.py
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

## Interfaz de clasificación

`python3 -IB scripts/via_documental.py WP OID REPO FDA CUSTODIA ANCLA PERMISO_SHA`. El cliente proporciona por canal de coordinación una FDA de confianza con WP-039 fijado, réplica y custodia separadas e inmutables. `ANCLA` y el expediente de manual 24 conservan su semántica. Validar WP y OID contra el manifiesto anclado, rama y objetos. El archivo externo `CUSTODIA/permiso.json`, fijado antes de autoría con PERMISO_SHA, es un objeto cerrado `{"wp":"WP-900","base":"<40 hex>","base_contrato":"<40 hex>","rama":"wp/WP-900-guia","via_breve":true}`. Debe coincidir con el manifiesto, y proceder del operador. Revisión independiente revisa significado, riesgo bajo y alcance en ese OID. QA y revisión exactas se acreditan con WP-039. La custodia asegura la procedencia. No aceptar una declaración `conforme` como sustituto del control.

Invocar desde la copia confiable externa el `scripts/cumplimiento.py REPO CUSTODIA ANCLA` real, con huella de esta instancia y sus auxiliares revisados. Nunca cargar programas de REPO. Para devolver breve, exigir código 0 y salida literal CONFORME de WP-039. Comprobar en objetos del mandato al contrato que solo se añaden el contrato y, opcionalmente, `evidence/WP/instancia.md` como 100644. Del contrato a OID, aceptar como subconjunto breve la modificación de un único archivo preexistente 100644 bajo `docs/notas/` de nombre ASCII simple terminado en `.txt`; todos los demás cambios se clasifican completos. La vía breve se limita a correcciones de formato demostrables: blobs distintos, texto UTF-8 no vacío de hasta 16 KiB, sin controles salvo CR en pares CRLF, LF y espacio. Tras convertir CRLF a LF y aplicar NFC, los dos textos deben ser idénticos. Así se permite una corrección real de codificación o fin de línea sin conceder una excepción para un cambio de instrucciones, código o permisos. Comparar ambos árboles sin textconv, filtros ni diff externo. Documento futuro de mayor riesgo vuelve a la vía completa. La propia entrega de este clasificador contiene software y requiere vía completa.

Salida `{"via":"breve"}` (0) si concurren controles y diff elegible; `{"via":"completa"}` (1) para otro diff auténtico y conforme, incluida una opción expresa de vía completa (`via_breve:false`); `{"via":"detenida"}` (2) por entradas ilegibles, uso, falta de permiso, identidad o anclas incongruentes, fallo de revisión o WP-039. Una vía completa o detenida no concede permiso de presentación. El manual explica qué se abrevia (resumen y pruebas pertinentes) y conserva autorización, prueba, revisión independiente y WP-039.

## Casos de aceptación

Crear una réplica sintética y custodia real compatibles con manual 24, con cambio CRLF/LF documentado y revisión independiente: debe dar breve. Sustituir solo el texto de un párrafo, añadir segunda ruta, código, enlace, cambio de modo, archivo nuevo, renombre, gobierno o modificación anterior a la base contractual: jamás breve. Controlar también cambios en el checkout que no están en OID. Alterar por separado permiso, identidad de revisión, OID o ancla y retirar el verificador de confianza: detenida. El control de alcance no puede convertirse en una mera comparación de cadenas declaradas.

Para esta CLI usar Python 3.11 estándar en local, argumentos posicionales únicos, WP-NNN explícito, JSON UTF-8 de esquema cerrado, claves únicas, enteros distintos de booleanos y entradas acotadas (máximo 128 KiB por documento propio). OID y SHA-256 usan hexadecimales minúsculos completos. Salida JSON única y mínima, sin eco de entradas, trazas ni instrucciones ejecutables. Los archivos externos de datos deben ser regulares, sin enlaces y custodiados fuera del control de autoría. La réplica Git, cuando corresponda, debe ser local, completa y saneada.

## Memoria y reutilización

En 77840e2f09b9fe32a972d169f6535f7ff3473381, la consulta de las nueve señales recuperó individualmente ERR-001 a ERR-009, sin omisiones. «Calcular una media» dio sin_coincidencias. ERR-001 variantes aisladas, ERR-006 distinguir plan de ejecución, ERR-008 y ERR-009 gobierno y modo Git aun con extensión documental. Los demás avisos describen operaciones distintas y quedan como antecedentes. Registro SHA-256 b5a6f0cd31ac4d39a0830414db820b48b1ab04f9632e1ac704bea56199f816a3. Consulta de reutilización «Comprobar» en scripts, tests/cumplimiento: 20 archivos, plan 7459d5616605ed6c93efcb8a8d1bcf1bed55821f4968743dad954cddb5ffa857. Ejecutar cumplimiento.py de la distribución fijada y reutilizar el formato de custodia de manual 24 y las pruebas sintéticas de tests/cumplimiento. El control existente valida alcance, perfil y recibos pero no clasifica una modificación documental. Añadir solo el clasificador, con decisión conservadora. El plan de selector en esta base devolvió 1, 0 casos y 5 rutas sin cobertura. Este resultado precede a la adición de la ruta del índice. Recalcular el impacto con la lista definitiva y exigir prueba directa por cada hueco sobre la candidata.

## Verificación

QA entrega test_via_documental.py. Coordinación congela los bytes y su SHA-256 fuera de autoría y transporta el mismo archivo a tests/via_documental/test_via_documental.py. Fijar casos diferenciadores y ejecutar el mismo oráculo antes de autoría sobre la base y después sobre cada OID presentado. Registrar lo que falta en la base, control válido y negativos, salidas, códigos, recuentos, SHA y revisión. Registrar sin reinterpretar el selector, incluyendo selección vacía. Conservar fuera de la candidata la cobertura directa exacta (incluidos contrato, instancia, capítulo y pruebas cuando existan). El revisor examina la relación entre cada ruta y su prueba. En copia aislada de la revisión examinada, ejecutar headless:

```bash
python3 -IB -m unittest discover -s tests/via_documental -v
python3 -IB scripts/regresiones_auto.py WP-044 ejecutar < "${IMPACTO_CUSTODIADO:?}"
python3 -IB scripts/duplicaciones.py WP-044 77840e2f09b9fe32a972d169f6535f7ff3473381 "${OID:?}" scripts tests/via_documental
python3 -B scripts/check_scope.py WP-044 "${CONTRACT_BASE:?}...${OID:?}"
python3 -IB evidence/WP-000/checks/check-manual.py
bash tests/governance/check-active.sh
python3 -IB "${COPIA_PERFIL:?}/scripts/ciclo_supervisado.py" WP-044 "${EXPECTATIVA:?}" "${OBSERVACION:?}" "${HUELLA_CICLO:?}"
python3 -IB "${COPIA_FDA:?}/scripts/cumplimiento.py" "${REPLICA_GIT:?}" "${CUSTODIA:?}" "${SHA256_MANIFIESTO:?}"
```

La primera revisión completa y la de seguridad son intervenciones independientes GPT-6.3 Astra high de lectura sobre el mismo OID y QA congelada. Revalidación enfocada tras una corrección abierta y registrada previamente. El dictamen final WP-039 exige CONFORME/0 sobre ese OID desde la distribución externa, ambos rangos de alcance y expediente según manual 24. Un cambio posterior exige nueva verificación y ancla. Coordinación conserva resultado y recibos externamente; ningún OID acredita su propio futuro registro.

## Límites y reversión

Mandato local supervisado de Iván. Codex coordina y custodia. Astra 6.2 en planificación, QA y autoría separadas. Astra 6.3 high en revisión y seguridad de lectura separadas. Una pasada inicial y máximo dos correcciones abiertas previamente. Suscripción sin API de pago, cuota sin atribuir, 0 € adicionales, 15 min por intervención. Solo datos públicos o sintéticos. Sin red de pruebas, credenciales, contactos, producción, autonomía, instalación, permisos, CI, hooks, ACTIVE, cambios de ADR, perfil, distribución o memoria ni acciones remotas. Iván reserva publicación, fusión y aceptación. Datos de entrada como datos inertes. Intervenciones y consumos observables bajo custodia, con desconocidos explícitos. Segundo ciclo agotado, vulnerabilidad, deriva, ambigüedad, prueba imposible o incumplimiento de presupuesto/autoridad detienen la presentación. Para revertir conservar evidencia y retomar la base en copia limpia, sin reescribir historia. Aplican manuales 05, 09, 23 y 24 y las reglas de alcance y secretos.
