[← Manual](MANUAL.md)

# 20 — Regresiones automáticas por cambio y riesgo

Una regresión ocurre cuando vuelve un fallo ya corregido. En WP-031 el detector
admitía un módulo Python inválido. La prueba que lo descubrió [falló en cuatro
variantes](../../evidence/WP-031/regresion-previa-C1.log) y
[pasó tras la corrección](../../evidence/WP-031/verificacion-C1.log). Si se
vuelve a tocar el detector, interesa repetir esa misma prueba.

## Probar el siguiente cambio

Desde la raíz de una copia de confianza de la FDA con Python 3.11 y Git,
usar el [ejemplo de cambio posterior](ejemplos/regresiones-auto.json).
Es un supuesto de planificación sobre código real. Ejecutar solo en el
aislamiento autorizado del WP, sin red ni credenciales.

```bash
python3 -I -B scripts/regresiones_auto.py WP-032 plan < docs/manual/ejemplos/regresiones-auto.json
python3 -I -B scripts/regresiones_auto.py WP-032 ejecutar < docs/manual/ejemplos/regresiones-auto.json
```

El plan lee los métodos y la evidencia sin cargar las clases de prueba. En
este ejemplo de riesgo bajo se selecciona una prueba de duplicaciones.
Al ejecutar, esa prueba comprueba un retorno fuera de función y un parámetro
repetido, tanto en la versión anterior como en la candidata. Las cuatro
variantes cuentan como un método. Verificar que aparece en ambos informes
el ID `DUP-test_c1_arbol_valido_pero_modulo_no_compilable`.

## Preparar el WP y verificar la entrega

1. Coordinación fija la revisión de la biblioteca, la lista de rutas técnicas
   previstas, el riesgo y su justificación. Proporciona un JSON como el del
   ejemplo con el WP real y conserva el plan y sus ID. El listado lo declara
   coordinación. La herramienta deduce áreas y casos al invocarla.
2. En QA comparar la lista con el diff y explicar las rutas documentales
   verificadas por otros medios. Ante nuevas rutas técnicas, ampliar el plan,
   conservar la selección original y repetir ambas cuando difieran. Registrar
   versión de código probada, entrada, salidas y códigos en las evidencias del
   WP. Repetir después de corregir. Nunca retirar una prueba para aprobar.
3. Revisar cada hueco y las obligaciones propias del contrato. Si una ruta
   carece de regla, aportar comprobación específica y resolver su cobertura
   antes de dar el plan por completo. Revisar aparte las interfaces con el
   [manual 13](13-biblioteca-regresiones.md) y observaciones autorizadas.

| Riesgo | Casos internos al reconocer alguna ruta | Ejemplo al cambiar diagnóstico |
|---|---|---|
| Bajo | Esenciales de las áreas afectadas y todas sus correcciones incorporadas | 7 de diagnóstico y 1 de duplicaciones |
| Medio | Todos los de esas áreas | 19 de diagnóstico y 1 de duplicaciones |
| Alto | Biblioteca interna completa | 50 originales y 3 incorporados |

El [mapa de impacto](../../scripts/regresiones_auto.py) usa rutas exactas.
Coste y captura activan sus respectivas áreas. Descubrimiento y diagnóstico
activan también duplicaciones, que utiliza ambos. Cada archivo de prueba
registrado activa su área. Los dos selectores afectan a todas. Consultar el
[cambio técnico de WP-032](../../tests/regresiones_auto/cambio.json) como ejemplo
de riesgo alto. El mapa es acotado y no infiere todas las dependencias de
Python. Ante impactos transversales incluir las rutas afectadas o elevar el
riesgo. Sin una sola ruta reconocida, ni siquiera el riesgo alto acredita
cobertura.

La entrada por stdin admite hasta 65 536 bytes UTF-8 y exactamente cuatro
claves sin repetir. Usar `version` entera 1, `wp` igual al argumento WP y
tres dígitos con guion, `riesgo` bajo, medio o alto y `cambios` con 1 a 100
rutas relativas de hasta 256 caracteres, distintas incluso al ignorar
mayúsculas. Separar componentes con barra. Admiten letras ASCII, números,
guion bajo y, salvo al principio, punto o guion. Las rutas se comparan como
texto. Ninguna elige un archivo que abrir ni una orden que ejecutar.

## Leer el informe

- `altas` identifica prueba, ciclo, revisiones y variantes fallidas históricas.
  `casos` indica selección y resultado individual. `excluidas` enumera las que
  quedan fuera por área o riesgo. `interfaz_aparte` identifica cinco casos
  que requieren su propio contraste.
- `sin_cobertura` señala posiciones de la lista de cambios, empezando en 1,
  sin publicar rutas desconocidas. `pendientes` enumera los ID seleccionados
  con fallo, error u omisión al ejecutar.
- Salida 0 con `plan` indica previsión. Solo `correcta` acredita que se ejecutó
  y pasó toda la selección. Salida 1 indica selección vacía, cobertura
  incompleta o prueba no satisfactoria. Salida 2 indica entrada o fuente
  inválida. Revisar la integridad de la copia antes de reintentar.

## Incorporar otra corrección

La [biblioteca original](13-biblioteca-regresiones.md) sigue disponible.
Al consultar la ampliada se comprueban las huellas SHA-256 del catálogo y
de las fuentes fijadas para [WP-029](../../evidence/WP-029/ciclos.md) y
[WP-031](../../evidence/WP-031/ciclos.md). Se cruzan los métodos `test_c1_`
con los fallos del registro previo, el éxito de la misma clase y método en
la verificación posterior y el cierre revisado de C1. El ID combina prefijo
y método. Las altas se reconstruyen en memoria en cada consulta.

Para otra fuente, conservar la reproducción antes de corregir, el resultado
posterior y la revisión del ciclo. En un WP autorizado revisar la clase y
sus dependencias, la correspondencia de los registros y las rutas de impacto.
Fijar la suite y sus huellas en el selector, demostrar el alta y repetir el
contraste en otro cambio. El lector actual admite el formato C1 de estos dos
expedientes. Un formato diferente o una segunda corrección requieren adaptar
y probar el lector. Si cambia un archivo fijado, revisar el cambio antes de
actualizar la huella. El operador decide la adopción.

No se genera código de prueba ni se habilitan suites desde la entrada.
No hay vigilancia en segundo plano, cambios de CI ni transferencia a producto.
Las huellas no sustituyen la revisión del propio selector ni el aislamiento.
