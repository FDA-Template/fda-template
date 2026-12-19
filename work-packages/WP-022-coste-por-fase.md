# WP-022 — Elegir el plan y ver el consumo de IA por fase

estado: in_progress
prioridad: P0
agente_responsable: Codex por delegación puntual del operador
agente_revisor: GPT-6.3 Astra high, contexto nuevo, solo lectura y lente de seguridad
requisitos: encargo del operador del 19-12-2026 y DEC-018
adr: ADR-001 y ADR-002 sin cambios, DEC-001/004/010/012
presupuesto_max_eur: 0
max_ciclos_correccion: 2
base_git: b9e11f88996050abb5632910904c675327c7b556

## Objetivo y contexto

Antes de programar, el coordinador puede justificar el camino elegido y comparar
perfiles. Tras cada paso puede localizar el consumo conocido y la parte que falta.
Una sola entrega reutilizable en la plantilla, con el proceso y la herramienta
explicados en el manual. El operador autorizó expresamente WP-022 completo desde
reposo el 19-12-2026, incluida autoría Codex, comprobaciones, revisión, C1/C2 y
PR con fusión humana. Aceptó cuota de esta sesión desconocida y 0 EUR de gasto
adicional solo aquí. Esta decisión no habilita cierres ordinarios sin coste.

## Alcance (incluido / fuera de alcance)

Incluye paréntesis priorizado, comparación de opciones al preparar el WP,
comprobaciones por fase, ejemplo, calculador auxiliar local, pruebas y evidencia.
Fuera quedan productos, facturación, telemetría automática, agentes, elección
efectiva del modelo, permisos, cambios de estado global e infraestructura.
Se descarta una hoja manual sin pruebas por el riesgo de doble cómputo y se
pospone la integración en el ejecutor hasta tener fuentes conciliables. Python
estándar permite probarlo sin instalar ni contratar nada. Revisar esta elección
si falta una fuente en el siguiente piloto. No hay ahorro acreditado.

## Archivos permitidos

- work-packages/WP-022-coste-por-fase.md
- work-packages/_TEMPLATE.md
- docs/03-hoja-de-ruta.md
- docs/manual/MANUAL.md
- docs/manual/06-costes-y-metricas.md
- docs/manual/09-piloto-supervisado.md
- docs/manual/10-coste-por-fase.md
- docs/manual/ejemplos/coste-fases.json
- scripts/coste_fases.py
- tests/finops/test_coste_fases.py
- evidence/WP-022/**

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

## Contratos técnicos (interfaces, schemas, eventos, invariantes)

CLI Python 3.11 sin dependencias, WP explícito y JSON local por entrada estándar.
Un registro por unidad sin solapamiento. USD declarados separados de simulaciones
por perfil con consumo constante. EUR por división. Sin cifras inventadas. Salidas
0 para registro con importes completos dentro del techo incluida reserva, 2 para
entrada inválida y 3 para datos financieros insuficientes o exceso. El resultado
no aprueba gasto ni sustituye cost.md. El perfil no otorga permisos.

## Entorno autorizado (herramientas, comandos, red, secretos)

Git y herramientas locales, stdlib, aislamiento de macOS sin escritura ni red para
el código nuevo, lectura y publicación GitHub de la rama y PR por coordinación.
Sin secretos ni proveedores de pago. Solo insumos ficticios o metadatos mínimos.
Sin activar la fábrica, sin modificar hooks y sin fusión delegada.

## Verificación (comandos de validación + criterios de aceptación medibles)

WP022_CONTRACT_BASE es el primer commit de la rama. Solo añade este contrato.
Se comprueba aparte y se contrasta la lista completa con la base original.
Las pruebas de aceptación se fijan en el siguiente commit antes del calculador.

```bash
git diff --check b9e11f88996050abb5632910904c675327c7b556
bash tests/governance/check-active.sh
python3 evidence/WP-000/checks/check-manual.py
python3 -I -B -m unittest discover -s tests/finops -v
python3 -I -B scripts/coste_fases.py WP-900 --perfil equilibrado < docs/manual/ejemplos/coste-fases.json
python3 scripts/check_scope.py WP-022 "${WP022_CONTRACT_BASE:?}...HEAD"
```

- [ ] A. Ruta por valor con retorno, plantilla y manual con revisión del plan, prueba por fase, autor y revisión independiente, límites y deuda.
- [ ] B. Probar acumulado en orden, grupos de fase, capa y modelo, fallos y correcciones sin duplicar caché ni razonamiento.
- [ ] C. Probar al menos tres perfiles configurables, revisión en lectura y separación de histórico y simulación. Ejemplo reproducible.
- [ ] D. Probar coste y tipo ausentes, reserva, exceso, duplicados, importes y tokens inválidos, WP incorrecto y entrada mal formada.
- [ ] E. Alcance completo conforme, manual válido, estado en reposo intacto y revisión independiente con lente de seguridad antes de publicación.

## Evidencias exigidas (qué debe aparecer en evidence/WP-022/)

Salidas y códigos, evaluación por criterio, autoridad, coste en cost.md, límites,
referencias de contrato y pruebas, revisión y ciclos si aplican.

## Condiciones de parada específicas

Aplican las generales y DEC-010. Parar ante necesidad de gasto, acceso a producto,
cambio de alcance o de ADR, tercera corrección o imposibilidad de verificar.

## Migración / rollback

Sin migración. Revertir la entrega mediante PR humana, conservando el historial.
