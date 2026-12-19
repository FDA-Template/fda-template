# Preparación de WP-030

El 19-12-2026 el operador confirmó PR 97 y autorizó WP-030 completo desde
reposo con Codex para comprobar el plan frente a las funciones encontradas.
Incluye rama, ejemplos de media y FDA, plantilla, manual, ruta, pruebas y
evidencias, revisión independiente Astra en lectura, hasta dos correcciones
y PR para fusión humana. Cuota desconocida admitida para verificación técnica
y PR con 0 EUR adicionales. Sin modelos de pago, datos privados de productos,
cambios en productos, agentes, ejecutor, CI, ACTIVE ni permisos.

## Contrato y planificación

- Base GitHub confirmada 91f5027279715deec92bf848922e67f29815af8a. Primer commit
  436be152626c409388a19936863c34de03fd2d98 solo de [contrato](../../work-packages/WP-030-reutilizacion.md).
  Once entradas de alcance, exclusiones, diez comandos, cinco criterios,
  coste, dos ciclos máximos y rollback. Riesgo alto por entrada de datos.
- La planificación en la base original mediante
  `python3 -I -B scripts/regresiones.py WP-030 plan --areas costes consumo --riesgo alto`
  devolvió 0 con COS-01 a COS-12, DIA-01 a DIA-19 y USO-01 a USO-19.

## Comprobaciones antes de implementar

La [memoria](../../docs/manual/16-memoria-errores.md) devolvió ERR-003, ERR-001
y ERR-006 con una omisión. Al acotar la tarea a «Validar JSON de un plan de
reutilización con campos opcionales.» devolvió ERR-001 y ERR-007 sin omisiones.
Se probaron identidad y raíces repetidas, una clave duplicada sin otro cambio,
ausencia de ejecución y campos opcionales presentes pero inválidos.

```bash
python3 -I -B scripts/memoria_errores.py WP-030 <<'JSON'
{"version":1,"wp":"WP-030","tarea":"Validar JSON de un plan de reutilización con campos opcionales, sin ejecutar pruebas. Comprobar opciones de CLI."}
JSON
```

El [descubrimiento](../../docs/manual/17-descubrimiento.md) de WP-030 en
scripts, tests/descubrimiento, tests/memoria y tests/regresiones devolvió
las siguientes referencias. Se contrastaron en lectura.

| Consulta | Decisión de coordinación |
|---|---|
| buscar | Reutilizar [buscar](../../scripts/descubrir.py#L203) y su clasificación, sin replicar la resolución de llamadas. El resultado llamadas es un paso interno. Diez referencias de prueba visibles y una omitida. El contraste manual localiza las once en [la suite](../../tests/descubrimiento/test_descubrir.py#L182). |
| recoger | Reutilizar [recoger](../../scripts/descubrir.py#L41), con los límites y exclusiones de WP-029. |
| leer | Reutilizar [leer](../../scripts/memoria_errores.py#L25) sobre flujo acotado. leer_json de diagnóstico opera sobre texto ya cargado. |
| validar catálogo | Usar [validar_catalogo](../../scripts/regresiones.py#L54) como ejemplo real de reutilización directa. El nuevo comprobador no necesita ejecutar ese validador. |

No había un comparador de contratos entre esas capacidades. Se añade solo
esa comprobación, sin cambiar sus consumidores. Las baterías de descubrimiento
y memoria verifican el comportamiento anterior.

## Aceptación y pruebas de desarrollo

Dieciséis pruebas y dos propuestas fijadas en 0dcf1fce0448822499e699096781c64456c04d26.
El primer pase previo a implementar salió con 1 por falta de `reutilizacion`.
En los ejemplos solo se sustituyeron las huellas provisionales por las
devueltas por preparar. Tras pasar las dieciséis pruebas se añadieron cuatro
en 18e624c. Dos detectaron una selección inexistente clasificada como duda
en lugar de dato inválido y un mismo consumidor contado dos veces al cambiar
separadores. Se corrigieron en el desarrollo inicial. Las veinte pasaron
antes de R0. La [variante negativa](contraste.log) cambia la opción del plan
de la media a reutilizar y retira la estrategia de adaptación. Se espera
salida 1 porque el contrato de redondeo difiere.

## Aislamiento

Python 3.11 con -I -B en aislamiento de macOS. Entorno mínimo sin
credenciales y HOME inexistente. Red y escritura denegadas salvo salida al
dispositivo nulo. Lectura de datos de usuarios y temporales restringida al
clon limpio en las rutas de Git, scripts, memoria, ejemplos, pruebas de
reutilización, descubrimiento, memoria, aprendizaje, diagnóstico, regresiones
y finops, evidencias de WP-030, cinco informes de ciclos y las dos muestras
públicas de WP-018 y WP-023 para regresiones. Sondas de conexión al puerto
local 1, creación en raíz del clon y lectura de CLAUDE.md fuera de la lista.

```text
red denegada
escritura denegada
lectura fuera de lista denegada
EXIT 0
```

La coordinación consulta fuentes de la base y comprueba Git, gobernanza y
manual por separado. La verificación conserva las líneas del validador del
manual como cadenas JSON para preservar espacios finales y presenta el JSON
de regresiones con sangría.
