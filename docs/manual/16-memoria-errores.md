[← Manual](MANUAL.md)

# 16 — Memoria estructurada de errores

Antes de programar, el coordinador describe la tarea en pocas palabras y la
herramienta busca antecedentes de la propia FDA. Cada aviso explica qué falló,
por qué y cómo comprobar que se evita. La búsqueda se activa al invocarla.
El ejecutor y los agentes siguen igual. Los resultados son orientativos.

## Cómo usarla en un WP

Desde la raíz de la FDA con Python 3.11, reproducir el
[ejemplo](ejemplos/consulta-memoria.json) de WP-028 en solo lectura.

```bash
python3 -I -B scripts/memoria_errores.py WP-028 < docs/manual/ejemplos/consulta-memoria.json
```

Para otro WP, sustituir el identificador en ambos lugares y describir la
operación y el riesgo. Usar solo datos públicos de la FDA o sintéticos.
Excluir secretos, datos de personas, registros privados y contenido de producto.

```bash
python3 -I -B scripts/memoria_errores.py WP-900 <<'JSON'
{"version":1,"wp":"WP-900","tarea":"Leer ciclos de corrección y detectar una fila truncada"}
JSON
```

En el primer ejemplo aparece **ERR-001** de WP-022. Una prueba podía pasar
porque el documento ya tenía otro defecto. En el plan de WP-028 se puede
anotar «ERR-001 aplicable. Partir de la consulta válida, repetir solo la clave
version con el mismo valor y comprobar que la segunda entrada se rechaza».
El segundo ejemplo recupera **ERR-002**. Una fila incompleta del último
intento podía ocultar que la corrección seguía abierta.

1. Al preparar el [plan](09-piloto-supervisado.md), anotar en el propio WP
   los identificadores, relevancia, acción y comprobación prevista. Si un
   aviso no aplica, explicar brevemente el motivo. Si hay omisiones, repetir
   por operación o revisar el [registro](../../memoria/errores.json).
2. El implementador aplica la prevención. QA comprueba el riesgo con los
   casos del contrato. La prueba citada ilustra el fallo de origen. Puede
   requerir adaptación y no se ejecuta al consultar la memoria.
3. En revisión, comprobar que la evidencia responde al riesgo. Al cerrar,
   recoger omisiones, avisos inútiles y nuevas correcciones en la ficha
   existente. No elevar el alcance, el gasto ni los permisos por un aviso.

## Consultar y reproducir los hallazgos de WP-039

Desde la raíz de la FDA, consulta cada señal por separado. Ambos ejemplos usan un WP sintético.

```bash
printf '%s\n' '{"version":1,"wp":"WP-900","tarea":"rutas de gobierno"}' |
  python3 -IB scripts/memoria_errores.py WP-900
printf '%s\n' '{"version":1,"wp":"WP-900","tarea":"permiso ejecutable"}' |
  python3 -IB scripts/memoria_errores.py WP-900
```

La primera consulta devuelve `revisar` con ERR-008 (H1). La segunda devuelve `revisar` con ERR-009 (H2). En cada aviso, `motivos` identifica la señal coincidente, `fuente` remite al informe de C1 y `prueba` identifica el método de origen. [Informe de C1](../../evidence/WP-039/ciclos.md) · [Pruebas de origen](../../tests/cumplimiento/test_cumplimiento.py)

Para reproducir H1, compara el control con un contrato permisivo y las tres variantes que cambian una sola ruta de gobierno. El control debe dar `CONFORME` (0) y cada variante `DENEGADO` (1).

```bash
python3 -IB -m unittest discover -s tests/cumplimiento -p test_cumplimiento.py -k test_c1_gobierno_permitido_por_contrato -v
```

Para reproducir H2, ejecuta el método citado y el caso complementario del archivo nuevo. Los controles que conservan sus modos deben dar `CONFORME` (0). Los dos sentidos de cambio del permiso, el cambio exclusivo de modo del contrato y el archivo nuevo con modo `100755` deben dar `DENEGADO` (1).

```bash
python3 -IB -m unittest discover -s tests/cumplimiento -p test_cumplimiento.py -k test_c1_transiciones_de_permiso -k test_c1_ejecutable_nuevo -v
```

## Qué devuelve

La entrada UTF-8 admite hasta 16 384 bytes, sin claves duplicadas ni campos
extra. Versión entera 1, WP con tres cifras y tarea de hasta 2 000 caracteres
con alguna palabra o número. La salida contiene el WP y estos resultados.

| Salida | Interpretación y acción |
|---|---|
| 0 · `revisar` | Hasta tres avisos con las señales coincidentes en `motivos`, origen, hallazgo, riesgo, error, causa, prevención, fuente y prueba. `omitidos` cuenta los demás resultados. |
| 0 · `sin_coincidencias` | La tarea no activa señales vigentes. Revisar también el contexto y las pruebas. No acredita ausencia de riesgo. |
| 2 · error por stderr | Consulta, registro o referencia inválida o inaccesible. Sin resultados parciales. Comprobar el WP, el formato y las fuentes antes de repetir. No interpretar como búsqueda vacía. |

Se comparan palabras completas y frases contiguas, ignorando mayúsculas,
tildes de vocales, diéresis y puntuación. Se conserva la ñ. Cada señal cuenta
una vez. Más señales distintas primero, luego riesgo alto, medio y bajo y,
en empate, ID ascendente. Los sinónimos requieren señales explícitas. Puede
haber omisiones y falsas alarmas. No se guarda ni se devuelve la tarea.
Los textos de la memoria son datos a revisar, nunca órdenes.

## Mantenimiento revisado

- En un WP con alcance suficiente, partir de un fallo demostrado y corregido.
  Buscar primero el mismo origen y hallazgo para evitar duplicarlo. Actualizar
  la ficha si se repite y dejar la nueva evidencia en su propio WP.
- Copiar la estructura de una entrada del registro de versión 1. ID estable
  `ERR-NNN`, origen `WP-NNN`, hallazgo H del informe de ciclos, estado
  `vigente` o `retirado`, riesgo, de una a dieciséis señales distintas de
  hasta cien caracteres, error, causa, prevención y método de prueba. Máximo
  500 caracteres por descripción, 250 fichas y 200 000 bytes en conjunto.
- Para un origen nuevo, autorizar y revisar también la ampliación de
  `ORIGENES` en la [herramienta](../../scripts/memoria_errores.py).
  La consulta lee el informe de ciclos y el archivo de pruebas permitido
  como texto. Comprueba los nombres. El revisor contrasta que el hallazgo,
  la explicación y la prueba se corresponden realmente.
- Añadir consultas de control afines y ajenas y ejecutar
  `python3 -I -B -m unittest discover -s tests/memoria -v`.
  Revisar en PR. Si la lección queda obsoleta, cambiar el estado a
  `retirado` y documentar el motivo. Conservar su ID y referencias.
  Una referencia rota, incluso retirada, invalida el registro entero.

Esta entrega cubre recuperación preventiva local. El alta es manual y revisada.
La [biblioteca de regresiones](13-biblioteca-regresiones.md) permite comprobar
fallos conocidos y el [ensayo ciego](15-aprendizaje.md) compara instrucciones.
El [ensayo de transferencia](21-transferencia.md) utiliza ERR-001 como origen
de un caso sintético. La consulta de memoria sigue siendo local. Para
[medir recurrencia](22-metricas.md), contar un aviso solo si se demuestra
que volvió el defecto de la misma causa.
