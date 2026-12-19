[← Manual](MANUAL.md)

# 22 — Recurrencia, reutilización y ahorro

Al terminar una entrega interesa saber si volvió un error conocido, si
se aprovechó lo que ya existía y qué recursos se emplearon. El
[calculador](../../scripts/metricas.py) agrega fichas revisadas del mismo
proyecto. La clasificación de causas, oportunidades y costes es humana.
No consulta historiales de sesión ni repositorios externos.

## Leer el primer contraste

Desde la raíz de la FDA con Python 3.11, ejecutar en el aislamiento del WP.

```bash
python3 -I -B scripts/metricas.py WP-034 < evidence/WP-034/entregas.json
```

| Indicador observado | Referencia WP-028 a WP-030 | Posterior WP-031 a WP-033 |
|---|---:|---:|
| Entregas integradas | 3 | 3 |
| Ciclos de corrección | 1 | 1 |
| Causas identificadas en revisión | 2 | 1 |
| WP con alguna causa recurrente documentada | 0 de 3 | 0 de 3 |
| Reutilizaciones en las dos tareas estudiadas | 5 de 5 | 4 de 5 |
| WP con minutos humanos, tokens o USD medidos | 0 de 3 | 0 de 3 |

En WP-032 se leyó y limitó el JSON directamente aunque había un lector
compatible para esa operación. Revisar la diferencia de dependencias antes
de proponer un cambio. La [clasificación](../../evidence/WP-034/fuentes.md)
solo cubre dos tareas y la revisión técnica de cada WP. Tres causas distintas
no equivalen a tres repeticiones. No se midieron defectos posteriores en
producción. La muestra no permite juzgar una tendencia o estimar ahorro.

## Preparar el siguiente contraste

1. Antes de empezar, definir en el WP un solo proyecto, una familia de
   tareas, alcance, riesgo, criterios de calidad, periodo de observación y
   referencia anterior. Fijar qué significa cada oportunidad. Incluir los
   intentos fallidos y las correcciones en la entrega a la que pertenecen.
   No contar subtareas como entregas adicionales.
2. En la revisión contrastar la causa de cada defecto con la
   [memoria](16-memoria-errores.md) y los fallos anteriores. Mantener el
   identificador de la primera causa aunque cambie el síntoma. No contar
   avisos preventivos como fallos. Para cada oportunidad aplicable, contrastar
   el [plan](18-reutilizacion.md) con los usos reales en la versión integrada.
   Conservar ruta, revisión, motivo y prueba fuera del JSON agregado.
3. Al cerrar, anotar minutos humanos activos, tokens e importe atribuible de
   todas las fases, incluida revisión, por separado. Conciliar invocaciones
   sin duplicar caché ni acumulados. Usar [captura](12-captura-consumo.md)
   y [coste](06-costes-y-metricas.md). Si falta parte de una magnitud, dejar
   esa magnitud en null. No convertir duración de proceso en tiempo humano
   ni gasto adicional cero en coste de cuota cero.
4. Verificar la aceptación de uso y el estado de cada entrega. Enviar el
   JSON local al calculador. Conservar entrada, salida, revisión, fuentes y
   limitaciones en el propio destino. Revisar los grupos si cambia la
   complejidad, el método de medición o el nivel de calidad exigido.

## Formato de entrada

Partir de la [serie observada](../../evidence/WP-034/entregas.json) o del
[ejemplo sintético](ejemplos/metricas.json). JSON UTF-8 de hasta 65 536
bytes sin campos extra ni claves repetidas. La versión entera es 1, el
`wp` del informe coincide con el argumento y `antecedentes` contiene las
causas conocidas antes del corte. `referencia` y `actual` tienen de 1 a 100
filas cada una. Usar WP con guion y tres cifras, únicos en orden creciente
entre los dos grupos. Este formato presupone que los números reflejan la
cronología. Si no es así, no usar esta comparación.

| Campos de cada fila | Significado |
|---|---|
| wp, origen | Entrega y procedencia uniforme, `observado` o `sintetico`. No mezclar. |
| familia, alcance, riesgo | Etiquetas del proyecto de hasta 64 caracteres y riesgo bajo, medio o alto. Perfilar de forma consistente. |
| estado | `integrado` si la aceptación no consta, `aceptado` para integración y uso aceptado, `revertido` si se deshizo. |
| ciclos | Número de pasadas de corrección. Un ciclo puede corregir varios defectos. |
| causas | Hasta 250 ID distintos por WP o en antecedentes. Usar ERR-001 para una causa catalogada o WP-029-H1 para un hallazgo nuevo y conservar ese ID cuando vuelva. Lista vacía si se revisó sin hallazgos, null si se desconoce. |
| oportunidades | Hasta 100 claves como OP-001. Verdadero si se aprovechó el componente, falso si se identificó una oportunidad compatible sin uso. Omitir claves inaplicables. Objeto vacío si no hubo oportunidades, null si no se comprobó. |
| minutos, tokens | Totales enteros no negativos o null. El máximo de estas cantidades y de ciclos es 10 elevado a 15. |
| usd, estado_coste | Importe decimal no negativo como cadena con hasta doce decimales para `medido` o `estimado`. Usar null con `no_disponible`. Mantener EUR y tipo de cambio en el registro normativo. |

## Interpretar los resultados

- **Recurrencia.** Cada causa cuenta como máximo una vez por WP. Se compara
  con los antecedentes y las filas anteriores de ambos grupos. La tasa divide
  WP con alguna repetición entre WP revisados del grupo completo. Una laguna
  rompe el historial y deja indeterminada la tasa desde ese grupo. Consultar
  `por_wp` para localizar repeticiones documentadas.
- **Reutilización.** Usos entre oportunidades aplicables. Una oportunidad por
  WP y tipo, aunque haya muchas llamadas. Si falta un inventario o no hay
  oportunidades, la tasa es null. Revisar la composición antes de comparar.
- **Consumo.** Se informa de la cobertura por medida. Un importe estimado
  aparece en la cobertura y se identifica aparte. No hay total medido cuando
  faltan valores o hay estimaciones. El total incluye revertidas y se divide
  solo por WP aceptados. Se omite la unidad si queda alguna aceptación
  pendiente o no hay aceptadas.
- **Diferencias.** `comparables` comprueba únicamente familia, alcance y riesgo
  uniformes. Es necesario comprobar también la equivalencia real. Para cada
  medida con cobertura completa y unidad válida en ambos grupos se resta
  valor posterior menos anterior por aceptada. Negativo indica reducción,
  positivo aumento. El porcentaje usa la referencia y queda en null si era
  cero. Se calcula con fracciones y se presentan hasta 24 cifras significativas.
  `ahorro_atribuible` queda en null. Una comparación descriptiva no demuestra
  qué causó la variación.

## Ensayo con datos inventados

```bash
python3 -I -B scripts/metricas.py WP-034 < docs/manual/ejemplos/metricas.json
```

Por entrega aceptada, el ejemplo pasa de 60 a 45 minutos, de 1 000 a 1 100
tokens y mantiene 5 USD. Incluye el consumo de una entrega revertida. Son
cifras ficticias. Mantenerlas separadas del balance real.

Salida 0 significa informe generado, incluso si hay lagunas. Salida 2 indica
entrada inválida sin informe parcial. El calculador no certifica el origen
de una declaración ni sustituye la revisión o la aceptación económica.
