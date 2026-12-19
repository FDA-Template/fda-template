# Preparación del balance de la FDA

PR 101 integrada en 809beacd97b8abdbe1f078691637b0797db3cf7e. El árbol coincide con
la cabecera de la entrega. Desde la última verificación de WP-033 solo se
añadieron o actualizaron dos evidencias. La ficha histórica sigue en revisión
y no consta aceptación de uso. Se mantiene la pausa de producto.

El operador autorizó el 19-12-2026 el desarrollo puntual desde reposo por
Codex, revisión independiente en lectura y PR para su fusión. [Contrato](../../work-packages/WP-034-metricas.md)
en 314b1e3441c6eb328c241e37dad06e3e24c42b79. Objetivo delimitado por dos grupos
consecutivos y cinco criterios. Trece entradas permitidas, exclusiones,
diez comandos sin interacción, dos correcciones máximas y vuelta atrás por
PR. Riesgo alto al recibir entradas y comunicar diferencias de consumo.

## Consultas preventivas

- La consulta sobre recurrencia y reutilización, validación de JSON,
  argumentos, coste desconocido y campos opcionales recuperó ERR-003,
  ERR-001 y ERR-007 sin omisiones. Se prueban argumentos repetidos,
  repetición aislada de una clave y campos presentes inválidos aunque
  falte otra medida. También se ensaya un importe negativo.
- Descubrimiento en scripts, tests/memoria, tests/reutilizacion y tests/finops.
  Veinte archivos. Se reutilizan [importe](../../scripts/coste_fases.py#L34)
  para validar USD y [leer](../../scripts/memoria_errores.py#L25) para
  imponer un límite antes de decodificar. leer_json de diagnóstico opera
  sobre texto ya cargado y leer_fijado exige un archivo conocido.
- «Comparar entregas» y «Medir recurrencia» no localizaron equivalentes.
  Se revisaron costes y memoria. WP-030 indicó coherente crear la comparación
  sin pendientes con huella 20f20ed91d939bba11d75f9be963af46b5a327d9b44a3f0a8d521287106f559c.

## Aceptación y pruebas

El plan de riesgo alto con scripts/metricas.py, tests/metricas/test_metricas.py,
scripts/memoria_errores.py y scripts/coste_fases.py dio salida 1, con
las tres primeras rutas sin regla. Se cubren con las suites de métricas
y memoria. La [selección de la dependencia reconocida](../../tests/metricas/dependencias.json)
dio salida 0 y mantuvo los mismos 53 ID. Se verifica por separado el manual.

Series y aceptación en 7dde6ad746ede116e326469ef8129e0d3d7de68d. La primera
ejecución de `python3 -I -B -m unittest discover -s tests/metricas -v` dio salida 1 por
`ModuleNotFoundError: No module named 'metricas'`. Tras las once pruebas
iniciales se añadió en fd7d251 una comprobación de cronología. La primera
versión admitía como antecedente un hallazgo del propio grupo. La ejecución
con `-k futuros` dio salida 1 con `AssertionError: 0 != 2`. Se rechazaron
los antecedentes posteriores al corte y las referencias históricas sin
origen declarado. Después pasaron las doce pruebas. No se modificaron las
expectativas iniciales.

## Entorno

Python 3.11 con -I -B y entorno mínimo en macOS. Red y escritura de archivos
denegadas salvo salida al dispositivo nulo. Lectura de datos de usuarios y
temporales restringida a la copia aislada con Git, scripts, memoria, ejemplos,
pruebas y evidencias de la FDA autorizadas. Sondas al puerto local 1, creación
en la raíz y lectura de CLAUDE.md fuera de la lista.

```text
red denegada
escritura denegada
lectura fuera de lista denegada
EXIT 0
```

Coordinación comprueba Git, gobierno y enlaces por separado. En la evidencia
se conservan las salidas del manual y del selector como listas JSON de líneas.
Concatenarlas sin separador reproduce los espacios y saltos originales.
