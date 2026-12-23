# WP-042 — Reanudar un WP desde sus evidencias

estado: in_progress
prioridad: P0
base_git: 77840e2f09b9fe32a972d169f6535f7ff3473381
rama: wp/WP-042-reanudacion
riesgo: alto
presupuesto_max_eur: 0
max_ciclos_correccion: 2

## Resultado contratado

Reanudar en lectura desde el WP, estado Git fijo y evidencias versionadas. Recuperar en otro proceso tras interrupción sin repetir acciones. No confiar solo en la sesión ni repetir un efecto incierto. El alcance corresponde a una instancia supervisada de la propia FDA. El anexo de apertura autoriza añadir exclusivamente la fila del capítulo propio a la tabla del índice en docs/manual/MANUAL.md. QA comprobará enlace entrante y demás bytes del índice. [Capítulo de operación](../docs/manual/25-reanudacion.md). [Instancia y autoridad](../evidence/WP-042/instancia.md).

## Archivos permitidos

- work-packages/WP-042-reanudacion.md
- evidence/WP-042/instancia.md
- docs/manual/25-reanudacion.md
- scripts/reanudacion.py
- tests/reanudacion/test_reanudacion.py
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

## Interfaz de lectura

`python3 -IB scripts/reanudacion.py WP REPO INICIO OID`. INICIO y OID son commits completos fijados por coordinación. La copia local saneada está en una rama simbólica `wp/WP-descripcion` cuya punta coincide con OID. Admitir INICIO igual a OID o historia lineal desde INICIO, hasta 100 commits. Examinar exclusivamente objetos Git. La presencia de archivos sin versionar, cambios del checkout o una sesión anterior no aporta evidencia.

En INICIO hay un solo contrato regular `work-packages/WP-descripcion.md`, con título que empieza por `# WP-NNN ` y una sola línea `estado: in_progress` en la cabecera. La rama debe coincidir con el nombre del archivo sin extensión. Exigir el mismo blob de contrato durante el tramo. En `evidence/WP/pasos.json` leer un objeto cerrado `{"wp":"WP-900","pasos":["preparar","medir"],"eventos":[]}`. En cada ruta ilustrada, WP representa el ID del argumento. La lista ordenada contiene de 1 a 32 IDs únicos `[a-z][a-z0-9_]{0,31}`, congelados desde INICIO. En INICIO el diario está vacío. El diario posterior solo admite extensiones del prefijo anterior. Cada paso comienza con `{"paso":"preparar","estado":"iniciado"}` y termina con `{"paso":"preparar","estado":"confirmado","sha256":"<64 hex>"}`. Solo tras confirmar se puede iniciar el siguiente. Verificar los bytes de `evidence/WP/recibos/preparar.json` a partir del commit que confirma y en cada revisión posterior. Su contenido exacto como objeto es `{"wp":"WP-900","paso":"preparar","resultado":"confirmado"}`. Entradas Git de datos y contrato 100644, lecturas acotadas. Exigir historial válido completo aunque el último estado parezca válido.

Salida única de forma `{"estado":"pendiente","paso":"medir"}` (0) si el primer paso sin registrar puede proponerse a supervisión. Con el último paso iniciado sin confirmación: `{"estado":"incierto","paso":"medir"}` (1). Todo confirmado produce `{"estado":"completo","paso":null}` (0). Uso, identidad, deriva o evidencia inválida: `{"estado":"invalido","paso":null}` (2). El informe por sí solo no permite ejecutar. El manual especifica serialización por un solo custodio, fijar y releer el inicio del paso antes de intentar el efecto, persistir confirmación con recibo tras observarlo y reconciliar externamente todo intento en vuelo. La garantía depende de ese orden y de la custodia de la punta, incluido tras un cambio de proceso. Los recibos de ejemplo son sintéticos.

## Casos de aceptación

En un Git temporal, arrancar un proceso con el diario vacío, otro tras el inicio, otro tras confirmar A y otro al completar B. Verificar salidas y códigos exactos, el nombre del próximo paso y la estabilidad bajo dos invocaciones en procesos distintos con el mismo OID. Simular interrupción tras iniciar y antes de anotar la confirmación. Debe permanecer incierto aunque se coloque un recibo suelto en el checkout. Mutar por separado huella, recibo versionado, WP, orden, tipo de entrada, rama, OID o prefijo. Incluir retirada de una confirmación que se restaura en un commit posterior. Todo caso inválido deja de recomendar un paso.

Para esta CLI usar Python 3.11 estándar en local, argumentos posicionales únicos, WP-NNN explícito, JSON UTF-8 de esquema cerrado, claves únicas, enteros distintos de booleanos y entradas acotadas (máximo 128 KiB por documento propio). OID y SHA-256 usan hexadecimales minúsculos completos. Salida JSON única y mínima, sin eco de entradas, trazas ni instrucciones ejecutables. Los archivos externos de datos deben ser regulares, sin enlaces y custodiados fuera del control de autoría. La réplica Git, cuando corresponda, debe ser local, completa y saneada.

## Memoria y reutilización

En 77840e2f09b9fe32a972d169f6535f7ff3473381, la consulta de las nueve señales recuperó individualmente ERR-001 a ERR-009, sin omisiones. «Calcular una media» dio sin_coincidencias. ERR-001 variantes de una sola diferencia, ERR-002 último intento abierto y ERR-003 identidad explícita. ERR-008/009 motivan rechazar rutas y tipos Git inesperados. Los demás avisos describen operaciones distintas y quedan como antecedentes. Registro SHA-256 b5a6f0cd31ac4d39a0830414db820b48b1ab04f9632e1ac704bea56199f816a3. Consulta de reutilización «Informe» en scripts, tests/diagnostico: 20 archivos, plan 1146492997aa4e11a974c4cc12f1b436eda17f4076242f82c1cac3a5598b5a06. Usar el patrón de lectura de objetos y contrato de scripts/diagnostico.py, con tests/diagnostico como antecedente. Su informe trata aceptación, PR e integración y carece de diario por paso. Mantener una CLI de reanudación independiente y reusar auxiliares seguros compatibles desde la distribución revisada. El plan de selector en esta base devolvió 1, 0 casos y 5 rutas sin cobertura. Este resultado precede a la adición de la ruta del índice. Recalcular el impacto con la lista definitiva y exigir prueba directa por cada hueco sobre la candidata.

## Verificación

QA entrega test_reanudacion.py. Coordinación congela los bytes y su SHA-256 fuera de autoría y transporta el mismo archivo a tests/reanudacion/test_reanudacion.py. Fijar casos diferenciadores y ejecutar el mismo oráculo antes de autoría sobre la base y después sobre cada OID presentado. Registrar lo que falta en la base, control válido y negativos, salidas, códigos, recuentos, SHA y revisión. Registrar sin reinterpretar el selector, incluyendo selección vacía. Conservar fuera de la candidata la cobertura directa exacta (incluidos contrato, instancia, capítulo y pruebas cuando existan). El revisor examina la relación entre cada ruta y su prueba. En copia aislada de la revisión examinada, ejecutar headless:

```bash
python3 -IB -m unittest discover -s tests/reanudacion -v
python3 -IB scripts/regresiones_auto.py WP-042 ejecutar < "${IMPACTO_CUSTODIADO:?}"
python3 -IB scripts/duplicaciones.py WP-042 77840e2f09b9fe32a972d169f6535f7ff3473381 "${OID:?}" scripts tests/reanudacion
python3 -B scripts/check_scope.py WP-042 "${CONTRACT_BASE:?}...${OID:?}"
python3 -IB evidence/WP-000/checks/check-manual.py
bash tests/governance/check-active.sh
python3 -IB "${COPIA_PERFIL:?}/scripts/ciclo_supervisado.py" WP-042 "${EXPECTATIVA:?}" "${OBSERVACION:?}" "${HUELLA_CICLO:?}"
python3 -IB "${COPIA_FDA:?}/scripts/cumplimiento.py" "${REPLICA_GIT:?}" "${CUSTODIA:?}" "${SHA256_MANIFIESTO:?}"
```

La primera revisión completa y la de seguridad son intervenciones independientes GPT-6.3 Astra high de lectura sobre el mismo OID y QA congelada. Revalidación enfocada tras una corrección abierta y registrada previamente. El dictamen final WP-039 exige CONFORME/0 sobre ese OID desde la distribución externa, ambos rangos de alcance y expediente según manual 24. Un cambio posterior exige nueva verificación y ancla. Coordinación conserva resultado y recibos externamente; ningún OID acredita su propio futuro registro.

## Límites y reversión

Mandato local supervisado de Iván. Codex coordina y custodia. Astra 6.2 en planificación, QA y autoría separadas. Astra 6.3 high en revisión y seguridad de lectura separadas. Una pasada inicial y máximo dos correcciones abiertas previamente. Suscripción sin API de pago, cuota sin atribuir, 0 € adicionales, 15 min por intervención. Solo datos públicos o sintéticos. Sin red de pruebas, credenciales, contactos, producción, autonomía, instalación, permisos, CI, hooks, ACTIVE, cambios de ADR, perfil, distribución o memoria ni acciones remotas. Iván reserva publicación, fusión y aceptación. Datos de entrada como datos inertes. Intervenciones y consumos observables bajo custodia, con desconocidos explícitos. Segundo ciclo agotado, vulnerabilidad, deriva, ambigüedad, prueba imposible o incumplimiento de presupuesto/autoridad detienen la presentación. Para revertir conservar evidencia y retomar la base en copia limpia, sin reescribir historia. Aplican manuales 05, 09, 23 y 24 y las reglas de alcance y secretos.
