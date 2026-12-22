# WP-040 — Memoria preventiva de cumplimiento y cierre de WP-039

estado: in_progress
prioridad: P0
base_git: 956783deedb7b94871c7b9b54b167038c4f153de
rama: wp/WP-040-memoria-cumplimiento
agente_responsable: GPT-6.2 Astra en contextos distintos de planificación, autoría y QA
agente_revisor: GPT-6.3 Astra en lectura con revisión técnica y de seguridad
presupuesto_max_eur: 0
max_ciclos_correccion: 2

## Entrega

El operador aceptó WP-039, fusionado en la PR 107 de FDA-Template/fda-template. Registrar su cierre y hacer recuperables las dos correcciones públicas de C1 al planificar entregas futuras. Riesgo alto por la posibilidad de recomendar una regla sin respaldo o romper el emisor histórico de WP-033. El primer commit de WP-040 contiene únicamente este contrato y su instancia. Coordinación fija ese OID como base contractual y conserva los bytes y sus huellas fuera de la candidata. El contrato de WP-040 permanece congelado hasta la aceptación de Iván.

## Archivos permitidos

- work-packages/WP-040-memoria-cumplimiento.md
- evidence/WP-040/instancia.md
- evidence/WP-040/resultado.json
- work-packages/WP-039-cumplimiento.md
- evidence/WP-039/aceptacion.json
- evidence/WP-039/ciclos.md
- memoria/errores.json
- scripts/memoria_errores.py
- docs/manual/16-memoria-errores.md
- tests/memoria/test_cumplimiento.py
- scripts/transferencia.py

## Archivos prohibidos

- work-packages/ACTIVE
- work-packages/_TEMPLATE.md
- .github/**
- .claude/**
- .codex/**
- .agents/**
- .githooks/**
- CLAUDE.md
- AGENTS.md
- CODEOWNERS
- docs/CODEOWNERS
- specs/**
- fda.lock.json
- docs/PROCESO-FDA.md
- scripts/cumplimiento.py
- tests/cumplimiento/test_cumplimiento.py

## Cierre y alta

1. En el contrato WP-039, sustituir únicamente la línea `estado: in_progress` por `estado: done`. En su nueva ficha `aceptacion.json`, exigir exactamente este objeto JSON con claves únicas y tipos idénticos.

   ```json
   {"repo":"FDA-Template/fda-template","wp":"WP-039","pr":107,"merge":"956783deedb7b94871c7b9b54b167038c4f153de","decision":"aceptada"}
   ```

2. Documentar H1 y H2 en `evidence/WP-039/ciclos.md`. Citar `apertura-C1.json` y `resumen.json` de WP-039, la candidata inicial `18566779d4712d1635dfef0f5b9a0e5434de44fc` y la corregida `39c1ccc4b0c2ea6a960126af11b5df72de7a103e`. La revisión de C1 confirmó siete rechazos que antes recibían conformidad. Especificar los controles válidos, el defecto observado y sus pruebas por nombre. El registro histórico de WP-039 atribuye 14 métodos al oráculo final y cero pruebas al selector histórico para las cuatro rutas declaradas.
3. Añadir exactamente dos fichas vigentes de origen WP-039 y riesgo alto al registro versión 1. Mantener el orden y contenido íntegros de ERR-001 a ERR-007. La consulta debe devolver `evidence/WP-039/ciclos.md` y el método correspondiente en `tests/cumplimiento/test_cumplimiento.py`. Ampliar `ORIGENES` con esa ruta literal de prueba. Documentar en el manual 16 las dos consultas y cómo reproducir cada referencia.

| ID y señal de consulta | Defecto público que sustenta la admisión | Prevención verificable |
|---|---|---|
| ERR-008 · H1 · rutas de gobierno | Un contrato permisivo podía hacer aceptar cambios en `specs/adr/`, `specs/decisions/` y `work-packages/_TEMPLATE.md`. | Mantener el contrato permisivo y una entrega válida. Alterar una sola ruta protegida en cada variante. Exigir `CONFORME` (0) al control y `DENEGADO` (1) a las tres variantes. Referencia primaria `test_c1_gobierno_permitido_por_contrato`. |
| ERR-009 · H2 · permiso ejecutable | El control aceptaba ambos sentidos del cambio 100644/100755, un cambio exclusivo de modo del propio contrato y un archivo nuevo con modo 100755. | Examinar los modos Git en los dos rangos, aun con blobs idénticos. Exigir conservación del modo en una ruta existente y 100644 en una ruta nueva. Conservar controles con modo original. Referencia primaria `test_c1_transiciones_de_permiso` y caso complementario `test_c1_ejecutable_nuevo`. |

## Memoria y reutilización previas

La consulta preventiva recuperó ERR-002 por «ciclos de corrección» y ERR-001 por «clave duplicada», con cero omisiones. Registrar el último intento abierto y exigir su propia revalidación. Partir de datos válidos y cambiar una sola condición por negativo, incluida una clave repetida con el mismo valor. Conservar las salidas favorables y desfavorables.

La búsqueda «Validar registro» en `scripts` y `tests/memoria` inspeccionó 20 archivos de la base y señaló una candidata, `scripts/memoria_errores.py:56`. Huella del plan de reutilización `227855c52caa5ef3116013fb1ef884554f50bafac6ce205a78b303e1f919ff25`, sin candidatas omitidas. El contraste posterior indicó `falta_prueba_base`: la búsqueda estática no identificó pruebas de la función. La inspección manual confirmó cobertura indirecta en `tests/memoria/test_memoria_errores.py` (recuperación y trazabilidad) y `tests/transferencia/test_transferencia.py` (paquete reproducible e integridad de sus tres fuentes). La fuente muestra que `validar_registro` valida referencias locales y **devuelve la lista de casos**. La consumen la consulta y `scripts/transferencia.py:39`. Corregir la hipótesis «sin retorno» del descubrimiento conservando el retorno efectivo y los rechazos existentes. Reutilizar el lector y el validador. Un índice paralelo duplicaría la lógica y dejaría las altas fuera de la consulta habitual.

La adenda acordada antes de la congelación, registrada el 22 de diciembre de 2026 a las 22:39:39 UTC, incorpora una undécima ruta para mantener la compatibilidad con el emisor WP-033. El emisor comprueba los bytes de todo el registro. Su huella en la base es `cd3812c965bbb218d3bf745e4f88d3ba01edc8c25578e2ff760f6cc3795a7fac`. Después de revisar las siete fichas antiguas y las dos altas, renovar **solo** ese literal en `scripts/transferencia.py` con el SHA-256 del archivo resultante. Conservar ambas huellas independientes de las fuentes de WP-022, el paquete público, su procedencia y sus controles de integridad. QA comprueba igualdad del paquete antes/después, rechazo de fuente alterada y que los nuevos IDs carecen de autorización de transferencia.

## Oráculo y verificación

QA en contexto independiente prepara y congela antes de autoría el nuevo `tests/memoria/test_cumplimiento.py`. Coordinación custodia el original y reserva sus casos. En un árbol temporal de la base y en otro de la candidata, ejecutar el mismo oráculo desde la raíz con los datos propios de cada árbol. Las consultas individuales «rutas de gobierno» y «permiso ejecutable» devuelven respectivamente ERR-008 y ERR-009 con WP-039, H1/H2, método, fuente y motivos verificables. En la base ambas consultas responden sin coincidencias y el oráculo falla por las altas ausentes. En la candidata ambas responden `revisar` con código 0. La consulta ajena «calcular una media» conserva `sin_coincidencias`, cero avisos y cero omisiones en ambos árboles. Probar corrupción aislada de una referencia en copia desechable y exigir rechazo completo. No modificar datos de la candidata para obtener el resultado esperado.

En la candidata, cotejar el diff de WP-039 y la ficha exacta, comparar el registro histórico, los métodos de origen y los bytes del emisor con sus únicas sustituciones autorizadas. Verificar el paquete público con la interfaz de WP-033. Ejecutar los controles de la raíz en aislamiento:

```sh
bash tests/governance/check-active.sh
python3 -IB evidence/WP-000/checks/check-manual.py
python3 -IB -m unittest discover -s tests/memoria -v
python3 -IB -m unittest discover -s tests/transferencia -v
python3 -IB -m unittest discover -s tests/cumplimiento -v
python3 -IB scripts/transferencia.py WP-033 origen ERR-001
python3 -IB scripts/regresiones_auto.py WP-040 ejecutar < "${IMPACTO_CUSTODIADO:?}"
python3 -IB scripts/duplicaciones.py WP-040 956783deedb7b94871c7b9b54b167038c4f153de HEAD scripts tests/memoria
python3 -B scripts/check_scope.py WP-040 "${CONTRACT_BASE:?}...HEAD"
```

La entrada externa de impacto versión 1 identifica WP-040, riesgo alto y las rutas cambiadas. Conservar la revisión del catálogo, selección, omisiones, incidencias y cobertura directa de las rutas que el selector desconozca. Repetir tras cada corrección sobre su OID. Comparar ambos tramos desde la base del mandato y la contractual. Tras QA y revisión sobre el mismo OID, ejecutar el control WP-039 de una copia fiable e independiente según el manual 24:

```sh
python3 -IB "${COPIA_FDA:?}/scripts/cumplimiento.py" "${REPLICA_GIT:?}" "${CUSTODIA:?}" "${SHA256_MANIFIESTO:?}"
```

## Dictamen, coste y parada

Coordinación redacta `evidence/WP-040/resultado.json` con el OID efectivamente examinado, base, base contractual, huellas, cierre de WP-039, dos altas, antes/después, regresiones y huecos, salidas y códigos, alcance, recibos independientes, juicio técnico y de seguridad, ciclos y coste. Distinguir la candidata técnica del commit que archive el resultado. Si se presenta el nuevo OID, revalidar y conservar el dictamen externo sobre ese OID. El verificador debe devolver `CONFORME` y código 0 para el OID presentado. Una evidencia no puede acreditar su propio commit futuro.

Rigen la instancia y los manuales 09, 16, 23 y 24. Un pase inicial y hasta dos correcciones con apertura previa custodiada, fallo, intento, alcance y reevaluación dirigida. Intervenciones de hasta 15 minutos. Suscripción sin atribución individual y 0 EUR adicionales. Solo datos públicos o sintéticos. Registrar intentos fallidos y consumo disponible. El operador conserva aceptación de WP-040, publicación e integración. Esta instancia permite trabajo local, sin red del código probado, credenciales, producto, IAM, permisos, ACTIVE, hooks, CI, despliegue ni cambios de perfil. Parar ante discrepancias de autoridad, perímetro, ancla, oráculo, candidato, seguridad o coste, prueba imposible o agotamiento de C2. Para revertir, conservar el expediente y volver a la base fija en una copia limpia. La decisión histórica de aceptación de WP-039 se conserva.
