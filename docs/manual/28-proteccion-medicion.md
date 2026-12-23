[← Manual](MANUAL.md)

# 28 — Protección de la rama principal y medición de la intervención

## Qué protección se quiere verificar

| Opción | Qué comprueba o impone | Viabilidad, autoridad y excepciones |
|---|---|---|
| Política escrita en el repositorio | Describe quién presenta, revisa y acepta una PR. El operador puede confrontar la actuación con la norma. | Requiere poder proponer y aprobar la documentación. El cumplimiento depende de las personas y de los actores con acceso. |
| Revisión local de alcance | Contrasta el diff de la candidata, los dos tramos Git y las rutas del contrato. Permite al operador detener una presentación. | Requiere una réplica legible y completa y acceso a los recibos de esa revisión. Una operación remota que omita el control local puede escapar a esta comprobación. |
| Regla de repositorio para la rama principal | Podría requerir PR, aprobación independiente y todos los controles obligatorios antes de integrar. | La viabilidad depende del proveedor, plan, visibilidad, derechos de administración y permisos efectivos en ese repositorio. Registrar actores exentos, bypass de administradores o aplicaciones, alcance de patrones y política de aprobaciones. |

En una evaluación autorizada, el operador identifica la principal efectiva, exporta la configuración inicial, enumera los actores y los controles por nombre y contrasta las capacidades y tarifas del plan. Los permisos, el precio, la disponibilidad y el estado remoto permanecen desconocidos hasta disponer de evidencias del repositorio y la cuenta concretos. Estimar por separado el coste de configurar, revisar excepciones, mantener controles y resolver bloqueos. Registrar los minutos y el gasto observado. La simulación local tiene alcance ilustrativo.

Una activación exigiría mandato y operador con derechos suficientes. Para comprobarla, guardar la regla efectiva y su ámbito, probar con roles representativos un push directo, una PR sin revisión, otra con un control fallido y una PR conforme, y conservar sus respuestas. Para revertir, el operador restituiría la configuración exportada, verificaría cada campo y excepción frente al original y repetiría los mismos casos con evidencia fechada. Este WP entrega exclusivamente una lectura local de los escenarios.

## Simular una política

La CLI usa solo stdin y Python estándar. Con `politica` acepta origen `sintetico`. La revisión significa aprobación independiente y los controles deben corresponder a la revisión presentada. En el siguiente ejemplo la principal es `main`.

```bash
python3 -IB scripts/proteccion_medicion.py WP-900 politica <<'JSON'
{"wp":"WP-900","origen":"sintetico","principal":"main","destino":"main","via":"push","revision":true,"controles":true}
JSON
```

| Destino | Vía | Revisión | Controles | Resultado simulado |
|---|---|---|---|---|
| main | push directo | sí | pasan | denegar |
| main | pr | falta | pasan | denegar |
| main | pr | sí | falla uno | denegar |
| main | pr | sí | pasan | permitir |
| ensayo | push | falta | pasan | fuera_de_politica |

El resultado de la primera fila es `{"simulado":"denegar"}`. Las tres decisiones válidas dan código 0. Para una principal llamada `trunk`, fijar `principal` en `trunk` y proporcionar por separado el destino observado.

## Medir minutos, intervenciones, correcciones y causas

Usar una invocación por cohorte, con los lotes en orden cronológico. Registrar una incidencia por cada observación con causa comprobada. Un código reaparece cuando figura en un lote posterior. Su repetición dentro de ese lote cuenta una sola vez para recurrencias.

```bash
python3 -IB scripts/proteccion_medicion.py WP-900 medir <<'JSON'
{"wp":"WP-900","origen":"sintetico","lotes":[{"id":"L1","intervenciones":2,"minutos":7,"correcciones":1,"incidencias":["A","A","A","A","A","A"]},{"id":"L2","intervenciones":1,"minutos":null,"correcciones":0,"incidencias":["A","A","B"]}]}
JSON
```

L1 por sí solo tiene **6 incidencias, 1 causa y 0 recurrencias**. Con L2 se obtienen **9 incidencias, 2 causas y 1 recurrencia**. Hay 3 intervenciones y 1 corrección. Los minutos totales son `null` porque falta su medición en L2. Un valor desconocido afecta solo a las sumas que lo necesitan. En incidencias, una lista vacía observada aporta cero. Una lista `null` deja desconocidos incidencias, causas y recurrencias del conjunto. El programa valida todos los lotes incluso después de un desconocido.

Los lotes e incidencias sintéticos sirven para contrastar la regla de cálculo. Medir una cohorte real requiere otra invocación con `origen` igual a `real`, datos bajo custodia e identificadores neutros. La herramienta conserva el origen y se inicia con el historial vacío en cada ejecución. El JSON admite claves únicas y hasta 128 KiB en UTF-8. Una entrada o uso inválido devuelve `{"estado":"invalido"}` y código 2.

Para comparar antes y después, fijar por adelantado ventanas, alcance, riesgo, tamaño de lote, unidad de intervención y criterio de causa. Conservar evidencia de minutos y ciclos de cada lote y comparar entregas equivalentes. Si falta el denominador de una tasa (por ejemplo, WPs revisados), declararlo desconocido. Una reducción de minutos por WP, de ciclos de corrección o de recurrencias por lote solo podría comprobarse con observaciones comparables y denominadores conocidos. Registrar también las diferencias de volumen o mezcla de trabajos que puedan explicar el cambio. [Medición por grupos](22-metricas.md)
