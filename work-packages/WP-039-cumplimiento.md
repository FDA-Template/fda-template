# WP-039 — Control local del cumplimiento de una entrega FDA

estado: in_progress
prioridad: P0
base_git: 550ab34184234027487cc2700ba0d30c8d6f311b
rama: wp/WP-039-cumplimiento
agente_responsable: GPT-6.2 Astra con planificación, autoría y QA en contextos distintos
agente_revisor: GPT-6.3 Astra en lectura, con revisión de seguridad independiente
requisitos: mandato de Iván del 22 de diciembre de 2026 e instancia de evidence/WP-039/instancia.md
adr: ADR-001 I1 a I4, DEC-002, DEC-010, DEC-012 y DEC-018
presupuesto_max_eur: 0
max_ciclos_correccion: 2

## Objetivo y contexto

Antes de presentar una candidata local a Iván, verificar que su rama, contrato, perfil de fábrica, diff efectivo y evidencias independientes corresponden a la misma entrega. La necesidad surge porque el lector de WP-038 concilia documentos de fases y check_scope juzga un rango desde el contrato de su merge-base. Ninguno enlaza por sí solo el diff completo, el perfil y las pruebas de la candidata sometida a revisión. Riesgo alto de atribuir cumplimiento a otro commit o a una declaración del propio autor. Una denegación impide un dictamen local favorable.

## Alcance

Añadir un verificador portátil de lectura y una guía de uso previa a la presentación de una candidata. Reutilizar la copia FDA custodiada, los contratos de los proyectos y sus locks instalados. Medir con repositorios sintéticos y una réplica sin checkout de código ejecutable del destino. Autoría y QA proponen archivos fuera de la candidata. Coordinación transporta bytes autorizados y conserva sus huellas. Toda propuesta de proceso o adopción requiere decisión propia del operador.

## Archivos permitidos

- work-packages/WP-039-cumplimiento.md
- evidence/WP-039/**
- scripts/cumplimiento.py
- tests/cumplimiento/test_cumplimiento.py
- docs/manual/24-cumplimiento.md
- docs/manual/MANUAL.md

## Archivos prohibidos

- work-packages/ACTIVE
- .github/**
- .claude/**
- .codex/**
- .agents/**
- CLAUDE.md
- AGENTS.md
- CODEOWNERS
- docs/CODEOWNERS
- fda.lock.json
- memoria/**
- specs/**

## Reutilización y memoria previa

En la base fijada, el descubrimiento estático inspeccionó 21 archivos de scripts y tests/ciclo_supervisado. La búsqueda amplia «validar contrato y leer archivo» quedó sin coincidencias. La consulta específica «leer archivo» del plan de reutilización recuperó ciclo_supervisado.py:34 y cobertura_local.py:40, huella 18e607c327b42c46bbd77383ee2a34e46e80c26cd1bd62d23806b092b6fa7311. El primer lector permite comparar sobre los mismos bytes, rechaza enlaces y limita a 128 KiB. El segundo exige otra firma. El buscador omitió sus referencias de pruebas dinámicas; se comprobaron manualmente los casos del lector en tests/ciclo_supervisado/test_ciclo.py. Usar lector y reglas scope_rules.parse_contract/evaluate de la copia revisada, conservar su semántica y las pruebas de tests/scope. Añadir solo el contraste que falta. Mantener check_scope como verificación independiente del tramo contractual. Consultar memoria, selección de regresiones, duplicaciones y diagnóstico existentes. No hace falta implantar un ejecutor de agentes.

La consulta preventiva de WP-039 recuperó ERR-001, ERR-002 y ERR-003, sin omisiones. Aplicar una sola diferencia por negativo, rechazar la evidencia favorable de una candidata anterior si la actual carece de revisión y exigir posición y aridad exactas a los argumentos. Congelar el oráculo antes de autoría. El coste adicional máximo se mantiene en 0 EUR.

## Interfaz y aceptación

```sh
python3 -IB /COPIA_FDA/scripts/cumplimiento.py REPO_CUSTODIADO DIRECTORIO_CUSTODIA SHA256_MANIFIESTO
```

Solo se acepta la cadena CONFORME con salida 0 para un expediente válido. DENEGADO con 1 indica ausencia, discordancia, entrada inválida, lectura imposible o fallo técnico. USO con 2 indica aridad incorrecta. Sin trazas, eco de entradas, ejecución del destino ni dependencias nuevas. Manual 24 documentará el esquema reproducible y los límites.

El directorio externo contiene manifiesto.json, perfil.json, qa.json, revision.json y pruebas.txt. El manifiesto de cierre está anclado por SHA-256 externo y contiene WP, proyecto, rama, base del mandato, base contractual y candidata, ruta y huella del contrato, huellas de perfil, lock, evidencia de pruebas, QA y revisión, y contextos de plan y autor. QA, revisión y pruebas proceden de intervenciones independientes cotejadas por coordinación sobre el OID candidato. Las cuatro identidades de contexto deben diferir. Verificar resultado, modelos, seguridad, solo lectura, total de pruebas positivo y completo, y las referencias cruzadas. Rechazar ambigüedad, duplicados, tipos confusos, exceso de tamaño o enlaces.

Comparar bytes del contrato regular y único en ambos commits y bytes del lock del destino en las tres revisiones con las huellas externas. La fábrica sin lock se identifica explícitamente por el proyecto FDA-Template/fda-template. Comprobar todos los valores y tipos del perfil contratado y del perfil local del lock, incluidos revisión, proyecto y huella real del verificador identificado. Comparar rama y HEAD con el OID candidato, verificar ancestralidad y juzgar cambios reales desde las dos bases hasta la candidata. Considerar origen y destino, modos, enlaces y gitlinks. Excluir cambios en gobierno, permisos, ACTIVE o lock aunque figuren en permitidos. El consumidor usa una copia Git saneada bajo su control y herramientas de una FDA de confianza fuera del destino. El dictamen cubre objetos Git y evidencia custodiada. El operador conserva las decisiones sobre aceptación y publicación.

## Verificación

Congelar el contrato y el oráculo antes de autoría. El primer commit contractual instala exclusivamente contrato e instancia. Coordinación guarda su OID como CONTRACT_BASE. En una copia de pruebas de la FDA, verificar desde la raíz con Python estándar, Git y bash:

```sh
bash tests/governance/check-active.sh
python3 -IB evidence/WP-000/checks/check-manual.py
python3 -IB -m unittest discover -s tests/ciclo_supervisado -v
python3 -IB -m unittest discover -s tests/scope -v
python3 -IB -m unittest discover -s tests/cumplimiento -v
python3 -IB scripts/regresiones_auto.py WP-039 ejecutar < evidence/WP-039/impacto.json
python3 -IB scripts/duplicaciones.py WP-039 550ab34184234027487cc2700ba0d30c8d6f311b HEAD scripts tests/cumplimiento
python3 scripts/check_scope.py WP-039 "${CONTRACT_BASE:?}...HEAD"
```

Usar copias de herramientas y datos controlados por coordinación. Registrar revisión del catálogo, rutas del cambio, IDs seleccionados, omisiones, avisos y pruebas propias para la ruta nueva. Confirmar un control favorable para proyecto con lock y para FDA sin lock. Probar, con una sola mutación verificable, ausencia o sustitución de custodia, perfil, contrato o evidencia; clave duplicada; identidad, rama, ancestralidad o candidata incorrectas; diff fuera de alcance en ambos tramos, renombre y enlace; fase o prueba ajena, revisión sin seguridad, contexto compartido y cero pruebas. Demostrar lectura sin ejecutar código del destino y conservar cada salida y código. Repetir pruebas relevantes por corrección.

## Autoridad, evidencia y límites

Codex coordina y transporta. GPT-6.2 Astra planifica, redacta y hace QA en contextos separados. GPT-6.3 Astra supervisa seguridad y revisa en lectura, con una revisión completa y revalidaciones enfocadas. Iván decide la aceptación, publicación e integración. Intervención individual de hasta 15 minutos. Máximo un pase inicial y dos correcciones abiertas y registradas previamente. Solo material público o sintético, sin red del código probado, secretos, servicios reales ni APIs de pago. Sin push, PR, Actions, fusión, despliegue, altas de memoria o ejecución de producto.

Conservar en evidence/WP-039/ la decisión, la referencia contractual, la consulta y reutilización, las huellas de oráculo y artefactos, resultados de pruebas/regresiones y alcance, coste y lagunas, aperturas de ciclos, revisión y dictamen. Preservar el OID realmente examinado. Una evidencia archivada después puede referirse a su candidata anterior solo de manera explícita. El manifiesto final y el SHA de custodia se conservan también fuera de la candidata, evitando referencias circulares. La cuota de suscripción sin datos individuales permanece sin atribuir.

## Parada y reversión

Aplicar manual 05. Parar ante cambio de contrato, autoridad, perfil, presupuesto o perímetro, prueba imposible, falta de evidencia, problema de seguridad o agotamiento de C2. Entregar la causa al operador. Para revertir, conservar la rama y evidencia como expediente y continuar desde la base original. Sin modificaciones de ACTIVE, runtime, permisos, CI, hooks o locks, ni cambios en productos.
