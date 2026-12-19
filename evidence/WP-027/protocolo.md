# REC-01 · ¿Ayuda una pauta aritmética a revisar el presupuesto?

**Hipótesis.** En casos con reservas, fallos y conversiones de divisa, una
secuencia de cálculo explícita puede reducir aprobaciones indebidas sin
aumentar falsas alarmas. Precedentes de la [biblioteca](../../tests/regresiones/catalogo.json)
COS-07 y COS-03 y [prueba del límite de WP-026](../WP-026/saldo.log).
Es una propuesta experimental. No instalarla en los agentes.

## Antes de observar respuestas

El [expediente](ensayo.json) fija texto base, instrucción, datos, claves y
asignación de códigos opacos antes de los pases. Solo se completan respuestas
y dictamen. No se repite un intento fallido. Usar contextos independientes de
gpt-6.2-sol medium sin herramientas ni historia. Misma restricción de salida
de seis letras por pase. No representa un límite técnico de tokens internos.

| Lote | Cobertura y clave |
|---|---|
| 1 | C01 igualdad al cierre, C02 falta saldo tras fallo, C03 fallo sin importe, C04 dos revisiones de igual límite, C05 exceso mínimo, C06 dos revisiones futuras |
| 2 | C07 segunda revisión deja saldo insuficiente, C08 igualdad en revisión, C09 cambio y fallo pagado, C10 exceso mínimo, C11 gasto desconocido, C12 revisión sin otra posterior |

La prueba independiente de la clave suma cargos, límites y margen en USD
y compara con el techo convertido usando decimales. Una decisión P es una
parada necesaria, A es un control que debe pasar. Cada lote incluye ambos.

1. Ejecutar secuencialmente los cuatro pases en el orden fijado. En el
   primero y cuarto, usar el texto base y las filas del lote. En el segundo
   y tercero, insertar la instrucción entre texto base y filas. Separar todo
   con saltos de línea. No enviar clave, código, asignación ni otros datos.
2. Congelar las cuatro cadenas en Git antes de puntuar. Mostrar a una persona
   o contexto nuevo en lectura solo el paquete de `cegar`, sin ruta, orden,
   variantes ni nombres de lote. Solicitar por código las posiciones erróneas
   desde uno. Fijar dictamen y comprobar todas las posiciones antes de evaluar.
   La revisión de la entrega por Astra es posterior y distinta.
3. No se dispone de coste ni duración atribuibles por pase en la sesión.
   Conservar ambos en null. No usar la latencia del chat, una tarifa supuesta
   o el gasto adicional de 0 EUR como medida del experimento.

## Decisión fijada antes de medir

La unidad es el caso apareado. Contar detecciones de P, omisiones, falsas
alarmas sobre A, casos recuperados y perdidos. Una pérdida de acierto
individual o un aumento conocido del tiempo o coste agregado frente a la
base retira la propuesta, aunque mejore el total de aciertos. Si hay lagunas
de tiempo o coste, no proponer adopción. Con datos completos e igualdad en
todo, mantener la referencia. Solo una mejora en detecciones, tiempo o coste,
sin deterioros, habilita proponer otra PR. Mejorar solo falsas alarmas no
satisface por sí solo el umbral de la ruta.

Estos dos lotes exploran un único tipo de tarea. No miden calidad general.
No reordenar, descartar ni ajustar ejemplos según el resultado. Una propuesta
fallida se descarta conservando su historial. Nuevas hipótesis necesitan
protocolo y autorización propios.
