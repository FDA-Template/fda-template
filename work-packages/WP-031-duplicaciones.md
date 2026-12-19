# WP-031 — Detección de duplicaciones nuevas en cada cambio

estado: in_progress
prioridad: P0
agente_responsable: Codex por delegación puntual del operador
agente_revisor: GPT-6.3 Astra high, contexto nuevo, solo lectura y lente de seguridad
requisitos: segundo paréntesis, punto 4 y autorización del operador del 19-12-2026
adr: ADR-001 y ADR-002 sin cambios, DEC-001, DEC-004, DEC-010 y DEC-018
presupuesto_max_eur: 0
max_ciclos_correccion: 2
base_git: 784d1f20b584b459011b81a1e8773119bea7b9ce

## Objetivo y contexto

Al verificar cada candidata Python, señalar nuevas copias exactas y variantes
renombradas de funciones sin volver a denunciar duplicaciones heredadas ni
traslados. Mostrar qué revisar, dónde y por qué. Medir falsas alarmas antes
de proponer cualquier bloqueo.

Tras confirmar PR 98 integrada, el operador autorizó el 19-12-2026 WP-031
completo desde reposo con Codex, rama, detector local consultivo, caso real
de la FDA, pruebas, plantilla, manual, ruta, evidencias, Astra independiente
en lectura, hasta dos correcciones y PR para fusión humana. Acepta cuota de
sesión desconocida y cero EUR adicionales para verificación técnica y PR.
Sin cierre económico. Se mantiene la pausa de producto.

## Alcance (incluido / fuera de alcance)

Coordinación revisó el plan en 784d1f20b584b459011b81a1e8773119bea7b9ce. Riesgo alto
por entrada de datos y fuentes. Usar revisiones Git fijadas en una copia
local y saneada. Comparar inventarios de funciones completas de módulo y
métodos. Avisar al aumentar las apariciones de una misma estructura a partir
de la segunda. Contrastar llamadas y constantes, sin inferir equivalencia.
Distinguir también igualdad invertida de dos longitudes como indicio débil.

Memoria previa en la misma base, sin omisiones. ERR-002 exige detectar
inventarios truncados, ERR-003 probar identidad y raíces repetidas, ERR-006
vigilar que no se cargan ni ejecutan las fuentes.

### Decisión de reutilización antes de programar

Descubrimiento sobre scripts, tests/descubrimiento, tests/diagnostico y
tests/reutilizacion. Reutilizar git de diagnostico.py y los límites, raíces y
filtros de descubrir.py. Comprobación de WP-030 coherente para crear solo
la comparación estructural, tras revisar scripts y no encontrar una función
de deduplicación. La búsqueda literal de nombres pierde variantes. Mantener
intactos los consumidores y repetir sus pruebas. Revisar la regla si el
contraste revela omisiones o falsas alarmas en uso real.

Excluidos cambios de productos, datos privados, CI, ACTIVE, permisos, agentes,
ejecutor, hooks, modelos de pago, bloqueo automático, refactorización de las
coincidencias y puntos 5 a 7. El detector se invoca en verificación por cambio
y tras correcciones. Sin monitor en segundo plano.

## Archivos permitidos

- work-packages/WP-031-duplicaciones.md
- work-packages/_TEMPLATE.md
- docs/03-hoja-de-ruta.md
- docs/manual/MANUAL.md
- docs/manual/09-piloto-supervisado.md
- docs/manual/19-duplicaciones.md
- scripts/duplicaciones.py
- tests/duplicaciones/test_duplicaciones.py
- tests/duplicaciones/casos.json
- tests/duplicaciones/medir.py
- evidence/WP-031/**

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
- scripts/descubrir.py
- tests/descubrimiento/**
- scripts/diagnostico.py
- scripts/reutilizacion.py
- tests/reutilizacion/**

## Contratos técnicos (interfaces, schemas, eventos, invariantes)

CLI Python 3.11 sin dependencias, WP explícito, base y candidata por SHA
completo (HEAD permitido para candidata), raíces relativas de WP-029.
Solo commits relacionados en orden. Salida JSON con cobertura, revisiones y
avisos acotados. Salida 0 con o sin avisos y 2 ante datos inválidos sin
resultado parcial, texto de código, literales ni trazas.

## Entorno autorizado (herramientas, comandos, red, secretos)

Coordinación usa Git y lectura de GitHub, rama y PR del WP. Código candidato
en aislamiento de macOS sin escritura de archivos, red ni credenciales.
Solo materiales de la FDA y ejemplos sintéticos. Astra revisa en lectura.

## Verificación (comandos de validación + criterios de aceptación medibles)

WP031_CONTRACT_BASE es el commit que solo incorpora el contrato. Contrastar
también el diff completo desde la base original. Fijar aceptación y casos
etiquetados antes de implementar. Catálogo de 784d1f20b584b459011b81a1e8773119bea7b9ce,
riesgo alto, áreas costes y consumo con diagnóstico por reutilización de Git.

```bash
git diff --check 784d1f20b584b459011b81a1e8773119bea7b9ce
bash tests/governance/check-active.sh
python3 evidence/WP-000/checks/check-manual.py
python3 -I -B -m unittest discover -s tests/duplicaciones -v
python3 -I -B tests/duplicaciones/medir.py
python3 -I -B scripts/duplicaciones.py WP-031 ce68a6ad95a55029e0ac751e8a68abd5c8f9d0f0 43ef163ec12059ad4a7f3e2768281e20b6e30b96 scripts
python3 -I -B scripts/duplicaciones.py WP-031 784d1f20b584b459011b81a1e8773119bea7b9ce HEAD scripts
python3 -I -B -m unittest discover -s tests/reutilizacion -v
python3 -I -B -m unittest discover -s tests/descubrimiento -v
python3 -I -B scripts/regresiones.py WP-031 ejecutar --areas costes consumo --riesgo alto
python3 scripts/check_scope.py WP-031 "${WP031_CONTRACT_BASE:?}...HEAD"
```

- [ ] A. Detectar copias sintácticas y variantes con renombrado de función, parámetros y locales. Incluir métodos, funciones asíncronas y copias entre dos altas. Conservar operadores, literales, atributos y nombres externos.
- [ ] B. Comparar solo raíces autorizadas en dos commits y emitir avisos de aumento, con ambas ubicaciones, tipo, revisiones, recuentos, orden determinista y omisiones. Probar modificaciones, traslados, borrados y duplicación previa estable.
- [ ] C. Medir aciertos, falsas alarmas y omisiones sobre casos previos etiquetados con similitudes legítimas. Reproducir la comparación de longitudes en objeto de diagnóstico y regresiones entre PR 92 y 93 y analizar esta entrega. Avisos sin veto.
- [ ] D. Rechazar identidades, revisiones, rutas, enlaces, tamaños, inventarios truncados y sintaxis inválida sin eco ni resultados parciales. Probar aislamiento y ausencia de ejecución de fuentes.
- [ ] E. Verificar reutilización, descubrimiento y 50 regresiones, reposo, alcance, coste y revisión independiente. Integrar la comprobación por candidata y corrección en plantilla, manual y ruta.

## Evidencias exigidas (qué debe aparecer en evidence/WP-XXX/)

Preparación, referencia del contrato, comandos con salidas y códigos, ejemplo,
evaluación A a E, límites, cost.md, revisión y ciclos si aplican.

## Condiciones de parada específicas

Aplican las generales y DEC-010. Parar ante gasto, cambio de alcance o ADR,
acceso necesario a producto, vulnerabilidad o tercera corrección.

## Migración / rollback

Sin migración. Revertir por PR de fusión humana conservando el historial.
