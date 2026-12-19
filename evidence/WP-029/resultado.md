# Resultado de WP-029

**APTO técnico para PR y revisión humana.** La [verificación final](verificacion-C1.log)
sobre ce207ae6eef5f8ad7788c62e61e5d3851dab687a registra nueve comandos con salida
0, 16 pruebas propias, 11 de memoria y 50 regresiones correctas, sin omisiones.
Cinco criterios cumplidos. [Astra aprobó tras un ciclo](ciclos.md).
[Coste](cost.md) de 0 EUR adicionales con cuota desconocida y sin cierre económico.

## Qué encontró

| Consulta | Resultado comprobado | Interpretación |
|---|---|---|
| Calcular la media | Tres archivos. [centro](../../tests/descubrimiento/ejemplo/calculos.py#L4), [uso con alias](../../tests/descubrimiento/ejemplo/informe.py#L5) y [prueba](../../tests/descubrimiento/ejemplo/pruebas/caso.py#L5). | La división de suma por longitud sitúa primero a centro. La segunda candidata, media, solo coincide por nombre y reconoce formatos multimedia. Verificar qué hacer con listas vacías. |
| Validar el catálogo | Doce archivos Python. [Definición](../../scripts/regresiones.py#L54), [llamada](../../scripts/regresiones.py#L89) y [tres llamadas en una prueba](../../tests/regresiones/test_regresiones.py#L69) en las líneas 69, 73 y 75. | Se localiza el validador real de la FDA incluso bajo el alias r. Sin resultados omitidos. |

La verificación inicial excluyó dos archivos JSON en la segunda consulta.
La de C1 contabilizó además el directorio de caché de Python. Las doce fuentes
analizadas y las ubicaciones devueltas son las mismas.

## Evaluación

| Criterio | Resultado | Evidencia |
|---|---|---|
| A | Cumple | [Pruebas](../../tests/descubrimiento/test_descubrir.py) de media renombrada, homónimo, misma serie, sinónimos, acentos, orden, topes, omisiones y consulta vacía de resultados. |
| B | Cumple tras C1 | Ambos ejemplos, función asíncrona, llamadas locales e importadas y módulos homónimos. [Regresión previa](regresion-previa-C1.log) y revalidación de alias condicionales y raíz común. |
| C | Cumple | [Aislamiento](previa.md), fuente que fallaría al cargarse, vigilancia de ejecución, identificadores y rutas, enlaces, lectura acotada, claves repetidas, rechazo íntegro de Python dañado sin eco. |
| D | Cumple | [Consulta preventiva](previa.md) con tres avisos aplicados. [Manual 17](../../docs/manual/17-descubrimiento.md), piloto, ejemplos, plantilla y [hoja de ruta](../../docs/03-hoja-de-ruta.md). |
| E | Cumple | Los 50 ID previstos coinciden con los ejecutados. Memoria, manual, reposo y alcance conformes. Primer commit solo de contrato, resto verificado desde su [referencia](CONTRACT_BASE). Coste y revisión documentados. |

## Límites, aprendizaje y siguiente paso

La búsqueda se invoca en una copia saneada. Es local, aproximada y cubre
funciones de módulo en Python. Puede omitir usos dinámicos o sugerir operaciones
distintas. Comprobar la equivalencia requiere examinar contratos y pruebas.
Sin medición de ahorro ni validación en producto. Las correcciones de C1 son
candidatas para la memoria si se autoriza su actualización. Conservar las
pruebas y evitar inferir una referencia solo porque el nombre coincide.

Pendientes revisión y fusión humanas. Sigue el punto 3, comprobar la
reutilización durante la planificación, con autoridad propia. Se mantiene la
pausa de producto.
