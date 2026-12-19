[← Manual](MANUAL.md)

# 15 — Aprender de una comparación ciega

**Qué decide el operador.** Si un fallo se repite, se puede ensayar una
instrucción breve para evitarlo. Primero se identifica el fallo y una forma
de comprobarlo. Se compara la misma tarea con y sin esa instrucción. La
instrucción solo se propone para otra PR si aporta una ventaja medible sin
sacrificar los demás criterios acordados. Nunca se instala automáticamente.

En el [primer ejercicio](../../evidence/WP-027/protocolo.md), añadir una pauta
de cálculo no cambió ninguna decisión. Las dos variantes acertaron 12 de 12.
No había mediciones comparables de tiempo y coste. Se mantiene la práctica
actual. Un resultado negativo o inconcluso también sirve para decidir.

## Preparar el experimento

1. Vincular una hipótesis a un incidente, una prueba de la
   [biblioteca](13-biblioteca-regresiones.md) o una dificultad observada.
   Precisar qué se espera mejorar, cuándo retirar la propuesta y cómo volver
   a la referencia. Acordar presupuesto, participantes y datos admisibles.
2. En un WP autorizado, usar como plantilla el
   [expediente de REC-01](../../evidence/WP-027/ensayo.json). Crear una copia
   con otro WP y propuesta. Vaciar respuestas, tiempos, importes y dictamen
   a `null`. Reemplazar textos, casos, claves y códigos. Versionar antes del
   primer pase. Verificar la clave por una vía independiente y conservarla
   fuera del contexto de los participantes.
3. Preparar dos lotes distintos con igual número de casos. Cada caso se
   presenta una vez por variante. Incluir tanto situaciones que exigen parar
   como controles que deben pasar. Identificar con antelación los criterios
   binarios. La herramienta admite decisiones de aceptar o parar. Una tarea
   de valoración abierta necesita otro método de evaluación.
4. Usar cuatro contextos nuevos y la misma configuración. En el primer lote
   ejecutar base y después nueva. En el segundo, nueva y después base.
   La única diferencia dentro de cada pareja es añadir `instruccion` al texto
   `base` antes de las mismas filas. Mantener el modelo, esfuerzo, límite,
   herramientas y condiciones. Conservar también los intentos fallidos.
   Si el pase no es válido, registrar la incidencia y detener la comparación.
   No reemplazar respuestas ni repetir hasta que gane una variante.
5. Conservar respuestas y mediciones antes de puntuar. Usar
   [consumo atribuible](12-captura-consumo.md) y tiempos de la misma fuente
   y con el mismo criterio en ambos brazos. Ausente se registra como `null`.
   Las cifras ilustrativas del [ensayo de perfiles](14-seleccion-modelos.md)
   no miden estos pases.

## Separar evaluación y decisión

Desde la raíz, con Python 3.11 y el [comparador](../../scripts/aprendizaje.py),
se puede reproducir la puntuación guardada sin gastar cuota de modelos.

```bash
python3 -I -B scripts/aprendizaje.py WP-027 cegar < evidence/WP-027/ensayo.json
python3 -I -B scripts/aprendizaje.py WP-027 evaluar < evidence/WP-027/ensayo.json
```

En una comparación nueva usar el WP y la copia correspondientes. Entregar
**solo la salida de `cegar`** a quien evalúa, en contexto limpio sin acceso al
expediente. La salida contiene las letras esperadas y recibidas por código,
ordenadas por código. Pedir una lista de posiciones erróneas desde uno por
cada código, vacía si no hay errores. Guardar el dictamen antes de revelar la
asignación. `evaluar` rechaza cualquier diferencia frente a la clave.

El orden por código protege la separación solo si se asignaron identificadores
aleatorios sin significado y se ocultó la correspondencia. El resultado en
sí podría dar pistas. El programa no puede certificar qué vio el evaluador,
qué texto se envió ni la autenticidad de las mediciones. Contrastar el diff
con el protocolo previo y las evidencias del coordinador. La revisión
independiente de toda la entrega se hace después de cerrar la puntuación.

## Qué se puede decidir

Comparar caso a caso antes de leer los totales. Una detección es una parada
necesaria identificada. Una omisión es dar paso donde se debía parar. Una
falsa alarma es detener un caso válido. Los tiempos y costes se suman por
variante solo cuando están los dos valores de esa métrica.

| Resultado, en orden de prioridad | Acción |
|---|---|
| `retirar` | Se pierde algún acierto anterior o suben el tiempo o el coste comparables. Descartar la propuesta, conservar incidente y pruebas. |
| `datos_insuficientes` | Faltan tiempos o importes. Mantener la referencia. No afirmar ahorro. |
| `proponer_pr` | Mejoran detecciones, tiempo o coste, sin deterioro. Revisar la muestra y proponer una PR separada si se justifica. |
| `conservar_base` | Sin mejora suficiente. Resolver menos falsas alarmas por sí solo no alcanza el umbral adoptado en este protocolo. |

Registrar decisión, límites y siguiente paso en la evidencia existente. Si una
instrucción adoptada falla después, vincular el nuevo caso, suspender su uso
según el contrato y preparar la retirada por PR humana sin borrar historial.

## Contrato de datos

Un objeto JSON UTF-8 de hasta 2 000 000 bytes. Seguir las claves exactas del
ejemplo. La versión es el entero 1. El WP coincide con el argumento. Usar solo
datos autorizados y anónimos. Los textos de base, instrucción y caso tienen
entre 1 y 8192 caracteres con contenido. Usar etiquetas técnicas para propuesta,
modelo, esfuerzo e identificadores de caso únicos. Los dos lotes contienen
de 2 a 100 casos cada uno. La clave de cada caso es `A` o `P`.

Cada pase tiene código exclusivo de ocho dígitos en texto, lote 1 o 2, variante
`base` o `nueva`, modelo, esfuerzo y límite de caracteres igual al número de
casos de su lote. La respuesta usa una letra por caso en el mismo orden.
`ms` admite milisegundos enteros de 0 a 10¹² y `usd` texto decimal no negativo
con hasta nueve cifras enteras y doce fraccionarias. El dictamen asocia cada
código a sus posiciones erróneas sin duplicados. Los dos modos requieren los
cuatro pases completos. Antes de puntuar, usar `dictamen` en `null` únicamente
con `cegar`. Si se incluye un dictamen, ambos modos comprueban que concuerda
con las claves y las respuestas antes de emitir la salida.

La salida 0 significa que la operación solicitada fue válida. Una decisión
de retirar también devuelve 0. La salida 2 señala un expediente o dictamen
inválido. Ningún modo ejecuta modelos ni modifica el repositorio.
