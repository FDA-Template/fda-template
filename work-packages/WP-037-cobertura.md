# WP-037 — Cobertura externa local y ejecución acreditada

estado: in_review
prioridad: P1
base_git: 5518b5b31f1631c53d73f91d07293b5a52bc92f1
agente_responsable: gpt-6.2-astra
agente_revisor: gpt-6.3-astra independiente en lectura y seguridad
requisitos: instancia de operación local del 21 de diciembre de 2026
adr: ADR-001 I1 a I4, DEC-010 y DEC-018 con decisión de instancia en evidence/WP-037/instancia.md
presupuesto_max_eur: 0
max_ciclos_correccion: 2

## Objetivo y contexto

Complementar el selector interno sin modificarlo. CLI python3 -IB scripts/cobertura_local.py WP-900 CATALOGO HUELLA_CATALOGO RECIBOS HUELLA_RECIBOS < declaracion.json. Solo datos JSON acotados, sin enlaces ni comandos ni importaciones dinámicas. Quien coordina fija por fuera los dos archivos y sus huellas, la revisión de origen y la candidata esperada. Contrastar la unión de rutas previstas y reales suministradas por coordinación, sin poder retirar casos, la versión y procedencia local, riesgos y casos obligatorios con la ejecución exacta de cada uno. Permitir .github/workflows/test.yml como ruta de datos. Rechazar rutas ambiguas, identidades repetidas, origen y huellas falsos, tipos ambiguos y claves extra o repetidas. Distinguir correcto (0), cobertura incompleta, vacía, fallo u omisión (1) y datos inválidos (2). Sin regla incluso a riesgo alto, sin ejecución o con revisión ajena no hay cobertura acreditada. Separar siempre los resultados internos y externos. Usar el catálogo como inventario, nunca ejecutar instrucciones recibidas. Reutilizar lectores y tipos compatibles ya disponibles en la base. El planificador fija el esquema exacto de las tres entradas antes de QA.

### Decisión de reutilización antes de programar

Consultar buscar.json y memoria.json del expediente. Riesgo alto por entrada no fiable. Partir de un positivo y variar solo una propiedad según ERR-001. Contrastar la alternativa de mantener el límite actual y verificar los consumidores. Las 53 regresiones del control de dependencias no cubren por sí solas el cambio nuevo.

## Alcance (incluido / fuera de alcance)

Solo el objetivo anterior en una copia íntegra de la base. El plan P0 y las pruebas QA0 se fijan antes de A0. Ningún cambio en terceros, producto, agentes, políticas, permisos, CI o pruebas históricas. Solo datos sintéticos o de la propia fábrica.

## Archivos permitidos

- work-packages/WP-037-cobertura.md
- evidence/WP-037/**
- scripts/cobertura_local.py
- docs/manual/20-regresiones-automaticas.md
- tests/cobertura/test_cobertura.py

## Archivos prohibidos

- work-packages/ACTIVE
- .github/**
- .claude/**
- .codex/**
- .agents/**
- CLAUDE.md
- AGENTS.md
- CODEOWNERS
- specs/**

## Contratos técnicos

Preservar las interfaces por defecto. Rechazar errores en lugar de declarar éxito parcial. Ninguna entrada puede ordenar la ejecución de código. Verificar entradas adversas en QA y conservar el cambio mínimo.

## Entorno autorizado

Python 3.11 estándar, Git y bash en copias aisladas sin red, sin credenciales ni datos de usuario. La llamada de modelo se realiza separadamente en lectura con material seleccionado. Autoría solo propone contenido para rutas técnicas y documentación. Las pruebas fijas y la aceptación pertenecen a coordinación y QA.

El plan de aceptación fijado en evidence/WP-037/plan.md y evidence/WP-037/criterios.md forma parte del contrato. Oráculo externo de QA congelado con SHA-256 89ff16affb45b220578e40fd76227612b946c8bc4b20c34eab2b7924ae2fb021.

## Verificación

```bash
bash tests/governance/check-active.sh
python3 -IB evidence/WP-000/checks/check-manual.py
python3 -IB -m unittest discover -s tests/cobertura -v
python3 -IB -m unittest discover -s tests/regresiones_auto -v
python3 -IB -m unittest discover -s tests/regresiones -v
python3 -IB scripts/regresiones_auto.py WP-037 ejecutar < evidence/WP-037/impacto.json
python3 -IB scripts/duplicaciones.py WP-037 5518b5b31f1631c53d73f91d07293b5a52bc92f1 HEAD scripts tests/cobertura
python3 scripts/check_scope.py WP-037 "${CONTRACT_BASE:?}...HEAD"
```

Deben pasar los casos acordados y sus negativos, las suites relevantes, las regresiones de dependencias y el alcance. Una prueba ausente invalida la aceptación.

## Evidencias exigidas

P0 planificación, QA0 aceptación, A0 propuesta, QA1 contraste y R0 supervisión independiente, con recibos de uso, revisión candidata, resultados y lagunas. Cuota no atribuible, sin cierre económico. No hay integración automática.

## Condiciones de parada específicas

Manual 05. Dos correcciones como máximo tras apertura versionada. Detener ante desvíos de alcance, seguridad o coste.

## Migración / rollback

Conservar la evidencia y desechar la rama provisional para mantener intacta la base.
