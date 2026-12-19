# WP-028 — Memoria estructurada de errores y recuperación preventiva

estado: in_progress
prioridad: P0
agente_responsable: Codex por delegación puntual del operador
agente_revisor: GPT-6.3 Astra high, contexto nuevo, solo lectura y lente de seguridad
requisitos: segundo paréntesis, punto 1 y autorización del operador del 19-12-2026
adr: ADR-001 y ADR-002 sin cambios, DEC-001, DEC-004, DEC-010 y DEC-018
presupuesto_max_eur: 0
max_ciclos_correccion: 2
base_git: 68d74de110a503f9dc288659c1c8ffc9b5a80765

## Objetivo y contexto

Antes de programar, recuperar a partir de una tarea las correcciones pertinentes
de la propia FDA con causa, prevención, fuente y prueba. Registrar por orden los
siete puntos del nuevo paréntesis solicitado tras la fusión de PR 95. Producto
sigue en pausa. La excepción a la alternancia afecta solo al orden.

El operador autorizó WP-028 completo el 19-12-2026 desde reposo con Codex,
rama, pruebas, evidencias, revisión independiente de Astra en lectura, hasta
dos correcciones y PR para fusión humana. Acepta cuota desconocida de sesión
para verificación técnica y PR de esta entrega con cero EUR adicionales.
Sin cierre económico ni autorización de las siguientes entregas.

## Alcance (incluido / fuera de alcance)

Coordinación revisa el plan y elige una consulta léxica local explicable.
Reutiliza los ciclos, pruebas y validadores existentes. Un índice externo
añadiría transferencia y coste sin conocer todavía las omisiones. Revisar la
elección si faltan coincidencias útiles. Riesgo alto por entrada de datos.

Incluye registro curado, consulta, ejemplo, pruebas, plantilla, manual y ruta.
Excluye puntos 2 a 7 salvo planificación, aprendizaje automático, ejecución de
las referencias, modelos de pago, datos privados y cambios en productos,
agentes, ejecutor, permisos, CI y estado activo.

## Archivos permitidos

- work-packages/WP-028-memoria-errores.md
- work-packages/_TEMPLATE.md
- docs/03-hoja-de-ruta.md
- docs/manual/MANUAL.md
- docs/manual/09-piloto-supervisado.md
- docs/manual/16-memoria-errores.md
- docs/manual/ejemplos/consulta-memoria.json
- memoria/errores.json
- scripts/memoria_errores.py
- tests/memoria/test_memoria_errores.py
- evidence/WP-028/**

## Archivos prohibidos

- work-packages/ACTIVE
- .github/**
- .claude/**
- .agents/**
- .codex/**
- CLAUDE.md
- AGENTS.md
- CODEOWNERS
- specs/**
- scripts/coste_fases.py
- scripts/regresiones.py
- tests/finops/**
- tests/diagnostico/**
- tests/regresiones/**
- tests/aprendizaje/**

## Contratos técnicos (interfaces, schemas, eventos, invariantes)

CLI Python 3.11 sin dependencias, WP explícito y consulta JSON por stdin.
Esquemas cerrados y acotados, registro local fijo. Salida JSON, código 0
para consulta válida incluso sin coincidencias y 2 para datos inválidos.
Nunca copiar la tarea a la salida, ejecutar texto ni abrir rutas de la consulta.

## Entorno autorizado (herramientas, comandos, red, secretos)

Coordinación usa Git y lectura de GitHub, rama y PR del WP. Código candidato
en aislamiento de macOS sin escritura de archivos, red ni credenciales.
Solo materiales de la FDA y ejemplos sintéticos. Astra revisa en lectura.

## Verificación (comandos de validación + criterios de aceptación medibles)

WP028_CONTRACT_BASE es el commit que solo incorpora el contrato. Revisar
también el diff completo desde la base original. Fijar pruebas antes de
implementar. Catálogo de 68d74de110a503f9dc288659c1c8ffc9b5a80765, riesgo alto,
áreas costes y consumo por los precedentes, con diagnóstico transversal.

```bash
git diff --check 68d74de110a503f9dc288659c1c8ffc9b5a80765
bash tests/governance/check-active.sh
python3 evidence/WP-000/checks/check-manual.py
python3 -I -B -m unittest discover -s tests/memoria -v
python3 -I -B scripts/memoria_errores.py WP-028 < docs/manual/ejemplos/consulta-memoria.json
python3 -I -B scripts/regresiones.py WP-028 ejecutar --areas costes consumo --riesgo alto
python3 scripts/check_scope.py WP-028 "${WP028_CONTRACT_BASE:?}...HEAD"
```

- [ ] A. Registrar al menos cinco fallos reales de cinco WPs con identificador estable, origen, hallazgo, riesgo, estado, señales, error, causa, prevención y prueba existente. Comprobar trazabilidad.
- [ ] B. Recuperar cada precedente con una tarea afín. Probar acentos, mayúsculas, palabras completas, orden explicable y estable, límite con omisiones visibles, retirados y ausencia de coincidencias.
- [ ] C. Rechazar WP ajeno, claves repetidas, tipos, tamaños, identificadores, referencias y registros inválidos sin eco ni resultados parciales. Probar aislamiento.
- [ ] D. Mostrar una consulta reproducible. Incorporar el uso preventivo y el mantenimiento a plantilla y manual, registrar siete prioridades y salida humana del paréntesis sin activar otros puntos.
- [ ] E. Verificar las 50 regresiones COS-01 a COS-12, DIA-01 a DIA-19 y USO-01 a USO-19, alcance, reposo, coste y revisión independiente.

## Evidencias exigidas (qué debe aparecer en evidence/WP-XXX/)

Preparación, referencia del contrato, comandos con salidas y códigos, ejemplo,
evaluación A a E, límites, cost.md, revisión y ciclos si aplican.

## Condiciones de parada específicas

Aplican las generales y DEC-010. Parar ante gasto, cambio de alcance o ADR,
acceso necesario a producto, vulnerabilidad o tercera corrección.

## Migración / rollback

Sin migración. Retirar lecciones obsoletas por PR conservando su historial.
Para deshacer el conjunto, revertir esta entrega por PR de fusión humana.
