# WP-024 — Captura automática de consumo por fase, capa y modelo

estado: in_progress
prioridad: P0
agente_responsable: Codex por delegación puntual del operador
agente_revisor: GPT-6.3 Astra high, contexto nuevo, solo lectura y lente de seguridad
requisitos: punto 3 del paréntesis y autorización del operador del 19-12-2026
adr: ADR-001 y ADR-002 sin cambios, DEC-001, DEC-004, DEC-010 y DEC-018
presupuesto_max_eur: 0
max_ciclos_correccion: 2
base_git: 45cba57c08a527debdec483044d8bca2ce2b6626

## Objetivo y contexto

El coordinador obtiene un extracto mínimo por ejecución y un acumulado por
fase, capa y modelo sin transcribir tokens ni importes. Se distinguen consumo,
estimación e información ausente. El operador autorizó WP-024 completo desde
reposo el 19-12-2026 con autoría Codex, diagnóstico de consumo, pruebas, revisión
Astra independiente, hasta dos correcciones y PR para fusión humana. Aceptó
cuota desconocida de la sesión y cero gasto adicional para verificación técnica
y PR de este WP. La pausa de producto continúa y la excepción de prioridad se
mantiene. No hay cierre económico ni autorización transferible.

## Alcance (incluido / fuera de alcance)

Incluye lectura de salidas de Codex y Claude por entrada estándar, resumen y
conciliación con inventario, reutilización del calculador, demostración histórica
sobre el extracto público de WP-018, manual, ruta, pruebas y evidencia.
Coordinación prefiere procesar la salida ya disponible frente a transcribir
contadores o instalar telemetría con acceso a sesiones. Preserva el dato de
origen y separa simulaciones. Revisar si el ejecutor no permite exportar uso.

Fuera quedan productos, sesiones privadas, credenciales, automatización global,
configuración del motor o agentes, servicios, invocaciones de pago, reanudaciones
de Claude con saldo arrastrado, modificación de expedientes anteriores o reglas
de coste, aprobación de gasto, fusión y puntos 4 a 6.

## Archivos permitidos

- work-packages/WP-024-captura-consumo.md
- docs/03-hoja-de-ruta.md
- docs/manual/MANUAL.md
- docs/manual/06-costes-y-metricas.md
- docs/manual/09-piloto-supervisado.md
- docs/manual/10-coste-por-fase.md
- docs/manual/12-captura-consumo.md
- docs/manual/ejemplos/control-uso.json
- scripts/captura_uso.py
- scripts/coste_fases.py
- tests/finops/test_captura_uso.py
- tests/finops/reproducir_f1.py
- evidence/WP-024/**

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

CLI Python 3.11 estándar sin red ni escritura. WP explícito. Una captura
por invocación con identificador estable, fase, capa, ciclo y versión. Salida
saneada por stdout. El resumen por WP contrasta inventario y suma, informa
cobertura y lagunas. 0 indica informe generado, 2 entrada inválida, 3 con
lagunas en modo estricto. Sin permisos de ejecución ni certificación automática
de fuente o factura. Mantener compatibilidad con el formato y pruebas de WP-022.

## Entorno autorizado (herramientas, comandos, red, secretos)

Coordinación usa Git, documentación oficial y GitHub para consultar, publicar
rama y abrir PR. Pruebas aisladas en macOS, sin red, escritura de archivos ni
secretos. Datos sintéticos y solo lectura de evidence/WP-018/cost-f1.json para
la demostración. No ejecutar código histórico ni lanzar modelos de pago.

## Verificación (comandos de validación + criterios de aceptación medibles)

WP024_CONTRACT_BASE es el commit que solo incorpora el contrato. Contrastar el
diff completo con la base original. Fijar aceptación antes de implementar.

```bash
git diff --check 45cba57c08a527debdec483044d8bca2ce2b6626
bash tests/governance/check-active.sh
python3 evidence/WP-000/checks/check-manual.py
python3 -I -B -m unittest discover -s tests/finops -v
python3 -I -B tests/finops/reproducir_f1.py WP-018 < evidence/WP-018/cost-f1.json
python3 scripts/check_scope.py WP-024 "${WP024_CONTRACT_BASE:?}...HEAD"
```

- [ ] A. Probar captura de Codex JSONL y Claude JSON, separación de caché y razonamiento, fallos y datos parciales. Ningún texto privado ni identificador de sesión en claro.
- [ ] B. Probar agregados por fase, capa y modelo, importes únicos por llamada, estimación separada, inventario, coste por aceptación y tiempo humano desconocido.
- [ ] C. Detectar duplicados, WP ajeno, negativos, datos incoherentes, eventos truncados, sesiones repetidas y diferencias de conciliación. Verificar modo estricto.
- [ ] D. Reproducir ambos intentos R2 de WP-018, incluido el fallido, y conciliar exactamente 5.6754402 USD con su F1 sin inventar tokens ausentes. Preservar el extracto original.
- [ ] E. Regresiones de WP-022, aislamiento, reposo, alcance, manual y revisión independiente conformes. Documentar cobertura real y limitaciones.

## Evidencias exigidas (qué debe aparecer en evidence/WP-XXX/)

Preparación, contrato y pruebas fijadas, comandos y salidas con códigos, caso
real, evaluación por criterio, coste en cost.md, revisión y ciclos si aplican.

## Condiciones de parada específicas

Aplican las generales y DEC-010. Parar ante necesidad de gasto, cambio de
alcance o ADR, acceso a sesiones privadas o una tercera corrección.

## Migración / rollback

Sin migración. Revertir la entrega mediante PR humana, conservando el historial.
