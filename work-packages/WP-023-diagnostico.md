# WP-023 — Diagnóstico de una entrega en solo lectura

estado: in_progress
prioridad: P0
agente_responsable: Codex por delegación puntual del operador
agente_revisor: GPT-6.3 Astra high, contexto nuevo, solo lectura y lente de seguridad
requisitos: punto 2 del paréntesis y autorización del operador del 19-12-2026
adr: ADR-001 y ADR-002 sin cambios, DEC-010 y DEC-018 con excepción de prioridad
presupuesto_max_eur: 0
max_ciclos_correccion: 2
base_git: cf70bddd206f8297a3051d08545c009ea2ee7adb

## Objetivo y contexto

Una sesión nueva identifica el contrato, último intento, pruebas, PR, integración,
aceptación y siguiente decisión sin cambiar el estado. WP-022 sigue in_review en
la revisión que integró la PR 90. El operador exceptúa la alternancia con producto
durante el paréntesis y pospone su reanudación hasta terminarlo. El 19-12-2026
autorizó WP-023 completo desde reposo, con Codex, controles locales, revisión
Astra independiente, hasta dos correcciones y publicación de rama y PR para
fusión humana. Aceptó cuota desconocida de la sesión y cero gasto adicional.
Esto permite verificación técnica y PR de esta instancia, sin cierre económico.

## Alcance (incluido / fuera de alcance)

Incluye diagnóstico local para un WP explícito, contraste opcional de metadatos
GitHub ya adquiridos, pruebas, manual, hoja de ruta y evidencias. Coordinación
prefiere objetos Git a una ficha mantenida a mano que podría quedar obsoleta.
Se descarta un servicio con credenciales por coste y alcance. Verificarlo sobre
una fusión real y casos adversos antes de plantear nuevos formatos.
Quedan fuera producto, cambios en expedientes anteriores, activación, proveedores,
servicios, automatización de decisiones, cierre, fusión y puntos 3 a 6.

## Archivos permitidos

- work-packages/WP-023-diagnostico.md
- docs/03-hoja-de-ruta.md
- docs/manual/MANUAL.md
- docs/manual/09-piloto-supervisado.md
- docs/manual/11-diagnostico.md
- scripts/diagnostico.py
- tests/diagnostico/test_diagnostico.py
- evidence/WP-023/**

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

Python 3.11 estándar, Git local de confianza. Una revisión inmutable, WP y
repositorio explícitos. Informe JSON en stdout, 0 si se pudo informar, 2 ante
entrada inválida y 3 con avisos en modo estricto. Sin red, escritura, ejecución
de comandos del contrato ni inferencia de aceptación por fusión o pruebas verdes.
Los metadatos suministrados por entrada estándar son observaciones, no permisos.

## Entorno autorizado (herramientas, comandos, red, secretos)

Coordinación usa Git y lectura de GitHub, rama y PR de este WP. Pruebas del código
nuevo en aislamiento macOS sin red ni escritura de archivos, sin secretos, con
datos sintéticos y metadatos públicos de PR 90. Sin invocar modelos de pago.

## Verificación (comandos de validación + criterios de aceptación medibles)

WP023_CONTRACT_BASE es el commit que solo añade este contrato. Contrastar además
el diff completo con la base original. Fijar pruebas antes de implementar.

```bash
git diff --check cf70bddd206f8297a3051d08545c009ea2ee7adb
bash tests/governance/check-active.sh
python3 evidence/WP-000/checks/check-manual.py
python3 -I -B -m unittest discover -s tests/diagnostico -v
python3 -I -B scripts/diagnostico.py WP-022 --repo FDA-Template/fda-template --revision cf70bddd206f8297a3051d08545c009ea2ee7adb --pr < evidence/WP-023/pr-90.json
python3 scripts/check_scope.py WP-023 "${WP023_CONTRACT_BASE:?}...HEAD"
```

- [ ] A. WP-022 real muestra contrato, base, reposo, C1, seis salidas, PR 90 integrada y aceptación desconocida. Señala la divergencia y decisión sin modificar archivos.
- [ ] B. Probar PR abierta, cerrada sin fusión, fusión ajena a la revisión, aceptación vinculada y obsoleta, ausencia de datos y estados incompatibles.
- [ ] C. Probar fallo y truncamiento de pruebas, ciclo más nuevo abierto sin heredar éxito y separación de revisión probada y HEAD de PR.
- [ ] D. Rechazar WP inválido, PR ajena, formato ambiguo y enlaces simbólicos en entradas leídas. Comprobar modo estricto, ausencia de escritura y de red.
- [ ] E. Ruta y manual mantienen el paréntesis hasta su término. Alcance, reposo y revisión independiente conformes antes de publicación.

## Evidencias exigidas (qué debe aparecer en evidence/WP-023/)

Contrato y referencia de aceptación, preparación y aislamiento, metadatos de
PR 90, salidas y códigos, criterios, dictamen, ciclos si aplican y cost.md.

## Condiciones de parada específicas

Las generales y DEC-010. Parar ante necesidad de escribir en producto, ampliar
autoridad, incurrir en gasto nuevo, cambiar ADR o comenzar un tercer ciclo.

## Migración / rollback

Sin migración. Revertir por PR humana conservando el historial.
