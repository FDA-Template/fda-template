# WP-032 — Incorporación y selección automática de regresiones

estado: in_progress
prioridad: P0
agente_responsable: Codex por delegación puntual del operador
agente_revisor: GPT-6.3 Astra high, contexto nuevo, solo lectura y lente de seguridad
requisitos: segundo paréntesis, punto 5 y autorización del operador del 19-12-2026
adr: ADR-001 y ADR-002 sin cambios, DEC-001, DEC-004, DEC-010 y DEC-018
presupuesto_max_eur: 0
max_ciclos_correccion: 2
base_git: e2ab204fd0191c440804a36d756fcce027ad8184

## Objetivo y contexto

Un fallo histórico corregido aporta automáticamente una prueba a la biblioteca
consultada por el siguiente cambio afín. Mostrar por qué se elige o descarta
cada caso, qué se ejecutó y qué queda sin cubrir.

El 19-12-2026, tras la integración de PR 99, el operador autorizó WP-032
completo desde reposo con Codex, incorporación y selección por cambio y riesgo,
ejecución y omisiones, caso de WP-031, pruebas, plantilla, manual, ruta,
evidencias, rama, Astra independiente en lectura con seguridad, dos ciclos
máximos y PR para fusión humana. Aceptó cuota desconocida y cero EUR
adicionales para verificación técnica y PR. Sin cierre económico.

## Alcance (incluido / fuera de alcance)

Coordinación revisó el plan en la base indicada. Incorporar en memoria, sin
editar el catálogo original, métodos de correcciones acreditadas de WP-029 y
WP-031. Fijar fuentes de confianza por suite, comprobar fallo previo, éxito
posterior y prueba actual. Resolver las áreas y dependencias a partir de las
rutas declaradas del cambio. Riesgo alto por entrada JSON y ejecución de
pruebas locales. Distinguir plan y ejecución, y registrar exclusiones.

Memoria previa en la base, ERR-001, ERR-002 y ERR-006. Comprobar claves
repetidas, registros incompletos y ausencia de ejecución al planificar.

### Decisión de reutilización antes de programar

En scripts, tests/descubrimiento, tests/regresiones y tests/duplicaciones,
WP-029 localiza seleccionar, metodos y ejecutar_prueba. Ampliar la biblioteca
de WP-025 para admitir suites de confianza internas sin cambiar su CLI ni su
selección original. WP-030 devuelve coherente para crear la incorporación
automática tras contrastar el inventario existente. Mantener a mano dos listas
de métodos permitiría que una quedara desactualizada.

Quedan fuera generación autónoma de código de prueba, adopción sin revisión,
análisis del historial privado, observación de interfaz, productos, cambios de
ACTIVE, agentes, ejecutor de agentes, CI, hooks, permisos, modelos de pago y
puntos 6 y 7. El cambio se declara al invocar la herramienta local.

## Archivos permitidos

- work-packages/WP-032-regresiones-automaticas.md
- work-packages/_TEMPLATE.md
- docs/03-hoja-de-ruta.md
- docs/manual/MANUAL.md
- docs/manual/09-piloto-supervisado.md
- docs/manual/13-biblioteca-regresiones.md
- docs/manual/20-regresiones-automaticas.md
- docs/manual/ejemplos/regresiones-auto.json
- scripts/regresiones.py
- scripts/regresiones_auto.py
- tests/regresiones_auto/test_regresiones_auto.py
- tests/regresiones_auto/cambio.json
- evidence/WP-032/**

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
- tests/finops/**
- tests/diagnostico/**
- tests/regresiones/**
- tests/aprendizaje/**
- scripts/memoria_errores.py
- tests/memoria/**
- scripts/descubrir.py
- tests/descubrimiento/**
- scripts/diagnostico.py
- scripts/reutilizacion.py
- tests/reutilizacion/**
- scripts/duplicaciones.py
- tests/duplicaciones/**

## Contratos técnicos (interfaces, schemas, eventos, invariantes)

Python 3.11 sin dependencias, WP explícito, plan o ejecutar, JSON acotado
por stdin con versión 1, wp, riesgo y cambios. Ningún comando, clase o módulo
ejecutable procede de la entrada. Salida JSON y código 0 para plan completo o
ejecución correcta, 1 para cobertura incompleta, fallo, error u omisión, 2 para
entrada o fuente inválida sin eco, traza ni informe parcial.

## Entorno autorizado (herramientas, comandos, red, secretos)

Coordinación utiliza Git local y GitHub para consultar, publicar rama y PR.
Código candidato en copia de confianza aislada en macOS, sin red, escritura
de archivos ni credenciales. Casos de la FDA y ejemplos sintéticos. Astra
contrasta en lectura con el contrato y aceptación originales.

## Verificación (comandos de validación + criterios de aceptación medibles)

WP032_CONTRACT_BASE apunta al commit exclusivo del contrato. Revisar además
todo el cambio desde main. Fijar pruebas y ejemplos antes de implementar.
Selección de la base e2ab204fd0191c440804a36d756fcce027ad8184, riesgo alto por entrada
y biblioteca común. COS-01 a COS-12, DIA-01 a DIA-19 y USO-01 a USO-19,
más dos métodos de WP-029/C1 y uno de WP-031/C1 con sus variantes.

```bash
git diff --check e2ab204fd0191c440804a36d756fcce027ad8184
bash tests/governance/check-active.sh
python3 evidence/WP-000/checks/check-manual.py
python3 -I -B -m unittest discover -s tests/regresiones_auto -v
python3 -I -B scripts/regresiones_auto.py WP-032 plan < docs/manual/ejemplos/regresiones-auto.json
python3 -I -B scripts/regresiones_auto.py WP-032 ejecutar < docs/manual/ejemplos/regresiones-auto.json
python3 -I -B scripts/duplicaciones.py WP-032 e2ab204fd0191c440804a36d756fcce027ad8184 HEAD scripts tests/regresiones_auto tests/regresiones tests/duplicaciones tests/descubrimiento
python3 -I -B -m unittest discover -s tests/regresiones -v
python3 -I -B scripts/regresiones_auto.py WP-032 ejecutar < tests/regresiones_auto/cambio.json
python3 scripts/check_scope.py WP-032 "${WP032_CONTRACT_BASE:?}...HEAD"
```

- [ ] A. Incorporar sin lista manual de métodos las tres pruebas de ambos ciclos cerrados. Trazar antes y después. Rechazar fuentes alteradas, ausentes o incompletas.
- [ ] B. Elegir por rutas y riesgo sin duplicados. Probar un cambio posterior del detector con las cuatro variantes de WP-031, dependencias, riesgo creciente y 53 casos internos a riesgo alto.
- [ ] C. Plan sin carga ni ejecución de pruebas. Identificar casos fuera de selección, interfaz aparte, cambios sin cobertura y resultados omitidos, fallidos o erróneos. Ningún éxito vacío ni parcial.
- [ ] D. Rechazar identidad, formato, tamaño, claves y rutas ambiguas sin filtrar entrada. Solo suites locales autorizadas. Verificar aislamiento y compatibilidad con el selector original.
- [ ] E. Documentar uso en planificación, QA y correcciones. Verificar duplicaciones, reposo, alcance, coste y revisión independiente, con manual, plantilla y hoja de ruta actualizados.

## Evidencias exigidas (qué debe aparecer en evidence/WP-XXX/)

Preparación, base de contrato, salidas y códigos, contraste del ejemplo,
criterios A a E, coste en cost.md, límites, revisión y ciclos si aplican.

## Condiciones de parada específicas

Aplican las generales y DEC-010. Parar ante gasto, cambio de alcance o ADR,
acceso necesario a producto, vulnerabilidad o tercera corrección.

## Migración / rollback

Sin migración. Revertir por PR de fusión humana conservando el historial.
