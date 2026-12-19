# WP-033 — Transferencia de aprendizajes entre proyectos

estado: in_progress
prioridad: P0
agente_responsable: Codex por delegación puntual del operador
agente_revisor: GPT-6.3 Astra high, contexto nuevo, solo lectura y lente de seguridad
requisitos: segundo paréntesis, punto 6 y autorización del operador del 19-12-2026
adr: ADR-001 y ADR-002 sin cambios, DEC-001, DEC-004, DEC-010 y DEC-018
presupuesto_max_eur: 0
max_ciclos_correccion: 2
base_git: 92dc4b68eead31e560690868b61644601ea4ad59

## Objetivo y contexto

Probar que un segundo contexto puede reconocer y reproducir un aprendizaje
de la FDA sin recibir documentos del primero. El ensayo distingue la utilidad
técnica de la lección de la autorización y la PR de adopción en destino.

Tras integrar PR 100, el 19-12-2026 el operador autorizó WP-033 completo
desde reposo con Codex, dos contextos aislados, ejemplo sintético, procedencia,
autorización y PR en destino como requisitos, pruebas, plantilla, manual,
ruta, evidencias, Astra independiente en lectura con seguridad, hasta dos
correcciones, rama y PR de la FDA para fusión humana. Aceptó cuota de sesión
desconocida y 0 EUR adicionales para verificación técnica y PR. Sin cierre
económico. Esta aprobación no autoriza adoptar en un producto.

## Alcance (incluido / fuera de alcance)

Coordinación revisó el plan en la base indicada. Riesgo alto por las entradas
y la separación entre contextos. Partir de ERR-001 de WP-022, comprobar el
origen y construir un ejemplo genérico de una sola diferencia. El destino
ficticio contrasta el paquete con su referencia y compara dos lectores JSON.
Vincular la autorización y la PR simuladas con el destino, encargo, lección
y revisión. Ningún resultado acredita una autorización real.

La memoria recuperó ERR-001, ERR-003 y ERR-006. Aislar una sola clave
duplicada, rechazar argumentos repetidos y comprobar que el receptor no
carga pruebas o archivos del emisor. Sin omisiones en la consulta.

### Decisión de reutilización antes de programar

Descubrimiento sobre scripts, tests/memoria, tests/regresiones_auto y
tests/finops. Reutilizar validar_registro y leer de memoria_errores,
leer_fijado de regresiones_auto y el rechazo de claves de coste_fases.
Crear el intercambio acotado, coherente según WP-030. Copiar la ficha original
expondría detalles innecesarios. Una indicación textual sin contraste no
demostraría que se detecta el fallo. Reconsiderar el formato antes de ampliar
el catálogo. Conservar las interfaces originales y sus pruebas.

Fuera de alcance datos privados, productos, envíos, adopción o escritura
automática, PR fuera de la FDA, credenciales, agentes, ejecutor, ACTIVE,
CI, permisos, modelos de pago, métricas del punto 7 y autenticación remota.
El ensayo de destino es local y explícitamente simulado.

## Archivos permitidos

- work-packages/WP-033-transferencia.md
- work-packages/_TEMPLATE.md
- docs/03-hoja-de-ruta.md
- docs/manual/MANUAL.md
- docs/manual/09-piloto-supervisado.md
- docs/manual/16-memoria-errores.md
- docs/manual/21-transferencia.md
- docs/manual/ejemplos/transferencia.json
- scripts/transferencia.py
- tests/transferencia/test_transferencia.py
- tests/transferencia/dependencias.json
- evidence/WP-033/**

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

## Contratos técnicos (interfaces, schemas, eventos, invariantes)

CLI Python 3.11 sin dependencias, WP explícito. Origen solo emite un paquete
de contenido fijo y procedencia pública revisada. Destino lee por stdin un
JSON local acotado con paquete y contexto sintético. Salida 0 para paquete o
ensayo completo, 1 para impedimento de adopción o incompatibilidad, 2 para
datos o fuente inválidos sin eco, trazas ni informe parcial. Nunca adoptar.

## Entorno autorizado (herramientas, comandos, red, secretos)

Coordinación utiliza Git y GitHub para consultar, publicar rama y PR de FDA.
Candidata con entorno mínimo aislado en macOS, sin red ni escritura de
archivos ni credenciales. Demostración adicional con dos procesos y
permisos de lectura separados por contexto. Datos públicos FDA y ficticios.

## Verificación (comandos de validación + criterios de aceptación medibles)

WP033_CONTRACT_BASE es el commit exclusivo de contrato. Contrastar el diff
completo con la base original. Fijar aceptación y ejemplo antes de programar.
Biblioteca en 92dc4b68eead31e560690868b61644601ea4ad59, riesgo alto. Conservar
COS-01 a COS-12, DIA-01 a DIA-19, USO-01 a USO-19, los dos casos de
WP-029/C1 y el de WP-031/C1 por dependencias cubiertas. El mapa no conoce
transferencia ni memoria. Cubrirlas con sus propias suites. Verificar los
ejemplos con sus consumidores y los documentos con el control del manual.

```bash
git diff --check 92dc4b68eead31e560690868b61644601ea4ad59
bash tests/governance/check-active.sh
python3 evidence/WP-000/checks/check-manual.py
python3 -I -B -m unittest discover -s tests/transferencia -v
python3 -I -B scripts/transferencia.py WP-033 origen ERR-001
python3 -I -B scripts/transferencia.py WP-033 destino < docs/manual/ejemplos/transferencia.json
python3 -I -B scripts/duplicaciones.py WP-033 92dc4b68eead31e560690868b61644601ea4ad59 HEAD scripts tests/transferencia tests/memoria tests/regresiones_auto tests/finops
python3 -I -B -m unittest discover -s tests/memoria -v
python3 -I -B -m unittest discover -s tests/regresiones_auto -v
python3 -I -B scripts/regresiones_auto.py WP-033 ejecutar < tests/transferencia/dependencias.json
python3 scripts/check_scope.py WP-033 "${WP033_CONTRACT_BASE:?}...HEAD"
```

- [ ] A. Verificar origen vigente, revisión, hallazgo y prueba de ERR-001. Rechazar fuentes alteradas o ausentes. Emitir solo la referencia pública y el caso genérico previsto sin datos libres.
- [ ] B. Dos contextos aislados. Probar lectura cruzada denegada y entregar solo el paquete. El destino acepta el control y detecta la diferencia entre el lector permisivo y el estricto al repetir una única clave.
- [ ] C. Distinguir contrato incompatible, falta de autorización, falta de PR y referencias ajenas. Solo el ensayo compatible y completo satisface el contraste, siempre sin adopción efectiva.
- [ ] D. Rechazar paquetes manipulados, identidad, opciones, tipos, tamaños o claves ambiguos sin eco, acceso dirigido por datos ni ejecución del contenido. Verificar aislamiento y regresiones.
- [ ] E. Integrar plantilla, manual y ruta, contrastar duplicaciones, reposo, alcance, coste y revisión independiente antes de la PR.

## Evidencias exigidas (qué debe aparecer en evidence/WP-XXX/)

Preparación, base de contrato, salidas y códigos, demostración aislada,
criterios A a E, coste en cost.md, límites, revisión y ciclos si aplican.

## Condiciones de parada específicas

Aplican las generales y DEC-010. Parar ante gasto, cambio de alcance o ADR,
necesidad de acceso externo a producto, vulnerabilidad o tercera corrección.

## Migración / rollback

Sin migración. Revertir por PR de fusión humana conservando el historial.
