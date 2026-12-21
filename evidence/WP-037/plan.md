**Dictamen P0 — LISTO condicionado a congelar QA0 antes de A0.**

**Autoridad.** Coordinación verifica la base `5518b5b31f1631c53d73f91d07293b5a52bc92f1` y congela en `evidence/WP-037/instancia.md` el WP objetivo, origen, candidata esperada, declaración íntegra, archivos autorizados y sus SHA-256. Obtiene las rutas previstas del plan y las reales del contraste Git, y custodia los recibos de ejecución. La candidata no elige esos valores. Codex coordina y transcribe. P0, A0 y QA usan contextos distintos de GPT-6.2 Astra. GPT-6.3 Astra revisa en lectura, incluida seguridad, y revalida correcciones.

**Datos.** Única invocación, sin opciones adicionales:

`python3 -IB scripts/cobertura_local.py WP-900 CATALOGO HUELLA_CATALOGO RECIBOS HUELLA_RECIBOS < declaracion.json`

Esquemas cerrados. Los corchetes indican listas y las barras, alternativas literales.

- Declaración `{version,wp,origen,candidata,previstas:[ruta],reales:[ruta],riesgo}`.
- Catálogo `{version,wp,origen,procedencia,reglas:[{ruta,riesgo,casos:[id]}]}`.
- Recibos `{version,wp,origen,procedencia,ejecuciones:[{id,candidata,resultado}]}`.

`version` entero exacto `1`, `wp` igual al argumento `WP-[0-9]{3}`, `origen` y `candidata` Git hexadecimal minúsculo de 40 caracteres, `procedencia="local"`, `riesgo=bajo|medio|alto`, `resultado=ok|fallo|omitido`, `id=[A-Za-z0-9_-]{1,64}`. Origen y WP comunes. Verificar ambas huellas hexadecimales minúsculas de 64 caracteres sobre los mismos bytes que se analizan.

JSON UTF-8 estricto, máximo 1 MiB por entrada y 1024 elementos por lista. Rechazar claves extras, ausentes o repetidas, tipos impropios y duplicados por lista, regla `(ruta,riesgo)` o ejecución `id`. Archivos regulares locales sin enlaces en sus componentes. Ruta de inventario relativa, máximo 255 caracteres ASCII, componentes `[A-Za-z0-9_.-]+`, excluidos `.` y `..`. Admitir `.github/workflows/test.yml` literalmente. Solo comparar datos.

**Comprobación.** Para cada ruta de `previstas ∪ reales`, exigir regla exacta al riesgo declarado y casos no vacíos. Un caso compartido requiere un único recibo `ok` de la candidata esperada. Salida JSON `{"externa":0|1|2}` independiente del selector interno, con idéntico código de proceso. Prevalece `2` por invalidez, procedencia o huella falsa. `1` por unión vacía, regla ausente incluso a riesgo alto, caso vacío, fallo, omisión, recibo ausente o revisión ajena. `0` exige cobertura total.

**QA0.** Congelar positivo con ruta común y otra exclusivamente real. Variar una propiedad por negativo, repetir una clave con igual valor según ERR-001 y reajustar huellas salvo al probarlas. Cubrir límites y límite+1. Según `buscar.json`, conservar `seleccionar` y su límite, comprobar ambos consumidores y reutilizar lectores/tipos compatibles. Exigir los ocho controles prescritos, incluidas las 53 regresiones y pruebas nuevas. Registrar P0–R0, revisiones, uso y lagunas. Parar ante prueba indisponible, desvío o coste adicional. Máximo dos correcciones versionadas. Conservar evidencia y descartar rama provisional.
