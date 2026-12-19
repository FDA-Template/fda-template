# WP-027 — Aprendizaje mediante comparación ciega de instrucciones

estado: in_progress
prioridad: P0
agente_responsable: Codex por delegación puntual del operador
agente_revisor: GPT-6.3 Astra high, contexto nuevo, solo lectura y lente de seguridad
requisitos: punto 6 del paréntesis y autorización del operador del 19-12-2026
adr: ADR-001 y ADR-002 sin cambios, DEC-001, DEC-004, DEC-010 y DEC-018
presupuesto_max_eur: 0
max_ciclos_correccion: 2
base_git: a9449c1004f9cfd5af650817e7669cb2ac25c63f

## Objetivo y contexto

Decidir con evidencia si conviene proponer una instrucción especializada de
revisión de costes. La comparación conserva cada caso y su control, oculta la
variante al evaluar y evita atribuir ahorro a datos ausentes. Registrar resultado,
límites y próximo paso de los seis puntos antes de volver a producto.

Tras confirmar la fusión de PR 94 el 19-12-2026, el operador autorizó WP-027
completo desde reposo con Codex, rama, cuatro pases breves de Sol en contextos
nuevos, evaluación ciega en lectura, pruebas, manual, balance del paréntesis,
revisión independiente de Astra, hasta dos correcciones y publicación de PR
para fusión humana. Acepta cuota desconocida de sesión y cero EUR adicionales
para verificación técnica y PR de esta instancia. Sin cierre económico.

## Alcance (incluido / fuera de alcance)

Coordinación elige una comparación apareada con respuestas binarias y clave
fijada de antemano. Se inspira en la reserva y los costes incompletos de
WP-022 a WP-026. Comparar impresiones sin casos comunes no permite localizar
errores. Riesgo alto por entrada de datos y una recomendación equivocada.
La revisión de la PR es distinta de la corrección ciega del ejercicio.

Incluye protocolo previo, piloto con casos ficticios, herramienta local para
preparar y contrastar el dictamen ciego, pruebas, evidencia, manual y balance
de la ruta. Se excluyen llamadas a API de pago, automatizaciones, modificación
de agentes, instrucciones operativas, ejecutor, permisos, CI y productos.
No activar ni adoptar una instrucción en esta PR. Continuar en pausa hasta
fusión y confirmación del operador.

## Archivos permitidos

- work-packages/WP-027-aprendizaje.md
- docs/03-hoja-de-ruta.md
- docs/manual/MANUAL.md
- docs/manual/09-piloto-supervisado.md
- docs/manual/15-aprendizaje.md
- scripts/aprendizaje.py
- tests/aprendizaje/test_aprendizaje.py
- evidence/WP-027/**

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
- scripts/captura_uso.py
- scripts/regresiones.py
- scripts/seleccion_modelos.py
- tests/finops/**
- tests/diagnostico/**
- tests/regresiones/**
- tests/seleccion/**

## Contratos técnicos (interfaces, schemas, eventos, invariantes)

CLI Python 3.11 sin dependencias, WP explícito, JSON acotado y cerrado por
stdin, salida JSON. cegar solo ofrece códigos opacos, claves y respuestas
binarias. evaluar contrasta el dictamen con el oráculo, atribuye resultados
y distingue retirar, conservar referencia, datos insuficientes o proponer
otra PR. Salida 0 para evaluación válida, incluso negativa, 2 para datos
inválidos o dictamen incompatible. No ejecutar órdenes desde la entrada.

## Entorno autorizado (herramientas, comandos, red, secretos)

Coordinación usa Git y lectura de GitHub, rama y PR del WP. Código en aislamiento
de macOS sin escritura de archivos, sin red ni credenciales. Clon limpio y
ejemplos públicos. Pases gpt-6.2-sol medium sin herramientas ni historial,
mismo límite de respuesta. Una evaluación ciega en contexto nuevo sin
herramientas, antes de revelar el mapa. Revisión técnica de la entrega por
Astra en lectura. Sin terceros ni proveedores de pago adicionales.

## Verificación (comandos de validación + criterios de aceptación medibles)

WP027_CONTRACT_BASE es el commit que solo incorpora el contrato. Contrastar
también el diff completo con la base original. Fijar aceptación y protocolo
antes de implementar o medir. Catálogo de a9449c1004f9cfd5af650817e7669cb2ac25c63f,
riesgo alto por una posible decisión de coste errónea. Áreas costes y consumo,
ampliadas a COS-01 a COS-12, DIA-01 a DIA-19 y USO-01 a USO-19.

```bash
git diff --check a9449c1004f9cfd5af650817e7669cb2ac25c63f
bash tests/governance/check-active.sh
python3 evidence/WP-000/checks/check-manual.py
python3 -I -B -m unittest discover -s tests/aprendizaje -v
python3 -I -B scripts/aprendizaje.py WP-027 cegar < evidence/WP-027/ensayo.json
python3 -I -B scripts/aprendizaje.py WP-027 evaluar < evidence/WP-027/ensayo.json
python3 -I -B scripts/regresiones.py WP-027 ejecutar --areas costes consumo --riesgo alto
python3 scripts/check_scope.py WP-027 "${WP027_CONTRACT_BASE:?}...HEAD"
```

- [ ] A. Fijar instrucción, precedentes, dos lotes de seis casos con controles y clave comprobable, reglas y límites. Ejecutar cuatro pases, base y propuesta en el primer lote, orden inverso en el segundo, en contextos nuevos y sin reintentos.
- [ ] B. Ocultar identidad de variante, orden, instrucción y metadatos al evaluador. Conservar su dictamen por código, reproducirlo a partir de la clave y rechazar divergencias, duplicados y omisiones.
- [ ] C. Trazar detecciones, omisiones, falsas alarmas, ganancias y pérdidas por caso, tiempo y coste por variante. Probar mejora, empate, deterioro local pese a mejora global y métricas desconocidas. Ninguna adopción automática.
- [ ] D. Rechazar WP ajeno, orden incorrecto, modelo, esfuerzo o límites distintos, respuestas inválidas, tipos, importes, claves o tamaños indebidos sin reproducir texto libre. Probar aislamiento.
- [ ] E. Verificar 50 regresiones sin omisiones, alcance, reposo, coste, manual, revisión independiente y balance con límites y retorno humano a producto.

## Evidencias exigidas (qué debe aparecer en evidence/WP-XXX/)

Preparación, protocolo y clave fijados, pases, paquete ciego, dictamen, decisión
y límites, comandos y salidas con códigos, evaluación por criterio, cost.md,
revisión y ciclos si aplican. Conservar los resultados desfavorables.

## Condiciones de parada específicas

Aplican las generales y DEC-010. Parar ante gasto, cambio de alcance o ADR,
necesidad de repetir un pase, acceso a producto o una tercera corrección.

## Migración / rollback

Sin migración. Una instrucción fallida se retira de consideración sin borrar
el registro. Revertir la entrega mediante PR humana, conservando el historial.
