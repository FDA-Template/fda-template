# Preparación de WP-031

Tras confirmar PR 98 el 19-12-2026, el operador autorizó WP-031 completo
desde reposo con Codex, rama, detector local consultivo, caso histórico real,
medición, pruebas, plantilla, manual, ruta, evidencias, Astra independiente
en lectura, hasta dos correcciones y PR para fusión humana. Aceptó cuota de
sesión desconocida y 0 EUR adicionales para verificación técnica y PR.
Sin modelos de pago, datos privados de productos, cambios de producto,
ACTIVE, agentes, ejecutor, CI ni permisos.

## Contrato y alcance de la preparación

Base remota confirmada 784d1f20b584b459011b81a1e8773119bea7b9ce. Primer commit
87adf35285be5a0afcb5e85dfd8f9ad7ef39d4e2 solo de [contrato](../../work-packages/WP-031-duplicaciones.md).
Once entradas de alcance, exclusiones, once mandatos de verificación, cinco
criterios, dos ciclos máximos y rollback. Riesgo alto por entrada de datos.
En la base, `python3 -I -B scripts/regresiones.py WP-031 plan --areas costes consumo --riesgo alto`
dio salida 0 con COS-01 a COS-12, DIA-01 a DIA-19 y USO-01 a USO-19.

## Prevención y reutilización previas

- La consulta «Detectar funciones duplicadas sin ejecutar pruebas. Comprobar
  argumentos de consola y última verificación.» devolvió ERR-002, ERR-003 y
  ERR-006 sin omisiones. Se prueban inventarios incompletos, argumentos
  repetidos y la ausencia de ejecución de los módulos inspeccionados.
- Descubrimiento en scripts, tests/descubrimiento, tests/diagnostico y
  tests/reutilizacion. Dieciocho archivos. La búsqueda git recuperó el lector
  de [diagnóstico](../../scripts/diagnostico.py#L31) y utilidades de alcance.
  Se prefirió el primero por su entorno mínimo y uso de comandos locales.
  El analizador de inventario del verificador de alcance usa otro formato,
  sin el tamaño previo a abrir cada objeto. Reutilizar [permitido y validar_raices](../../scripts/descubrir.py#L25)
  y sus límites para conservar el perímetro. Las referencias de prueba
  directas de esos auxiliares no se localizaron automáticamente. Se repiten
  la suite de descubrimiento y las regresiones de diagnóstico.
- «Detectar duplicaciones» no devolvió candidatas. Coordinación contrastó
  scripts, historial y referencias. WP-030 devolvió `coherente` para crear
  la comparación estructural, sin pendientes. Huella del plan en esa base
  `e40f3e39f93f7edc47edad73b6a933448636f2ddfd42538c25c489eab8877e00`.
  La búsqueda literal pierde renombrados y la comparación de archivos
  completos no localiza copias de una sola función.

## Aceptación previa y ensayo

Las trece pruebas originales, la medición y los [quince pares etiquetados](../../tests/duplicaciones/casos.json)
se fijaron en 8a04b902e5eb2d768b4241467ea4b250615b8f8b. El primer pase salió
con 1 por falta de `duplicaciones`. Se fijó un contraste deliberadamente
difícil, con una fórmula equivalente en dos pasos y reglas de negocio
independientes que hoy comparten porcentaje. La unidad de medición es el par,
con aviso si aparece alguna coincidencia. Los ejemplos no son una muestra
aleatoria ni un criterio de bloqueo.

Tras pasar trece pruebas se añadieron cuatro en 419b5a9. La sustitución de
un directorio padre por un enlace podía confundirse con un borrado sin abrir
el enlace. Se confirmó el fallo en el caso simulado y se añadió la comprobación
de los padres de una raíz anidada ausente. Las diecisiete pruebas pasaron
antes de R0. Los casos y etiquetas no se modificaron.

## Aislamiento

Python 3.11 con -I -B y entorno mínimo en aislamiento de macOS. Red y
escritura denegadas salvo salida al dispositivo nulo. Lectura de datos de
usuarios y temporales restringida al Git de la copia limpia, scripts, memoria,
ejemplos, pruebas autorizadas de la FDA, evidencia de este WP, cinco informes
de ciclos y las dos muestras públicas necesarias para regresiones. Se sondearon
el puerto local 1, creación en la raíz y lectura de CLAUDE.md fuera de la lista.

```text
red denegada
escritura denegada
lectura fuera de lista denegada
EXIT 0
```

Coordinación comprueba Git, gobierno y manual por separado. El registro
guarda las líneas del validador del manual como cadenas JSON para preservar
espacios finales y presenta el JSON de regresiones con sangría.
