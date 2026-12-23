[← Manual](MANUAL.md)

# 26 — Prevención antes de presentar

La coordinación usa este control en la instancia supervisada de [WP-043](../../work-packages/WP-043-prevencion.md). El resultado corresponde a una candidata identificada por un OID completo. La aprobación humana y los controles de [cumplimiento](24-cumplimiento.md) siguen siendo necesarios.

## Preparar el expediente

1. Coordinación congela por un canal independiente el WP, el OID y el SHA-256 de los bytes de `entrada.json`. Obtiene `cambios` de la unión de las rutas previstas y las reales de los dos tramos Git, de la base al contrato y del contrato al OID. Conserva el orden de la lista para interpretar las posiciones del selector.
2. QA trabaja sobre una copia aislada de ese OID. Registra cada caso ejecutado con su identificador, resultado y rutas directamente comprobadas. Para una ruta documental, identifica qué afirmación, enlace o dato contrastó. El revisor comprueba que la aserción ejercita realmente la ruta. Un identificador por sí solo carece de ese significado.
3. QA entrega los bytes de `salida.json` a coordinación por un canal ajeno a autoría. Coordinación comprueba la ejecución, cuenta los casos, une sus rutas y sella la salida en `recibo.json`. Después incluye el SHA-256 de ese recibo en la entrada. Mantiene los documentos como archivos regulares sin enlaces en una custodia separada. Cada huella corresponde al archivo completo, incluido su salto de línea final. El autor carece de acceso de escritura a esta cadena.
4. El operador prepara una copia completa, limpia, inmutable y saneada de la FDA de apertura, separada tanto de la candidata como de la custodia. Comprueba su procedencia, historia Git local y herramientas de sistema. Mantiene el aislamiento de red y de credenciales durante la ejecución. El control coteja además el inventario de archivos de `scripts/` y `tests/` y la huella del registro vigente fijada por [la instancia](../../evidence/WP-043/instancia.md). La distribución histórica del control WP-039 cumple otra función.

Entrada de ejemplo sintético, con los marcadores de OID y huellas sustituidos por los valores completos antes de usarla:

```json
{"wp":"WP-900","oid":"<OID>","tarea":"rutas de gobierno","riesgo":"alto","cambios":["docs/guia.md"],"recibo_sha256":"<SHA del recibo>"}
```

```json
{"wp":"WP-900","oid":"<OID>","salida_sha256":"<SHA de salida>","total":1,"correctas":1,"rutas":["docs/guia.md"]}
```

```json
{"wp":"WP-900","oid":"<OID>","casos":[{"id":"D1","rutas":["docs/guia.md"],"resultado":"ok"}]}
```

Cada documento propio admite hasta 128 KiB en UTF-8. Las claves son únicas. La entrada admite hasta cien cambios. Si falta un recibo, se indica con `null`. Un recibo suministrado siempre debe ser válido, incluso cuando el selector cubre todas las rutas.

## Ejecutar y decidir

Con Python 3.11 y rutas físicas absolutas, coordinación pasa los valores fijados fuera de la candidata:

```bash
python3 -IB scripts/prevencion.py WP-900 "$OID" "$FDA" "$CUSTODIA" "$ANCLA"
```

El control consulta la [memoria vigente](16-memoria-errores.md) con la tarea real y tres consultas individuales. «Rutas de gobierno» recupera ERR-008 de WP-039/H1 y «permiso ejecutable» recupera ERR-009 de WP-039/H2. «Calcular una media» devuelve una lista vacía. Se exige cero omisiones. Los tres métodos de unittest del manual 16 comprueban las rutas de gobierno, las transiciones de permiso en ambos sentidos y el ejecutable nuevo.

El [selector](20-regresiones-automaticas.md) recibe WP, riesgo y cambios en modo `ejecutar`. Coordinación conserva fuera de la candidata las entradas, salida efectiva y código de cada control, incluida la respuesta a la consulta del encargo, mediante el registro del ensayo o la reproducción de las invocaciones individuales sobre las mismas fuentes. Registra por separado el dictamen histórico. Incluso si termina con código 1 por falta de cobertura, las pruebas directas acreditadas pueden cubrir los huecos en esa revisión. Cada posición, numerada desde 1, se vincula a su ruta exacta. Una regresión seleccionada fallida u omitida bloquea la presentación.

| Código | Estado | Acción de coordinación |
|---|---|---|
| 0 | `apto` | Presentar esta revisión a los controles posteriores, con los recibos y el dictamen original. |
| 1 | `pendiente` | Completar las pruebas de las rutas pendientes, desglosar una consulta con omisiones o investigar la regresión. |
| 2 | `invalido` | Revisar invocación, distribución, identidades, formatos y huellas. Fijar de nuevo el expediente si cambian los bytes. |

Para contrastar el límite, ensayar dos rutas desconocidas, primero sin recibo, después con una sola ruta acreditada y finalmente con ambas. Solo el último expediente permite presentar si las demás comprobaciones pasan. Una revisión nueva requiere sus propios bytes, pruebas y ancla.
