# WP-025 — Biblioteca de pruebas reutilizables por área y riesgo

estado: in_progress
prioridad: P0
agente_responsable: Codex por delegación puntual del operador
agente_revisor: GPT-6.3 Astra high, contexto nuevo, solo lectura y lente de seguridad
requisitos: punto 4 del paréntesis y autorización del operador del 19-12-2026
adr: ADR-001 y ADR-002 sin cambios, DEC-010 y DEC-018
presupuesto_max_eur: 0
max_ciclos_correccion: 2
base_git: ce68a6ad95a55029e0ac751e8a68abd5c8f9d0f0

## Objetivo y contexto

Antes de programar, coordinación puede fijar qué regresiones repetir según
el riesgo y las áreas afectadas. QA puede ejecutarlas y localizar fallos y
omisiones por identificador estable. Los casos de interfaz pueden aplicarse a
observaciones de otro WP sin copiar datos de producto. El 19-12-2026 el operador
autorizó WP-025 completo desde reposo, con Codex, biblioteca, manual, ruta,
pruebas, revisión independiente Astra en lectura, hasta dos correcciones y PR
para fusión humana. Aceptó cuota desconocida de sesión y cero gasto adicional
para verificación técnica y PR de esta instancia. Sin cierre económico.
La pausa de producto continúa y la excepción de prioridad se mantiene.

## Alcance (incluido / fuera de alcance)

Incluye catálogo, selección y ejecución local de las pruebas originales de
WP-022 a WP-024, cinco escenarios de interfaz, comparación de observaciones
con expectativas, casos controlados, manual, ruta y evidencias. Coordinación
elige reutilizar los unittest originales para que solo exista una copia de
cada prueba. Un listado manual se desactualiza y un servicio de ejecución
añadiría permisos innecesarios. Riesgo por entrada de datos y selección de
pruebas. Se revisan la ausencia de órdenes externas y los falsos positivos.

Fuera quedan modificación de pruebas anteriores, controles obligatorios nuevos,
agentes, productos, navegador, servicios, cambios de permisos, ejecución de
modelos de pago y puntos 5 y 6. La biblioteca complementa el contrato del WP.

## Archivos permitidos

- work-packages/WP-025-biblioteca-regresiones.md
- docs/03-hoja-de-ruta.md
- docs/manual/MANUAL.md
- docs/manual/09-piloto-supervisado.md
- docs/manual/13-biblioteca-regresiones.md
- scripts/regresiones.py
- scripts/casos_interfaz.py
- tests/regresiones/catalogo.json
- tests/regresiones/ensayo.json
- tests/regresiones/test_regresiones.py
- evidence/WP-025/**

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
- tests/finops/**
- tests/diagnostico/**
- tests/guard/**

## Contratos técnicos (interfaces, schemas, eventos, invariantes)

CLI Python 3.11 sin dependencias, WP explícito, plan o ejecución por áreas y
riesgo. Informe JSON en stdout con selección, resultado por caso y recuentos.
0 para plan válido o casos correctos, 1 si hay regresión o falta una prueba
seleccionada, 2 para datos o configuración inválidos. Sin ejecución de código
indicado por el usuario. Ensayo de interfaz diferenciado de observación de
producto. Una ejecución correcta no dicta aceptación ni fusión.

## Entorno autorizado (herramientas, comandos, red, secretos)

Coordinación usa Git y lectura de GitHub, rama y PR del WP. Código nuevo y
baterías seleccionadas en aislamiento de macOS sin escritura de archivos,
sin red ni secretos. Solo datos sintéticos, Git del clon limpio y ejemplos
públicos ya fijados por los WP anteriores. Sin proveedores de pago.

## Verificación (comandos de validación + criterios de aceptación medibles)

WP025_CONTRACT_BASE es el commit que solo incorpora el contrato. Contrastar el
diff completo con la base original. Fijar aceptación antes de implementar.

```bash
git diff --check ce68a6ad95a55029e0ac751e8a68abd5c8f9d0f0
bash tests/governance/check-active.sh
python3 evidence/WP-000/checks/check-manual.py
python3 -I -B -m unittest discover -s tests/regresiones -v
python3 -I -B scripts/regresiones.py WP-025 ejecutar --areas todas --riesgo alto --origen ensayo < tests/regresiones/ensayo.json
python3 scripts/check_scope.py WP-025 "${WP025_CONTRACT_BASE:?}...HEAD"
```

- [ ] A. Inventario trazable de las 50 pruebas existentes sin modificar sus fuentes. Detectar referencias rotas y duplicadas. Ejecutar las 50 en la selección completa.
- [ ] B. Probar planificación sin ejecución, selección determinista por área, combinación sin duplicar, tres niveles de riesgo y conservación de regresiones de correcciones previas.
- [ ] C. Probar recarga lenta, error y recuperación, selección, caducidad y revocación en sesión. Control válido y alteración aislada por escenario. Distinguir ensayo de evidencia observada vinculada a WP y revisión.
- [ ] D. Rechazar entrada ambigua, WP ajeno, revisión incorrecta y tipos inválidos. Fallar ante casos ausentes, fallidos o saltados sin reflejar contenido libre.
- [ ] E. Alcance, aislamiento, reposo, manual y revisión independiente conformes. Documentar cómo añadir un caso y medir correcciones y omisiones sin afirmar ahorro.

## Evidencias exigidas (qué debe aparecer en evidence/WP-XXX/)

Preparación, contrato y pruebas fijadas, comandos y salidas con códigos, plan,
ejecución y evaluación por criterio, coste en cost.md, revisión y ciclos si aplican.

## Condiciones de parada específicas

Aplican las generales y DEC-010. Parar ante necesidad de gasto, cambio de
alcance o ADR, acceso a producto o una tercera corrección.

## Migración / rollback

Sin migración. Revertir la entrega mediante PR humana, conservando el historial.
