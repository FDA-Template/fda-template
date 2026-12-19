# WP-029 — Descubrimiento automático de funcionalidades existentes

estado: in_progress
prioridad: P0
agente_responsable: Codex por delegación puntual del operador
agente_revisor: GPT-6.3 Astra high, contexto nuevo, solo lectura y lente de seguridad
requisitos: segundo paréntesis, punto 2 y autorización del operador del 19-12-2026
adr: ADR-001 y ADR-002 sin cambios, DEC-001, DEC-004, DEC-010 y DEC-018
presupuesto_max_eur: 0
max_ciclos_correccion: 2
base_git: f9e14ed0f7f8eb64a913be5befc0f5a6dd2dd987

## Objetivo y contexto

Antes de programar, localizar funciones Python candidatas, sus llamadas y
sus pruebas dentro de los directorios autorizados. Ante «calcular la media»,
encontrar una implementación con otro nombre y distinguirla de un homónimo.
No decidir todavía si conviene reutilizarla.

Tras confirmar la fusión de PR 96, el operador autorizó el 19-12-2026 WP-029
completo desde reposo con Codex, rama, consulta en lectura, ejemplos de media
y FDA real, pruebas, plantilla, manual, ruta, evidencias, Astra independiente
en lectura, hasta dos correcciones y PR para fusión humana. Acepta cuota de
sesión desconocida y cero EUR adicionales para verificación técnica y PR.
Sin cierre económico. Se mantiene la pausa de producto.

## Alcance (incluido / fuera de alcance)

Coordinación revisó el plan. El análisis sintáctico de WP-025 permite estudiar
Python sin cargarlo. Se reutilizan validación de WP-022 y lectura y tratamiento
de texto de WP-028. Una búsqueda literal pierde implementaciones renombradas.
Preferir reglas locales explicables y revisar la elección si faltan candidatos
útiles en entregas reales. Riesgo alto por entrada de texto y lectura de fuentes.

Memoria previa en la base original, tres avisos sin omisiones. Aplicar ERR-003
rechazando identificadores extra y raíces repetidas antes de inspeccionar,
ERR-001 con un control que solo varía una clave repetida y ERR-006 con una
fuente que fallaría al importarse y vigilancia de ejecución.

Incluye funciones de módulo, síncronas y asíncronas, y llamadas directas
resolubles con importaciones y alias habituales. Se excluyen otros lenguajes,
resolución dinámica completa, certificación de equivalencia, selección de
reutilización y puntos 3 a 7. Sin acceso a producto, modelos de pago, cambios
de agentes, ejecutor, permisos, CI ni activación.

## Archivos permitidos

- work-packages/WP-029-descubrimiento.md
- work-packages/_TEMPLATE.md
- docs/03-hoja-de-ruta.md
- docs/manual/MANUAL.md
- docs/manual/09-piloto-supervisado.md
- docs/manual/17-descubrimiento.md
- docs/manual/ejemplos/descubrimiento.json
- docs/manual/ejemplos/descubrimiento-fda.json
- scripts/descubrir.py
- tests/descubrimiento/test_descubrir.py
- tests/descubrimiento/ejemplo/**
- evidence/WP-029/**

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
- scripts/memoria_errores.py
- tests/memoria/**

## Contratos técnicos (interfaces, schemas, eventos, invariantes)

CLI Python 3.11 sin dependencias, WP explícito, directorios relativos acotados
y consulta JSON cerrada por stdin. Salida JSON con cobertura, ubicación,
motivos y referencias separadas. Código 0 para búsqueda válida, incluso sin
coincidencias, 2 para datos inválidos o análisis fallido sin resultados
parciales. No emitir texto de tareas, código fuente, literales ni trazas.

## Entorno autorizado (herramientas, comandos, red, secretos)

Coordinación usa Git y lectura de GitHub, rama y PR del WP. Código candidato
en aislamiento de macOS sin escritura de archivos, red ni credenciales.
Solo materiales de la FDA y ejemplos sintéticos. Astra revisa en lectura.

## Verificación (comandos de validación + criterios de aceptación medibles)

WP029_CONTRACT_BASE es el commit que solo incorpora el contrato. Contrastar
también el diff completo desde la base original. Fijar aceptación y ejemplos
antes de implementar. Catálogo de f9e14ed0f7f8eb64a913be5befc0f5a6dd2dd987, riesgo alto,
áreas costes y consumo con diagnóstico por reutilización de validadores.

```bash
git diff --check f9e14ed0f7f8eb64a913be5befc0f5a6dd2dd987
bash tests/governance/check-active.sh
python3 evidence/WP-000/checks/check-manual.py
python3 -I -B -m unittest discover -s tests/descubrimiento -v
python3 -I -B scripts/descubrir.py WP-029 tests/descubrimiento/ejemplo < docs/manual/ejemplos/descubrimiento.json
python3 -I -B scripts/descubrir.py WP-029 scripts tests/regresiones < docs/manual/ejemplos/descubrimiento-fda.json
python3 -I -B -m unittest discover -s tests/memoria -v
python3 -I -B scripts/regresiones.py WP-029 ejecutar --areas costes consumo --riesgo alto
python3 scripts/check_scope.py WP-029 "${WP029_CONTRACT_BASE:?}...HEAD"
```

- [ ] A. Hallar una media renombrada por indicio de cálculo, reconocer sinónimos y separar el homónimo solo nominal. Probar acentos, orden estable, ausencia de coincidencias, límite y omisiones visibles.
- [ ] B. Ubicar definición, usos y pruebas por ruta y línea. Probar alias, llamada local, función asíncrona, homónimos de módulos y referencias ambiguas sin atribuir. Recuperar validar_catalogo, su uso y su prueba en la FDA real.
- [ ] C. No importar ni ejecutar fuentes. Probar aislamiento, esquema, claves y argumentos repetidos, rutas externas o enlazadas, límites, Python dañado y rechazo sin eco. Mostrar qué parte se analizó.
- [ ] D. Dos ejemplos reproducibles, consulta previa de memoria, manual, plantilla y hoja de ruta coherentes con la pausa y las limitaciones.
- [ ] E. Verificar memoria y 50 regresiones COS-01 a COS-12, DIA-01 a DIA-19 y USO-01 a USO-19, alcance, reposo, coste y revisión independiente.

## Evidencias exigidas (qué debe aparecer en evidence/WP-XXX/)

Preparación, referencia del contrato, comandos con salidas y códigos, ejemplo,
evaluación A a E, límites, cost.md, revisión y ciclos si aplican.

## Condiciones de parada específicas

Aplican las generales y DEC-010. Parar ante gasto, cambio de alcance o ADR,
acceso necesario a producto, vulnerabilidad o tercera corrección.

## Migración / rollback

Sin migración ni índice persistente. Revertir la entrega mediante PR de
fusión humana conservando el historial.
