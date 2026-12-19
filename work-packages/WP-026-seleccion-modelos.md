# WP-026 — Selección de modelos por fase y presupuesto en ensayo aislado

estado: in_progress
prioridad: P0
agente_responsable: Codex por delegación puntual del operador
agente_revisor: GPT-6.3 Astra high, contexto nuevo, solo lectura y lente de seguridad
requisitos: punto 5 del paréntesis y autorización del operador del 19-12-2026
adr: ADR-001 y ADR-002 sin cambios, DEC-001, DEC-004, DEC-010 y DEC-018
presupuesto_max_eur: 0
max_ciclos_correccion: 2
base_git: 43ef163ec12059ad4a7f3e2768281e20b6e30b96

## Objetivo y contexto

Para cada fase, el perfil elegido dirige la llamada a un proveedor simulado
con límite previo y permisos acotados. El informe muestra a qué modelo se
dirigió, qué devolvió el simulador, el coste acumulado y el motivo de parada.
Cambiar de perfil es reversible y no permite degradar las revisiones fijadas.

El operador confirmó la fusión de PR 93 y autorizó WP-026 completo desde
reposo el 19-12-2026, con autoría Codex, preparación, rama, ensayo, pruebas,
manual, ruta, evidencias, Astra independiente en lectura, hasta dos correcciones
y publicación de PR para fusión humana. Aceptó cuota desconocida de sesión y
0 EUR adicionales para verificación técnica y PR de esta instancia, sin cierre
económico. Mantener la pausa de producto.

## Alcance (incluido / fuera de alcance)

Coordinación elige un simulador local que reutiliza los perfiles y el cálculo de
WP-022 y contrasta el recibo con los tokens y la tarifa ficticia de cada llamada.
Un cálculo retrospectivo no prueba qué petición se enviaría ni cuándo se
detendría. El ejecutor real exigiría otra decisión. Riesgo alto por entrada,
presupuesto y permisos. Revisar fallos de atribución y de reserva.

Incluye siete fases en orden, selección explícita o predeterminada, límites
por fase y global, saldo protegido para revisiones pendientes y margen adicional
de corrección, recibos sintéticos, controles de parada y regresiones. Fuera
quedan orquestación real, reintentos automáticos, tarifas reales, red del ensayo,
credenciales, historial privado, cambios de permisos, controles obligatorios
nuevos, productos, agentes, CI y punto 6.

## Archivos permitidos

- work-packages/WP-026-seleccion-modelos.md
- docs/03-hoja-de-ruta.md
- docs/manual/MANUAL.md
- docs/manual/09-piloto-supervisado.md
- docs/manual/10-coste-por-fase.md
- docs/manual/14-seleccion-modelos.md
- docs/manual/ejemplos/seleccion-modelos.json
- scripts/seleccion_modelos.py
- tests/seleccion/test_seleccion_modelos.py
- evidence/WP-026/**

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
- tests/finops/**
- tests/diagnostico/**
- tests/regresiones/**

## Contratos técnicos (interfaces, schemas, eventos, invariantes)

CLI Python 3.11 sin dependencias, WP explícito y perfil opcional, JSON cerrado
por stdin. Informe JSON inequívocamente simulado. Salida 0 para ensayo completo,
1 para parada, 2 para entrada inválida. Nunca seleccionar un sustituto implícito
ni usar observaciones ausentes como cero. La identidad del revisor se fija fuera
de los perfiles. Solo implementación puede pedir edición simulada. Ninguna fase
otorga herramientas o permisos reales. No se modifica la configuración.

## Entorno autorizado (herramientas, comandos, red, secretos)

Coordinación usa Git y lectura de GitHub, rama y PR de WP-026. Código y pruebas
en aislamiento de macOS sin escritura de archivos, sin red ni secretos.
Clon limpio, ejemplos públicos de las pruebas originales y datos sintéticos.
Ninguna llamada a modelos de pago. Solo revisión delegada autorizada.

## Verificación (comandos de validación + criterios de aceptación medibles)

WP026_CONTRACT_BASE es el commit que solo incorpora el contrato. Contrastar
también el diff completo con la base original. Fijar aceptación antes de
implementar. Catálogo de 43ef163ec12059ad4a7f3e2768281e20b6e30b96, riesgo alto por
el efecto de una omisión en el gasto. Áreas costes y consumo. La biblioteca
amplía a COS-01 a COS-12, DIA-01 a DIA-19 y USO-01 a USO-19.

```bash
git diff --check 43ef163ec12059ad4a7f3e2768281e20b6e30b96
bash tests/governance/check-active.sh
python3 evidence/WP-000/checks/check-manual.py
python3 -I -B -m unittest discover -s tests/seleccion -v
python3 -I -B scripts/seleccion_modelos.py WP-900 --perfil equilibrado < docs/manual/ejemplos/seleccion-modelos.json
python3 -I -B scripts/regresiones.py WP-026 ejecutar --areas costes consumo --riesgo alto
python3 scripts/check_scope.py WP-026 "${WP026_CONTRACT_BASE:?}...HEAD"
```

- [ ] A. Verificar las peticiones efectivas de siete fases, tres perfiles y vuelta al inicial, permisos invariantes y rechazo de rebajar cualquiera de las revisiones.
- [ ] B. Probar saldo exacto y exceso mínimo, límite antes de cada envío, revisión actual contada una vez, reserva de revisiones futuras y corrección intacta. Probar falta de proveedor o cambio sin sustitución.
- [ ] C. Conciliar recibo, modelo, permiso, tokens y coste por fase, capa y modelo. Conservar gasto de fallos. Parar ante ausencia, discrepancia o exceso sin enviar la siguiente petición.
- [ ] D. Rechazar WP ajeno, perfil desconocido, opciones y claves repetidas, tipos, importes, tamaños y permisos inválidos sin reproducir datos libres. Demostrar aislamiento.
- [ ] E. Verificar 50 regresiones sin omisiones, incluidos presupuesto, datos incompletos y conciliación. Alcance, reposo, manual, ruta, costes y revisión independiente conformes.

## Evidencias exigidas (qué debe aparecer en evidence/WP-XXX/)

Preparación y pruebas fijadas, comandos y salidas con códigos, demostración,
criterios, coste en cost.md, dictamen y ciclos si aplican. Separar consumo
de sesión desconocido y recibos del ensayo.

## Condiciones de parada específicas

Aplican las generales y DEC-010. Parar ante necesidad de gasto, cambios de
alcance o ADR, acceso a producto, proveedor real o una tercera corrección.

## Migración / rollback

Sin migración. Volver al perfil previo en otra simulación. Para retirar la
entrega, revertirla por PR humana conservando el historial.
