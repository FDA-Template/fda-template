# WP-036 — Base esperada y alcance de la integración de una PR

estado: in_review
prioridad: P1
base_git: 5518b5b31f1631c53d73f91d07293b5a52bc92f1
agente_responsable: gpt-6.2-astra
agente_revisor: gpt-6.3-astra independiente en lectura y seguridad
requisitos: instancia de operación local del 21 de diciembre de 2026
adr: ADR-001 I1 a I4, DEC-010 y DEC-018 con decisión de instancia en evidence/WP-036/instancia.md
presupuesto_max_eur: 0
max_ciclos_correccion: 2

## Objetivo y contexto

Mantener main por defecto. Solo coordinación puede fijar --base-esperada RAMA, --rama-final RAMA (main por defecto) y opcionalmente --base-sha SHA anterior de confianza. Aceptar master como final si se pasan ambas ramas, o una intermedia explícita wp/WP-900-muestra. Conservar entrada --pr sin nuevos campos. Validar sintaxis de nombres, identidad repo y cabecera, orígenes, estado de PR y commits. --revision indica instantánea de la rama FINAL afirmada por el custodio externo. Si se aporta --base-sha contrastar con el primer padre del merge real, fallar cerrado si el dato no puede acreditarse. Una fusión en intermedia sin ascendencia en la final nunca devuelve integrada. Exponer la integración intermedia y presencia final por separado. Una PR abierta con merge provisional sigue abierta. No confundir aceptación humana, ni acreditar cabeza de PR por coincidencia del texto. No inventar ascendencia en el caso squash. Conservar ejemplos y API histórica cuando no se piden datos nuevos. Reutilizar Git, integrar, informe y controles de diagnóstico.

### Decisión de reutilización antes de programar

Consultar buscar.json y memoria.json del expediente. Riesgo alto por entrada no fiable. Partir de un positivo y variar solo una propiedad según ERR-001. Contrastar la alternativa de mantener el límite actual y verificar los consumidores. Las 53 regresiones del control de dependencias no cubren por sí solas el cambio nuevo.

## Alcance (incluido / fuera de alcance)

Solo el objetivo anterior en una copia íntegra de la base. El plan P0 y las pruebas QA0 se fijan antes de A0. Ningún cambio en terceros, producto, agentes, políticas, permisos, CI o pruebas históricas. Solo datos sintéticos o de la propia fábrica.

## Archivos permitidos

- work-packages/WP-036-bases.md
- evidence/WP-036/**
- scripts/diagnostico.py
- docs/manual/11-diagnostico.md
- tests/bases/test_bases.py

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

El plan de aceptación fijado en evidence/WP-036/plan.md y evidence/WP-036/criterios.md forma parte del contrato. Oráculo externo de QA congelado con SHA-256 505d5ebe52af828f06f06f7d8846a413506f35d873c5789bfd2357cb0e45b261.

## Verificación

```bash
bash tests/governance/check-active.sh
python3 -IB evidence/WP-000/checks/check-manual.py
python3 -IB -m unittest discover -s tests/bases -v
python3 -IB -m unittest discover -s tests/diagnostico -v
python3 -IB -m unittest discover -s tests/duplicaciones -v
python3 -IB scripts/regresiones_auto.py WP-036 ejecutar < evidence/WP-036/impacto.json
python3 -IB scripts/duplicaciones.py WP-036 5518b5b31f1631c53d73f91d07293b5a52bc92f1 HEAD scripts tests/bases
python3 scripts/check_scope.py WP-036 "${CONTRACT_BASE:?}...HEAD"
```

Deben pasar los casos acordados y sus negativos, las suites relevantes, las regresiones de dependencias y el alcance. Una prueba ausente invalida la aceptación.

## Evidencias exigidas

P0 planificación, QA0 aceptación, A0 propuesta, QA1 contraste y R0 supervisión independiente, con recibos de uso, revisión candidata, resultados y lagunas. Cuota no atribuible, sin cierre económico. No hay integración automática.

## Condiciones de parada específicas

Manual 05. Dos correcciones como máximo tras apertura versionada. Detener ante desvíos de alcance, seguridad o coste.

## Migración / rollback

Conservar la evidencia y desechar la rama provisional para mantener intacta la base.
