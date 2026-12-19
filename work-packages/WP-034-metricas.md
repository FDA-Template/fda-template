# WP-034 — Recurrencia, reutilización y ahorro por entrega

estado: in_progress
prioridad: P0
agente_responsable: Codex por delegación puntual del operador
agente_revisor: GPT-6.3 Astra high, contexto nuevo, solo lectura y lente de seguridad
requisitos: segundo paréntesis, punto 7 y autorización del operador del 19-12-2026
adr: ADR-001 y ADR-002 sin cambios, DEC-001, DEC-004, DEC-010 y DEC-018
presupuesto_max_eur: 0
max_ciclos_correccion: 2
base_git: 809beacd97b8abdbe1f078691637b0797db3cf7e

## Objetivo y contexto

Comparar entregas técnicas semejantes con una referencia anterior. Contar
causas de error que vuelven, oportunidades y reutilizaciones. Medir minutos
humanos, tokens y coste de IA por entrega aceptada cuando haya datos.
Separar la evidencia de una diferencia de la atribución de ahorro.

Tras integrar PR 101, el 19-12-2026 el operador autorizó WP-034 completo
desde reposo con Codex, casos reales de la FDA, ejemplos sintéticos para
datos ausentes, balance de los siete puntos, pruebas, plantilla, manual,
ruta, evidencias, Astra independiente en lectura con seguridad, hasta dos
correcciones, rama y PR para fusión humana. Aceptó cuota de sesión desconocida
y cero EUR adicionales para verificación técnica y PR. Sin cierre económico.
La vuelta a producto exige confirmación posterior.

## Alcance (incluido / fuera de alcance)

Coordinación fija en la base indicada dos grupos consecutivos de tres WP
de una herramienta CLI Python de la FDA con revisión de riesgo alto. Referencia
WP-028 a WP-030 y observación WP-031 a WP-033. Corte de hallazgos de revisión
técnica por WP, con los siete antecedentes de memoria iniciales. Contar las
causas distintas por WP y la reaparición de una causa anterior. Contrastar
dos oportunidades técnicas acotadas, validación de precondiciones y lectura
limitada de JSON cuando ya existía una función compatible. Separar consumo
medido, estimado y desconocido, integración y aceptación de uso. Contraste
descriptivo con limitaciones. Comprobar resultados con una segunda serie
totalmente ficticia. Riesgo alto por entrada de datos e interpretación de costes.

Memoria previa en la base, ERR-003, ERR-001 y ERR-007. Rechazar identidad
ambigua, duplicar una sola clave sobre un ejemplo válido y probar valores
opcionales inválidos aunque otras medidas sean desconocidas.

### Decisión de reutilización antes de programar

Búsqueda en scripts, tests/memoria, tests/reutilizacion y tests/finops.
Reutilizar leer de memoria_errores, importe y validadores de coste_fases.
WP-030 considera coherente crear la comparación de grupos. Los cálculos
existentes por fase no cuentan causas ni oportunidades, y contar menciones
en documentos confundiría avisos con defectos. Mantener intactos sus
consumidores. Volver a evaluar la carga manual al disponer de más entregas.

Fuera de alcance telemetría privada, productos, retorno a desarrollo, cambios
de agentes, ejecutor, ACTIVE, permisos, CI, hooks, modelos de pago, cierre
contable, extrapolación a producción y afirmaciones causales de ahorro.

## Archivos permitidos

- work-packages/WP-034-metricas.md
- work-packages/_TEMPLATE.md
- docs/03-hoja-de-ruta.md
- docs/manual/MANUAL.md
- docs/manual/09-piloto-supervisado.md
- docs/manual/06-costes-y-metricas.md
- docs/manual/16-memoria-errores.md
- docs/manual/22-metricas.md
- docs/manual/ejemplos/metricas.json
- scripts/metricas.py
- tests/metricas/test_metricas.py
- tests/metricas/dependencias.json
- evidence/WP-034/**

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
- scripts/regresiones.py
- scripts/regresiones_auto.py
- tests/regresiones_auto/**
- memoria/**
- scripts/transferencia.py
- tests/transferencia/**

## Contratos técnicos (interfaces, schemas, eventos, invariantes)

CLI local Python 3.11 sin dependencias, WP explícito y JSON UTF-8 acotado
por stdin. Referencia y grupo posterior en orden de WP del mismo repositorio.
Solo cantidades no negativas y USD decimales. Salida JSON con cobertura,
indicadores, diferencias firmadas y límites. 0 para informe válido incluso
con lagunas identificadas, 2 para datos inválidos sin eco ni salida parcial.

## Entorno autorizado (herramientas, comandos, red, secretos)

Coordinación usa Git y GitHub para consultar, publicar rama y PR de la FDA.
Candidata en copia aislada de macOS sin escritura de archivos, red ni
credenciales. Solo fuentes públicas de la FDA y ejemplos inventados.

## Verificación (comandos de validación + criterios de aceptación medibles)

WP034_CONTRACT_BASE es el commit exclusivo de contrato. Contrastar el diff
completo con la base original. Fijar aceptación y series antes de programar.
Biblioteca en 809beacd97b8abdbe1f078691637b0797db3cf7e, riesgo alto por entrada
y uso de costes. COS-01 a COS-12, DIA-01 a DIA-19, USO-01 a USO-19, dos
métodos de WP-029/C1 y uno de WP-031/C1. El mapa no conoce métricas ni
memoria. Cubrirlas con sus propias suites. Verificar ejemplos y documentos.

```bash
git diff --check 809beacd97b8abdbe1f078691637b0797db3cf7e
bash tests/governance/check-active.sh
python3 evidence/WP-000/checks/check-manual.py
python3 -I -B -m unittest discover -s tests/metricas -v
python3 -I -B scripts/metricas.py WP-034 < evidence/WP-034/entregas.json
python3 -I -B scripts/metricas.py WP-034 < docs/manual/ejemplos/metricas.json
python3 -I -B scripts/duplicaciones.py WP-034 809beacd97b8abdbe1f078691637b0797db3cf7e HEAD scripts tests/metricas tests/memoria tests/finops tests/reutilizacion
python3 -I -B -m unittest discover -s tests/memoria -v
python3 -I -B scripts/regresiones_auto.py WP-034 ejecutar < tests/metricas/dependencias.json
python3 scripts/check_scope.py WP-034 "${WP034_CONTRACT_BASE:?}...HEAD"
```

- [ ] A. Dos grupos de tres WP reales, con referencias a contratos, cierre, hallazgos, usos de código y coste. Distinguir avisos, causas recurrentes, ciclos, oportunidades y reutilizaciones. Indicar cobertura y tasas sin dividir por cero.
- [ ] B. Comparar por entrega aceptada minutos humanos, tokens y USD con datos completos. Incluir coste de revertidas, distinguir aumento, reducción, empate y base cero. Bloquear diferencias sin comparabilidad o sin aceptación acreditada.
- [ ] C. Distinguir simulación, estimación, desconocido y cero. Mostrar cobertura por medida, sin atribución causal ni ahorro inventado. Probar datos parciales y causas que vuelven entre grupos.
- [ ] D. Rechazar duplicados, orden ambiguo, mezcla de procedencias, importes y tipos inválidos y exceso de tamaño sin eco. Comprobar aislamiento, memoria, las 53 regresiones y duplicaciones.
- [ ] E. Integrar plantilla, manual y balance de los siete puntos. Dejar explícita la decisión de retorno pendiente. Comprobar reposo, coste, alcance y revisión independiente antes de la PR.

## Evidencias exigidas (qué debe aparecer en evidence/WP-XXX/)

Preparación, base de contrato, serie real trazable, salidas y códigos,
criterios A a E, coste en cost.md, límites, revisión y ciclos si aplican.

## Condiciones de parada específicas

Aplican las generales y DEC-010. Parar ante gasto, cambio de alcance o ADR,
necesidad de acceso externo a producto, vulnerabilidad o tercera corrección.

## Migración / rollback

Sin migración. Revertir por PR de fusión humana conservando el historial.
