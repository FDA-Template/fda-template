# WP-038 — Ciclo supervisado y aprendizaje comprobable

estado: in_review
prioridad: P0
base_git: 5518b5b31f1631c53d73f91d07293b5a52bc92f1
agente_responsable: GPT-6.2 Astra, autoría separada de planificación y QA
agente_revisor: GPT-6.3 Astra high en lectura y seguridad
requisitos: decisión local del operador del 21 de diciembre de 2026
adr: ADR-001 I1 a I4, DEC-010 y DEC-018 con la instancia de evidence/WP-038/instancia.md
presupuesto_max_eur: 0
max_ciclos_correccion: 2

## Objetivo y contexto

Dos encargos sintéticos reproducibles deben demostrar que una prevención identificada al corregir el primero llega al plan y a las pruebas del segundo, con bloqueo de evidencias incompletas. Riesgo alto por falsa atribución de autoridad. Coordinación mantiene el control del repositorio y las pruebas de aceptación. P0 aprobó el enfoque sujeto a congelar las pruebas. Usar material público o ficticio.

### Decisión de reutilización antes de programar

En scripts y tests, 38 archivos inspeccionados. Reutilizar la consulta de memoria, selección de regresiones, captura de uso, diagnóstico y control de alcance existentes. ERR-001 de WP-022 exige una sola diferencia entre control y variante. El incorporador de scripts/regresiones_auto.py valida dos fuentes históricas cerradas. No generalizarlo a contenido arbitrario ni ejecutar órdenes recibidas. Un comprobador de recibos locales cubre la diferencia. Evitar otro ejecutor de agentes y evitar aceptar una mera declaración del autor.

## Alcance (incluido / fuera de alcance)

A y B son ejercicios encadenados de este contrato. A debe rechazar en todo nivel las claves repetidas en un objeto JSON de enteros. B debe rechazar la misma ambigüedad en una configuración anidada con un campo booleano. En ambos, aceptar el control y rechazar la variante duplicada aun si el valor coincide. Conservar evidencia antes y después. Fijar después de A una lección de prueba concreta y consultarla antes de B. El antecedente ya conocido no cuenta como hallazgo nuevo. Conservar oráculos externos y separar reproducción, propuesta, admisión local y transferencia. La propuesta de mejora carece de autoridad para modificar las normas.

## Archivos permitidos

- work-packages/WP-038-ciclo-supervisado.md
- evidence/WP-038/**
- scripts/ciclo_supervisado.py
- tests/ciclo_supervisado/test_ciclo.py
- tests/ciclo_supervisado/ejercicio_a.py
- tests/ciclo_supervisado/ejercicio_b.py
- docs/manual/23-ciclo-supervisado.md
- docs/manual/MANUAL.md
- docs/manual/09-piloto-supervisado.md
- docs/03-hoja-de-ruta.md
- specs/adr/ADR-003-perfil-astra-local.md

## Archivos prohibidos

- work-packages/ACTIVE
- .github/**
- .claude/**
- .codex/**
- .agents/**
- CLAUDE.md
- CODEOWNERS
- AGENTS.md
- memoria/**
- specs/decisions/**

## Contratos técnicos

Cada ejercicio expone validar(texto) que devuelve exactamente bool y solo acepta la estructura convenida. A admite un objeto no vacío de claves no vacías cuyos valores sean enteros o más objetos de la misma forma. B admite exactamente {"opciones":{"activo":true}} con un booleano de cualquier valor. Rechazar JSON inválido, valores de otros tipos, duplicados y claves equivalentes tras desescape. Sin efectos externos. La candidata técnica incluye una guía consumible por las cinco funciones de la FDA y la propuesta de perfil temporal. El verificador local recibe el WP y dos ficheros, una expectativa de confianza congelada por coordinación y una observación sin autoridad propia. El esquema consta al final.

## Entorno autorizado

Solo Python 3.11 estándar, Git local y bash. Pruebas sobre material sintético sin acceso a red, credenciales ni datos de usuario. Sin modificaciones de configuración de runtime. Política, autorizaciones, oráculo y registro de uso quedan fuera del alcance del autor. Solo el modelo contratado recibe la tarea aislada. El cliente de modelos queda separado del código probado.

## Verificación

```bash
bash tests/governance/check-active.sh
python3 -IB evidence/WP-000/checks/check-manual.py
python3 -IB -m unittest discover -s tests/ciclo_supervisado -v
python3 -IB scripts/ciclo_supervisado.py WP-038 evidence/WP-038/expectativa.json evidence/WP-038/observacion.json "${HUELLA_CUSTODIA:?}"
python3 -IB scripts/regresiones_auto.py WP-038 ejecutar < evidence/WP-038/impacto.json
python3 -IB scripts/duplicaciones.py WP-038 5518b5b31f1631c53d73f91d07293b5a52bc92f1 HEAD scripts tests/ciclo_supervisado
python3 scripts/check_scope.py WP-038 "${CONTRACT_BASE:?}...HEAD"
```

La puerta de lectura comprueba WP, candidatas y recibos, separación de contextos y perfiles, aprendizaje previo a B, ejecución real y rechazo de sustituciones. La puerta nunca concede permiso de publicación ni fusión. Añadir casos negativos de una sola diferencia y repetir las 53 regresiones de dependencias. Controlar las rutas nuevas con pruebas propias.

## Evidencias exigidas

Conservar la decisión, contrato fijado, fuentes de autoridad, resultados, registro de fase y coste, demostración A y B con huellas y revisiones independientes, inventario de aprendizaje y dictamen. Inventario previo P0 plan, QA0 diseño de aceptación, A0-A autoría, QA-A prueba, P-B plan con lección, A0-B autoría, QA-B prueba, A0 autoría del verificador, QA0-final comprobación, R0 revisión independiente. Toda corrección requiere apertura versionada. Cupo no medido sin atribución económica. Ningún resultado acredita integración.

## Condiciones de parada específicas

Aplicar la decisión de instancia y el manual 05. No extender el encargo en caso de datos privados, falta de cobertura, pérdida del oráculo o discrepancia de revisión.

## Migración / rollback

Descartar la rama provisional y mantener la base sin activar cambios. Conservar expediente y no trasladar una regla propuesta a otro equipo.

## Esquema cerrado y autoridad

El comprobador de evidencia sirve en un WP cualquiera. Entrada por dos archivos JSON regulares de hasta 128 KiB cada uno, sin enlaces ni claves duplicadas. El primer archivo lo custodia coordinación fuera del autor. El segundo es la relación observada. Ambos respetan el mismo esquema, la misma identidad y los mismos valores. Comparar estructuras tipadas. Añadir a la orden el argumento obligatorio final de huella SHA-256 hexadecimal minúscula del primer archivo, suministrada por el custodio desde fuera de la candidata. El lector no concede autoridad a quien controla los dos archivos y la huella. No interpreta rutas, módulos u órdenes del contenido.

Raíz exacta con version (entero 1), wp (WP y tres cifras ASCII), encargos (lista de una o dos fichas, orden de entrega). Cada ficha contiene exclusivamente id (A y, si la hay, B), candidata (SHA-256 del artefacto), oraculo (SHA-256 de los casos), prueba (SHA-256 del recibo de QA), fases (lista de cuatro objetos en orden plan, autor, qa, revision), antes (entero de fallos positivos), total (entero positivo hasta 10000), correctas (entero igual al total), leccion (SHA-256 de lección del primero que debe conservar el segundo), procede (null para A, para B la candidata de A). Los hash son hexadecimales minúsculos de 64 caracteres. No repetir candidata, oráculo ni prueba entre encargos. Cada fase contiene exactamente rol, modelo, contexto (SHA-256 único entre todos los contextos) y resultado (literal conforme). Los tres primeros perfiles son gpt-6.2-astra y el último gpt-6.3-astra. No se admiten campos extra, falseados ni valores con tipos ambiguos. Conservar soporte de un encargo para futuras entregas unitarias. La aceptación de WP-038 exige dos. Cero solo ante conciliación, uno para discrepancia y dos para uso o datos inválidos. Sin trazas ni datos recibidos en errores. No comprobar identidades a partir de declaraciones sin contraste con los recibos de coordinación.

Usar los recibos de revisión de cada ejercicio antes de la revisión del comprobador. Identificadores adicionales previstos P-A, R-A y R-B. La entrega de la mejora de proceso se revisa aparte. Los casos de QA se fijan en oraculo.json y el ejemplo de impacto declara el control de dependencias de regresiones. No se atribuirá al mapa cobertura propia de rutas nuevas. Mantener el doble control con las pruebas propias. El material de los dos ejercicios es sintético. No hay integración automática ni adopción de política.
