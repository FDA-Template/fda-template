[← Manual](MANUAL.md)

# 18 — Comprobar la reutilización antes de programar

El coordinador identifica el comportamiento que se necesita, busca lo que
ya existe y justifica una decisión en el [WP](../../work-packages/_TEMPLATE.md).
El revisor contrasta las afirmaciones con las fuentes y las pruebas. La
[herramienta local](../../scripts/reutilizacion.py) comprueba la coherencia
de la propuesta. No deduce los requisitos de negocio ni ejecuta las funciones.

## Dos decisiones sobre casos concretos

| Necesidad | Qué existe | Plan |
|---|---|---|
| Mostrar una media con dos decimales | [centro](../../tests/descubrimiento/ejemplo/calculos.py#L4) calcula sin redondear y rechaza listas vacías. La función media trata archivos. | **Ampliar** mediante un adaptador que llama a centro. Redondear solo en el nuevo informe. Conservar la precisión de [indicador](../../tests/descubrimiento/ejemplo/informe.py#L4). |
| Comprobar identificadores y referencias del catálogo de regresiones | [validar_catalogo](../../scripts/regresiones.py#L54) ya hace la comprobación y hay [pruebas](../../tests/regresiones/test_regresiones.py#L67). | **Reutilizar** directamente, sin un segundo validador. |

Desde la raíz de la FDA con Python 3.11 se pueden reproducir las dos revisiones.

```bash
python3 -I -B scripts/reutilizacion.py WP-030 revisar tests/descubrimiento/ejemplo < docs/manual/ejemplos/reutilizacion-media.json
python3 -I -B scripts/reutilizacion.py WP-030 revisar scripts tests/regresiones < docs/manual/ejemplos/reutilizacion-fda.json
```

El [plan de la media](ejemplos/reutilizacion-media.json) identifica la
diferencia en `redondeo`. Si se propone reutilizar sin adaptar, queda
`contrato_distinto`. Si se pide devolver cero con una lista vacía, revisar
también el contrato de errores. El [plan del catálogo](ejemplos/reutilizacion-fda.json)
no declara diferencias. Son ejercicios de planificación. Ninguno altera el
comportamiento actual.

## Procedimiento para una nueva tarea

1. Consultar la [memoria](16-memoria-errores.md). Fijar objetivo, WP, revisión
   de origen y directorios autorizados. Usar la copia estable, local, aislada,
   saneada y sin credenciales del [manual 17](17-descubrimiento.md). Mantener
   el plan, las referencias y los datos de producto en su destino.
2. **Preparar.** Especificar el WP también en el JSON. Usar una tarea breve
   para la búsqueda. Describir seis aspectos con etiquetas acordadas, iguales
   cuando signifiquen lo mismo. Por ejemplo, para reproducir el primer caso:

```bash
python3 -I -B scripts/reutilizacion.py WP-030 preparar tests/descubrimiento/ejemplo <<'JSON'
{"version":1,"wp":"WP-030","tarea":"Calcular la media","requisitos":{"entradas":"lista_numerica","salida":"media_aritmetica","vacios":"error","redondeo":"dos_decimales","errores":"ValueError","efectos":"ninguno"}}
JSON
```

3. Leer cada archivo, sus usos y pruebas. Copiar la huella y las claves de
   candidatas obtenidas en un plan como los ejemplos. La clave es ruta y línea
   de definición. Conservar los cuatro campos iniciales. Valorar cada opción
   y completar la justificación antes de elegir.
4. **Revisar.** Ejecutar como en los ejemplos con el WP, las mismas raíces y
   el JSON completo por entrada estándar. Incluir en la ficha del WP la decisión,
   referencia, compatibilidad, pruebas y dudas. Si cambia el objetivo o el
   código relevante, volver a preparar y contrastar el plan. Revisar la evidencia
   al cerrar. Para otro lenguaje o fuera de cobertura, hacer el contraste manual
   y anotar qué se pudo verificar.

### Cómo elegir

| Opción | Qué se debe acreditar |
|---|---|
| `reutilizar` | La elegida es aplicable y coincide en los seis aspectos. |
| `ampliar` | Hay una diferencia concreta, ninguna candidata aplicable encaja directamente y se explica cómo conservar usos anteriores. Puede bastar un adaptador. |
| `extraer` | Existe lógica compartida con necesidades distintas, dos o más consumidores identificados y una estrategia para preservar los usos. Revisar si ya hay una opción directa. |
| `crear` | Sin elegida ni opción aplicable. Justificar cada descarte y documentar un contraste adicional, incluso con cero coincidencias. Por ejemplo, revisar términos alternativos, otros módulos y límites de la búsqueda. |

### Qué declarar en el JSON

- Entrada UTF-8 de hasta 65 536 bytes. Sin claves repetidas ni adicionales.
  Versión entera 1, WP de tres cifras, tarea de hasta 2 000 caracteres y
  `requisitos` con `entradas`, `salida`, `vacios`, `redondeo`, `errores` y
  `efectos`. Usar etiquetas de hasta 64 caracteres ASCII alfanuméricos, con
  punto, guion o guion bajo después del primero. Usar `no_aplica` cuando
  proceda. La comparación es literal, incluidas las mayúsculas.
- Para revisar añadir `huella`, `evaluaciones`, `opcion`, `elegida`, `motivo`,
  `alternativa`, `prueba_prevista`, `preservar`, `consumidores` y `contraste`.
  La elegida usa la clave de la candidata o `null` al crear. Consumidores
  es una lista de hasta veinte etiquetas, vacía salvo al extraer. Se ignoran
  mayúsculas y diferencias entre separadores al contar identificadores.
  Usar `null` en textos opcionales sin valor. Máximo 600 caracteres por texto.
- En `evaluaciones` incluir por clave una ficha con `relacion`, `motivo`,
  `observado` y `prueba`. Marcar `ajena` solo si realiza otra operación,
  motivarlo y dejar los dos últimos campos en `null`. Para `aplicable` o
  `incompatible`, aportar los seis valores observados y una referencia de
  prueba devuelta para esa función. Ante incertidumbre usar `null` en el
  aspecto o la prueba correspondiente. Una incompatibilidad debe identificar
  al menos una diferencia y explicar por qué tampoco conviene adaptar.

## Cómo interpretar las salidas

- **0** indica preparación completada o plan `coherente`. En preparación,
  leer también `pendientes`. La revisión repite la búsqueda y verifica una
  huella del WP, la consulta, los requisitos, raíces, resultados y textos de
  las fuentes citadas. Sin resultados abarca todas las fuentes analizadas.
  La huella detecta cambios y no autentica al autor ni sustituye la revisión Git.
- **1** indica plan `pendiente`. Resolver cada motivo. Si hay una referencia
  ambigua o resultados truncados, precisar el alcance y revisar las omisiones.
  Ante una prueba ausente, confirmar cobertura o proponer en el WP una prueba
  de caracterización. Con una búsqueda desactualizada revisar de nuevo las
  candidatas antes de cambiar la huella.
- **2** indica datos, alcance o referencias inválidos. Corregir la entrada
  antes de repetir. No interpretar un fallo como permiso para crear.

Una llamada desde una prueba no demuestra que esa prueba cubra cada condición.
Comprobar el significado de las etiquetas, la independencia de los consumidores,
el motivo del descarte y el efecto sobre los usos actuales. Un resultado
coherente no autoriza a programar, gastar ni fusionar. Se mantienen los
límites del [piloto supervisado](09-piloto-supervisado.md).

## Preparar y revisar con permiso de paquete

Desde la raíz de la FDA, este ejemplo toma los requisitos del plan de media y prepara una búsqueda nueva sobre una copia temporal.

```bash
(
  set -eu
  fda=$PWD
  cd "$(mktemp -d)"
  mkdir paquete_demo
  printf 'def media(xs):\n    return sum(xs) / len(xs)\n' > paquete_demo/calculos.py
  printf 'from paquete_demo.calculos import media\ndef test_media(): assert media([1]) == 1\n' > paquete_demo/test_media.py
  python3 -IB -c 'import json, sys; p=json.load(sys.stdin); print(json.dumps(dict(version=1, wp="WP-035", tarea="Calcular la media", requisitos=p["requisitos"])))' < "$fda/docs/manual/ejemplos/reutilizacion-media.json" |
    python3 -IB "$fda/scripts/reutilizacion.py" WP-035 preparar paquete_demo --paquete paquete_demo
)
```

La ficha debe citar `paquete_demo/calculos.py:1` y `paquete_demo/test_media.py:2`. Para revisar el plan completo se usa `revisar` con las mismas raíces y el mismo sufijo final. La huella vincula las raíces ordenadas y, al conceder el permiso, añade `{"paquete":"paquete_demo"}` al material histórico. Una huella coincidente acredita la correspondencia con ese material. La adecuación de la función exige comprobar el contrato y las referencias.

Si un ejemplo con huella antigua devuelve `actualizar_busqueda`, hay que ejecutar `preparar` de nuevo, cotejar candidatas, usos y pruebas con los archivos y revisar las evaluaciones antes de incorporar la huella al plan. Nunca se debe sustituir la huella sin esa revisión. La entrada admite 65536 bytes y hasta ocho raíces con los límites de inventario del descubrimiento. La preparación válida o revisión coherente devuelve 0, una revisión pendiente devuelve 1 y una entrada o alcance inválidos devuelven 2 sin JSON.
