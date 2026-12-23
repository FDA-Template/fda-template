# WP-047 — Integración local de las cinco mejoras del manual

estado: in_progress
prioridad: P0
base_git: 77840e2f09b9fe32a972d169f6535f7ff3473381
rama: wp/WP-047-integracion-manual
riesgo: alto
presupuesto_max_eur: 0
max_ciclos_correccion: 2

## Resultado y autoridad

Iván autoriza integrar localmente WP-042 a WP-046 en FDA-Template/fda-template, conciliar el índice y verificar un nuevo commit en la rama del encargo. Codex coordina y custodia. La rama principal es `main`. El permiso abarca la creación reversible de la rama y de los objetos locales, la ejecución supervisada de pruebas, las revisiones y las correcciones previstas. Iván reserva la aceptación, la publicación y la fusión en GitHub. El trabajo de producto, las acciones remotas, la instalación, la modificación de permisos, la producción y la autonomía quedan fuera del mandato. [Instancia](../evidence/WP-047/instancia.md).

## Archivos permitidos

- work-packages/WP-047-integracion-manual.md
- evidence/WP-047/instancia.md
- tests/integracion_manual/test_integracion_manual.py
- docs/manual/09-piloto-supervisado.md
- docs/manual/25-reanudacion.md
- docs/manual/26-prevencion.md
- docs/manual/27-via-documental.md
- docs/manual/28-proteccion-medicion.md
- docs/manual/29-coordinacion-observacion.md
- docs/manual/MANUAL.md
- evidence/WP-042/instancia.md
- evidence/WP-043/instancia.md
- evidence/WP-044/instancia.md
- evidence/WP-045/instancia.md
- evidence/WP-046/ensayo-sintetico.json
- evidence/WP-046/instancia.md
- scripts/prevencion.py
- scripts/proteccion_medicion.py
- scripts/reanudacion.py
- scripts/via_documental.py
- tests/prevencion/test_prevencion.py
- tests/proteccion_medicion/test_proteccion_medicion.py
- tests/reanudacion/test_reanudacion.py
- tests/via_documental/test_via_documental.py
- work-packages/WP-042-reanudacion.md
- work-packages/WP-043-prevencion.md
- work-packages/WP-044-via-documental.md
- work-packages/WP-045-proteccion-medicion.md
- work-packages/WP-046-coordinacion-observacion.md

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

## Fuentes y construcción

La base común tiene árbol `2c1b805df5b6c325bf46274be6df4d14cd96851b`. Coordinación fija el primer commit local con solo el contrato y la instancia, conserva ambos bytes y huellas fuera de autoría y registra su OID como base contractual. La candidata tiene exactamente seis padres directos. El primero es esa base contractual y los cinco siguientes son estos OID, en el orden indicado. La lista externa de procedencia, que incluye árboles, archivos, oráculos y anclas originales, tiene SHA-256 `6fdf49ca2e9247f23061d5b279896b25a5f1e8ee304596358cef7d3b21d48932`.

| Padre | Entrega | OID fuente |
|---|---|---|
| 2 | WP-042 | 06985576dd7262d13d9be8ae7fdfdcce2f61c0a0 |
| 3 | WP-043 | c1ac0daf5a6cdff413ed0befaceabffffc61b68f |
| 4 | WP-044 | aa726864f6337cf0db2a40f784e25a4a036eb04d |
| 5 | WP-045 | 1f33d3b7cd278afda590179e220cfb99b2f9655f |
| 6 | WP-046 | 590ccd825eeb78c470f1c33960187ab30dc242e3 |

Coordinación copia íntegros los 23 archivos fuente sin conflicto, incluidos sus modos Git. Son los seis capítulos 09 y 25–29, las seis evidencias, los cuatro scripts, las pruebas de WP-042 y WP-044 y los cinco contratos previos. QA suministra la prueba permanente de esta integración. La autoría está limitada a tres archivos. En `docs/manual/MANUAL.md` inserta inmediatamente después de la fila 24 de la tabla Índice las cinco filas originales 25, 26, 27, 28 y 29, una de cada punta. Respeta cada byte de las filas y del resto del archivo, incluidos los saltos de línea. Las otras dos ediciones afectan a los tests de prevención y de protección y medición. Sustituyen únicamente la expectativa histórica de recuperar el hash del índice base al retirar una fila. Cada test debe exigir una sola fila propia en la tabla de capítulos y un enlace válido a su destino, y admitir altas futuras de otros capítulos. Se mantienen los demás casos y aserciones, incluido el enlace del piloto al capítulo 26. Resolver los tres avisos Ruff de esos dos archivos sin cambiar la conducta ensayada ni suprimir reglas.

## Apertura, memoria y reutilización

En la base fijada, el control de aislamiento previo registró denegación de escritura, lectura ajena y conexión de red en el entorno de comprobación. Solo datos públicos o sintéticos. Memoria vigente SHA-256 `b5a6f0cd31ac4d39a0830414db820b48b1ab04f9632e1ac704bea56199f816a3`. La tarea real y el control «calcular una media» devolvieron sin_coincidencias sin omisiones. Las nueve consultas individuales recuperaron ERR-001 a ERR-009 sin omisiones. Aplicar ERR-001 al variar una condición por negativo, ERR-002 al rechazar un último intento incompleto, ERR-006 al separar la planificación de las ejecuciones y ERR-007 al cotejar recibos discrepantes. Para ERR-008 y ERR-009, ejecutar las regresiones de gobierno y modo de WP-039. ERR-003 a ERR-005 se refieren a opciones repetidas, lectura de JSONL y precios, cuyas implementaciones quedan fuera de estas tres ediciones. Sus pruebas existentes se conservan.

El descubrimiento «Comprobar», en scripts y tests/cumplimiento sobre la base, leyó 20 archivos y encontró cuatro funciones en casos_interfaz.py, cobertura_local.py, cumplimiento.py y reutilizacion.py. Plan de reutilización `5c392628cd9ba7136fc5f05df600e5c46cf53065c9dbcfc252423adbeb39015d`, sin pendientes. Reutilizar los cuatro programas recibidos y los verificadores históricos por su interfaz original. Una nueva herramienta de fusión o una reimplementación de validaciones introducirían mantenimiento sin cubrir otra necesidad. Mantener cinco ramas separadas dejaría sin comprobar la convivencia en un solo árbol. La comparación de bytes reproducible permite limitar la conciliación a las tres rutas declaradas.

La consulta específica de repositorio, custodia y ancla fijó el plan `ba7199f2d382aae3c88e445065d6e80a96b8d9104f760cbcbe1b00876c5f97b5`. El contraste posterior eligió reutilizar `scripts/cumplimiento.py:244` desde la distribución independiente. El buscador devolvió código 1, estado pendiente y `falta_prueba_base` porque su análisis no relaciona la CLI con la función interna. Conservar ese aviso. Ejecutar directamente tests/cumplimiento y el control WP-039 real sobre la réplica con el manifiesto correcto. En copias de custodia, ensayar un ancla discrepante y un recibo de una revisión anterior, con rechazo en cada caso.

## Oráculos congelados y criterio de aceptación

Antes de autoría, QA entrega y coordinación sella por SHA-256 tres piezas independientes. (1) Prueba permanente de navegación de las cinco mejoras que comprueba cada fila única en la tabla correcta, su orden relativo y que el enlace resuelve al capítulo correspondiente. Debe seguir pasando tras añadir un capítulo posterior válido. (2) Oráculo externo de la entrega concreta que comprueba los seis padres en orden, ambos rangos de cambios, los 23 archivos y sus modos, las aperturas congeladas, los bytes exactos de la tabla conciliada, el transporte del test permanente y la delimitación de los dos tests adaptados. La igualdad exacta del índice se obtiene de la base y las cinco puntas independientes, fuera de la candidata. (3) Versión externa para integración del oráculo WP-046 de diez casos. Solo se sustituyen los dos controles históricos de diff propio y de una única fila añadida por sus equivalentes de la unión. Se cotejan y ejecutan idénticos los otros ocho casos de diseño y simulación. Conservar también el original externo WP-046 con SHA-256 `98a34ec0a84e11fd865ff99418528fb1249958680c0c3930755b3964bec3329f`.

Ejecutar el oráculo congelado en la base antes de autoría. Registrar fallos positivos por ausencia de la unión y el motivo de cada fallo. Ejecutar otra vez en la revisión integrada con los mismos casos y huellas. En copias desechables, probar por separado fila ausente, repetida, fuera de la tabla, destino erróneo y alteración de un byte ajeno a las cinco filas. Comprobar que una sexta alta válida admite navegación en regresión permanente y difiere de los bytes de esta entrega en el oráculo externo. Conservar los controles negativos del diseño WP-046, los casos originales de WP-042 a WP-045 y los anexos C1 independientes de WP-044 (`cf5223a7f95d7857cb43362328d1bcee79b02dff4e26e3a939f46d006b376bc7`) y WP-045 (`9ca816f65a2c11fb94eda619941d5b9ccf29ed09ac4559a734fbb4fca6570c3c`). Reejecutar ambos anexos y registrar sus resultados por separado.

## Ejecución y evidencia del OID

Coordinación usa una copia aislada de la candidata con Python 3, Git, bash y Ruff ya disponibles. Las variables representan ubicaciones físicas e identificadores previamente fijados en custodia, fuera del alcance de autoría. Desde la raíz de la copia, ejecutar y registrar individualmente salida, código, recuento y OID; la regresión histórica se registra también cuando señala falta de cobertura.

```bash
git show -s --format=%P "${OID:?}"
git diff --raw --no-abbrev "${BASE:?}" "${OID:?}"
git diff --raw --no-abbrev "${CONTRACT_BASE:?}" "${OID:?}"
python3 -B scripts/check_scope.py WP-047 "${CONTRACT_BASE:?}...${OID:?}"
python3 -IB evidence/WP-000/checks/check-manual.py
bash tests/governance/check-active.sh
ruff check --no-cache tests/prevencion/test_prevencion.py tests/proteccion_medicion/test_proteccion_medicion.py tests/integracion_manual/test_integracion_manual.py
export FDA_INTEGRADA="${COPIA_APERTURA:?}"
python3 -IB -m unittest discover -s tests/integracion_manual -v
python3 -IB -m unittest discover -s tests/reanudacion -v
python3 -IB -m unittest discover -s tests/prevencion -v
python3 -IB -m unittest discover -s tests/via_documental -v
python3 -IB -m unittest discover -s tests/proteccion_medicion -v
python3 -IB -m unittest discover -s tests/cumplimiento -v
python3 -IB -m unittest discover -s "${ORACULO_UNION:?}" -v
python3 -IB -m unittest discover -s "${ORACULO_OBSERVACION:?}" -v
python3 -IB -m unittest discover -s "${ANEXO_044:?}" -v
python3 -IB -m unittest discover -s "${ANEXO_045:?}" -v
python3 -IB scripts/regresiones_auto.py WP-047 ejecutar < "${IMPACTO_CUSTODIADO:?}"
python3 -IB scripts/prevencion.py WP-047 "${OID:?}" "${COPIA_APERTURA:?}" "${CUSTODIA_PREVENCION:?}" "${ANCLA_ENTRADA:?}"
python3 -IB "${COPIA_PERFIL:?}/scripts/ciclo_supervisado.py" WP-047 "${EXPECTATIVA:?}" "${OBSERVACION:?}" "${HUELLA_CICLO:?}"
python3 -IB "${COPIA_FDA:?}/scripts/cumplimiento.py" "${REPLICA_GIT:?}" "${CUSTODIA:?}" "${SHA256_MANIFIESTO:?}"
```

El selector inicial sobre las 29 rutas y riesgo alto devolvió código 1, cero seleccionadas y 29 posiciones sin cobertura. QA coteja la unión de previstas y reales desde base y contrato, registra pruebas directas ejecutadas para las 29 rutas e identifica la aserción concreta para cada una. Repetir el selector en modo ejecutar, conservar su dictamen y exigir que toda regresión seleccionada pase. WP-043 debe devolver `apto`/0 con WP-047, el OID Git **real** de la candidata, las 29 rutas y recibo externo sellado de QA; la distribución de apertura para ese control es la copia limpia de la base común. La cadena salida, recibo y entrada vincula las rutas y resultados observados a ese OID. Las pruebas sobre fixtures sintéticos de prevención no acreditan esta puerta.

Codex coteja los roles y llamadas reales. Plan, QA y autoría usan contextos independientes de gpt-6.2-astra. Revisión técnica y seguridad son dos intervenciones de gpt-6.3-astra high, en lectura y contextos distintos, sobre la misma candidata y el mismo recibo QA. Perfil `998770f3a3554d9e9869c898d2e78cba9c2bc6d7`, lector de ciclo SHA-256 `686719cb3b6e40c11005cf6673e234d30d67fb21e65f6d28a5c5d5223f18bd34`. Distribución externa WP-039 `956783deedb7b94871c7b9b54b167038c4f153de`, control SHA-256 `ec0f4a623cc02e24c89b00d5b59fee94c0e7f7bf1a0c28e58fcfeb40062ad6ba`. Exigir ciclo conforme/0 y WP-039 CONFORME/0, con controles de procedencia desde copias confiables. Conservar externamente OID, árbol, padres, expediente, bytes de pruebas, manifiesto, SHA-256 por canal independiente, recibos de roles y dictámenes. Los recibos de origen identifican las fuentes. Cada cambio posterior del OID requiere pruebas, revisión, seguridad y ancla propias.

## Presupuesto, parada y reversión

Suscripción, 0 € adicionales, sin API de pago y cuota sin atribuir. Máximo 15 minutos por intervención. Una pasada inicial y hasta dos correcciones C1/C2, abiertas y registradas antes de actuar con hallazgo, OID, alcance y criterio de cierre. Después de cada corrección repetir la aceptación y las revisiones que correspondan sobre el nuevo OID de seis padres. Una discrepancia de autoridad, aislamiento, procedencia, seguridad, coste, cobertura o integridad detiene la presentación. Registrar la causa, conservar el expediente y retomar la base en copia limpia, con las cinco puntas de origen intactas. Rigen los manuales 09, 23 y 24. Iván decide cualquier actuación posterior.
