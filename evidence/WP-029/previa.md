# Preparación de WP-029

El 19-12-2026 el operador confirmó PR 96 y autorizó WP-029 completo desde
reposo con Codex para descubrir funciones Python, usos y pruebas sin ejecutar
las fuentes. Incluye rama, ejemplo de media y caso real de la FDA, manual,
ruta, plantilla, pruebas y evidencias, revisión independiente Astra en lectura,
hasta dos correcciones y PR para su fusión. Cuota de sesión desconocida aceptada
para verificación técnica y PR con cero EUR adicionales. Sin modelos de pago,
acceso a producto, cambios en agentes, ejecutor, CI, ACTIVE ni permisos.

## Contrato y planificación

- Base GitHub confirmada f9e14ed0f7f8eb64a913be5befc0f5a6dd2dd987. Primer commit
  0ecdf5990b79fb5e394e530b1caaa0ca5fe60ea8 solo de [contrato](../../work-packages/WP-029-descubrimiento.md).
  Doce entradas de alcance, exclusiones, nueve comandos, cinco criterios,
  coste, dos ciclos máximos y rollback. Riesgo alto por entrada de datos.
- Coordinación eligió análisis de sintaxis en vez de comparar solo nombres.
  Se aprovecha el precedente de inventario sin ejecución de WP-025 y se usan
  las funciones de validación y normalización de WP-022 y WP-028.
- Catálogo en la base original. La planificación
  `python3 -I -B scripts/regresiones.py WP-029 plan --areas costes consumo --riesgo alto`
  devolvió 0 con COS-01 a COS-12, DIA-01 a DIA-19 y USO-01 a USO-19.

## Memoria previa a la implementación

En la base original, la [consulta de memoria](../../docs/manual/16-memoria-errores.md)
devolvió 0 con tres avisos y cero omisiones.

```bash
python3 -I -B scripts/memoria_errores.py WP-029 <<'JSON'
{"version":1,"wp":"WP-029","tarea":"Descubrir funciones y referencias de pruebas sin ejecutar pruebas. Validar JSON y opciones de CLI."}
JSON
```

| Aviso | Decisión aplicada en la aceptación |
|---|---|
| ERR-003 | Rechazar identidad extra, duplicados y solapamientos, en ambos órdenes, antes de leer los directorios. |
| ERR-001 | Probar versión repetida con el mismo valor sobre la consulta válida, sin ningún otro cambio. |
| ERR-006 | Vigilar ejecución e importación con dobles de prueba y una fuente que daría error si se cargara. |

## Aceptación y pruebas de desarrollo

Casos, consultas y doce pruebas iniciales en 919fa0b5e55386a829a8627a856e4d8a5cac35ec.
El pase previo a implementar salió con 1 por falta de `descubrir`. La primera
versión superó esas doce pruebas. Durante el desarrollo se añadieron dos
pruebas en c15c89a sin modificar las anteriores. Una detectó que un archivo
con dos definiciones del mismo nombre recibía la misma llamada en ambas.
El pase salió con 1 por la referencia de src/uso.py línea 2. Se marca la
ambigüedad y se omiten esas atribuciones. Las catorce pruebas pasaron antes
de la revisión. El script se fijó en 63ceea0.

## Aislamiento

Python 3.11 con -I -B en aislamiento de macOS. Entorno mínimo sin
credenciales y HOME inexistente. Red y escritura denegadas salvo salida al
dispositivo nulo. Lectura de datos de usuarios y temporales restringida al
clon limpio en las rutas de Git, scripts, memoria, ejemplos, pruebas de
descubrimiento, memoria, aprendizaje, diagnóstico, regresiones y finops,
evidencias de WP-029, cinco informes de ciclos y las dos muestras públicas
de WP-018 y WP-023 para regresiones. Sondas de conexión al puerto local 1,
creación en raíz del clon y lectura del documento CLAUDE.md fuera de la lista.

```text
red denegada
escritura denegada
lectura fuera de lista denegada
EXIT 0
```

Coordinación comprueba Git, gobernanza y manual por separado. La verificación
conserva las líneas del validador del manual como cadenas JSON para preservar
espacios finales y presenta el JSON de regresiones con sangría.
