# WP-030 — Comprobación de reutilización durante la planificación

estado: in_progress
prioridad: P0
agente_responsable: Codex por delegación puntual del operador
agente_revisor: GPT-6.3 Astra high, contexto nuevo, solo lectura y lente de seguridad
requisitos: segundo paréntesis, punto 3 y autorización del operador del 19-12-2026
adr: ADR-001 y ADR-002 sin cambios, DEC-001, DEC-004, DEC-010 y DEC-018
presupuesto_max_eur: 0
max_ciclos_correccion: 2
base_git: 91f5027279715deec92bf848922e67f29815af8a

## Objetivo y contexto

Antes de programar, contrastar las funciones encontradas con el contrato
necesario y comprobar que la decisión de reutilizar, ampliar, extraer o crear
está justificada. Indicar diferencias, riesgos y evidencia pendiente. Mantener
las decisiones técnicas y de negocio bajo revisión humana.

Tras confirmar PR 97 integrada, el operador autorizó el 19-12-2026 WP-030
completo desde reposo con Codex, rama, comprobación local, ejemplos de media
y FDA real, pruebas, plantilla, manual, ruta, evidencias, Astra independiente
en lectura, hasta dos correcciones y PR para fusión humana. Acepta cuota de
sesión desconocida y cero EUR adicionales para verificación técnica y PR.
Sin cierre económico. Se mantiene la pausa de producto.

## Alcance (incluido / fuera de alcance)

Coordinación revisó el plan en 91f5027279715deec92bf848922e67f29815af8a. El descubrimiento
sobre scripts, tests/descubrimiento, tests/memoria y tests/regresiones localizó
recoger y buscar en descubrir.py, leer en memoria_errores.py y validar_catalogo
en regresiones.py. Reutilizar las tres primeras junto con los validadores de
WP-022. La cuarta sirve como caso real. Un segundo buscador duplicaría lógica.
Comparar valores declarados y anclar la decisión al descubrimiento repetido.
Revisar el diseño si los casos reales dejan fuera contratos importantes.

Memoria previa en la misma base. Tres avisos y uno omitido, recuperado al
acotar la consulta. Aplicar ERR-003 a argumentos y raíces, ERR-001 a duplicados
sobre un control válido, ERR-006 a no ejecutar fuentes y ERR-007 a comprobar
campos opcionales presentes. Riesgo alto por entrada de datos.

Incluye plan y verificación local de decisiones, límites, medios de prueba
y demostración. Excluye demostrar equivalencia automáticamente, ejecutar lo
descubierto, modificar productos o acceder a datos privados, modelos de pago,
cambios de agentes, ejecutor, permisos, CI o ACTIVE y los puntos 4 a 7.

## Archivos permitidos

- work-packages/WP-030-reutilizacion.md
- work-packages/_TEMPLATE.md
- docs/03-hoja-de-ruta.md
- docs/manual/MANUAL.md
- docs/manual/09-piloto-supervisado.md
- docs/manual/18-reutilizacion.md
- docs/manual/ejemplos/reutilizacion-media.json
- docs/manual/ejemplos/reutilizacion-fda.json
- scripts/reutilizacion.py
- tests/reutilizacion/test_reutilizacion.py
- evidence/WP-030/**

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

## Contratos técnicos (interfaces, schemas, eventos, invariantes)

CLI Python 3.11 sin dependencias, WP explícito, preparar o revisar y directorios
relativos permitidos por WP-029. Entrada JSON cerrada y acotada. Salida JSON
con razones y diferencias. Salida 0 para preparación o decisión coherente,
1 si el plan necesita revisión y 2 ante datos inválidos. Sin eco de textos
libres, código, ejecución de las fuentes ni almacenamiento de resultados.

## Entorno autorizado (herramientas, comandos, red, secretos)

Coordinación usa Git y lectura de GitHub, rama y PR del WP. Código candidato
en aislamiento de macOS sin escritura de archivos, red ni credenciales.
Solo materiales de la FDA y ejemplos sintéticos. Astra revisa en lectura.

## Verificación (comandos de validación + criterios de aceptación medibles)

WP030_CONTRACT_BASE es el commit que solo incorpora el contrato. Contrastar
también el diff completo desde la base original. Fijar aceptación antes de
implementar. Catálogo de 91f5027279715deec92bf848922e67f29815af8a, riesgo alto,
áreas costes y consumo con diagnóstico por reutilización de validadores.

```bash
git diff --check 91f5027279715deec92bf848922e67f29815af8a
bash tests/governance/check-active.sh
python3 evidence/WP-000/checks/check-manual.py
python3 -I -B -m unittest discover -s tests/reutilizacion -v
python3 -I -B scripts/reutilizacion.py WP-030 revisar tests/descubrimiento/ejemplo < docs/manual/ejemplos/reutilizacion-media.json
python3 -I -B scripts/reutilizacion.py WP-030 revisar scripts tests/regresiones < docs/manual/ejemplos/reutilizacion-fda.json
python3 -I -B -m unittest discover -s tests/descubrimiento -v
python3 -I -B -m unittest discover -s tests/memoria -v
python3 -I -B scripts/regresiones.py WP-030 ejecutar --areas costes consumo --riesgo alto
python3 scripts/check_scope.py WP-030 "${WP030_CONTRACT_BASE:?}...HEAD"
```

- [ ] A. Repetir el descubrimiento y vincular el plan al WP, consulta, requisitos, raíces, resultados y fuentes de las candidatas y sus referencias. Detectar cambios, omisiones, ambigüedad y candidatas sin evaluar.
- [ ] B. Probar las cuatro decisiones con justificación y pruebas previstas. Evitar crear si ya hay una opción compatible o si solo se aporta una búsqueda vacía. Proteger usos anteriores al ampliar y exigir dos consumidores distintos al extraer.
- [ ] C. Comparar entradas, salida, vacíos, redondeo, errores y efectos. Mostrar diferencias, incertidumbre y pruebas ausentes. Probar con la media y una función real de la FDA. Rechazar referencias ajenas.
- [ ] D. Rechazar identidades, claves, tipos, tamaños, opciones y rutas indebidas sin eco ni resultados parciales. Probar aislamiento, lectura y ausencia de ejecución de fuentes.
- [ ] E. Verificar descubrimiento, memoria, las 50 regresiones de WP-025, reposo, alcance, coste y revisión independiente. Integrar la comprobación en plantilla, manual y ruta.

## Evidencias exigidas (qué debe aparecer en evidence/WP-XXX/)

Preparación, referencia del contrato, comandos con salidas y códigos, ejemplo,
evaluación A a E, límites, cost.md, revisión y ciclos si aplican.

## Condiciones de parada específicas

Aplican las generales y DEC-010. Parar ante gasto, cambio de alcance o ADR,
acceso necesario a producto, vulnerabilidad o tercera corrección.

## Migración / rollback

Sin migración. Revertir por PR de fusión humana conservando el historial.
