[← Manual](MANUAL.md)

# 17 — Descubrimiento de funciones existentes

El coordinador puede buscar una operación Python antes de programarla. La
herramienta localiza definiciones y llamadas directas por lectura del código.
Las candidatas merecen inspección. La decisión de reutilizar, adaptar o crear
corresponde a una etapa posterior.

## Dos ejemplos desde la raíz de la FDA

```bash
python3 -I -B scripts/descubrir.py WP-029 tests/descubrimiento/ejemplo < docs/manual/ejemplos/descubrimiento.json
python3 -I -B scripts/descubrir.py WP-029 scripts tests/regresiones < docs/manual/ejemplos/descubrimiento-fda.json
```

**Calcular la media.** La [consulta](ejemplos/descubrimiento.json) encuentra
primero [centro](../../tests/descubrimiento/ejemplo/calculos.py), aunque su
nombre no contiene «media». Divide la suma por la longitud de los mismos
valores. Se usa con el alias `resumir` en el [informe](../../tests/descubrimiento/ejemplo/informe.py)
y tiene una [prueba](../../tests/descubrimiento/ejemplo/pruebas/caso.py).
El segundo resultado, `media`, solo coincide por nombre y reconoce formatos
multimedia. Incluso con el primero hay que comprobar el comportamiento ante
una lista vacía. Aquí se produce un error deliberado.

**Validar el catálogo.** La [segunda consulta](ejemplos/descubrimiento-fda.json)
localiza `validar_catalogo` en la [biblioteca](../../scripts/regresiones.py),
la llamada desde `seleccionar` y referencias a través de `r.validar_catalogo`
en las [pruebas](../../tests/regresiones/test_regresiones.py). Estas referencias
ayudan a entender qué se exige hoy. La consulta no ejecuta las pruebas.

## Uso en una entrega autorizada

1. Al contrastar el borrador según el [manual 09](09-piloto-supervisado.md),
   consultar también la [memoria de errores](16-memoria-errores.md). Fijar
   versión de origen y directorios de implementación y pruebas permitidos.
2. Trabajar en una copia estable, saneada, aislada y de solo lectura, sin
   secretos, credenciales, configuraciones privadas ni red. Usar Python 3.11
   y una versión de confianza de la herramienta y sus dependencias de FDA
   (`memoria_errores` y `coste_fases`). En otro destino autorizado, ejecutar
   desde su raíz con la ruta absoluta al script de la FDA de confianza.
   Ninguna fuente descubierta se carga como módulo para analizarla.
3. Pasar como argumentos el WP y los directorios relativos. Enviar por
   stdin JSON UTF-8 de hasta 16 384 bytes, sin claves repetidas ni extras.
   Ejemplo para un WP que autorice `src` y `tests` en una copia saneada.

```bash
python3 -I -B /ruta/fda/scripts/descubrir.py WP-900 src tests <<'JSON'
{"version":1,"wp":"WP-900","tarea":"Calcular la media"}
JSON
```

4. Usar una frase breve de hasta 2 000 caracteres. Para otras operaciones,
   probar el nombre o sus palabras clave, por ejemplo «validar catálogo».
   Abrir las referencias en la misma revisión. Registrar candidatas, motivos,
   usos, pruebas y límites en la [plantilla](../../work-packages/_TEMPLATE.md).
   Mantener nombres, rutas y evidencia en el destino. La invocación se hace
   al preparar el WP. No hay un servicio en segundo plano ni índice persistente.

## Lectura del resultado

- Salida 0 con `revisar` o `sin_coincidencias`. Revisar `raices`, número de
  `archivos` Python y `entradas_excluidas` (cada directorio excluido cuenta
  una vez). Una búsqueda vacía no demuestra que la función no exista.
- Las pistas, por prioridad, son división directa de `sum(x)` por `len(x)`,
  documentación de la función y nombre. Para la media se equiparan media,
  promedio, mean, fmean y average. En las demás consultas se buscan todas
  las palabras significativas del texto juntas en el conjunto de palabras
  de cada nombre o de cada descripción, sin exigir orden. Se ignoran
  mayúsculas y acentos de vocales. Los empates se ordenan por ruta y línea.
- Se muestran hasta cinco resultados y diez líneas distintas por categoría
  y función. Revisar `omitidos`, `usos_omitidos` y `pruebas_omitidas`.
  Acotar los directorios o reformular si faltan resultados. Cada ubicación
  corresponde a la línea del archivo, empezando en 1.
- Una definición repetida o reasignada puede marcarse como
  `definicion_ambigua` y quedar sin referencias. Se buscan llamadas locales
  e importaciones explícitas de módulo, incluidos alias. Se ignora una
  referencia abreviada si varios módulos tienen el mismo nombre. Se clasifican
  como pruebas los archivos `test_*.py`, `*_test.py` o bajo `pruebas`.
- Salida 2 ante entrada inválida, raíz incorrecta, ausencia de fuentes, enlace
  simbólico encontrado, límites excedidos, fallo de lectura o sintaxis dañada.
  Sin lista parcial. Verificar los datos y la versión de Python antes de repetir.

## Límites de cobertura

De uno a ocho directorios sin solapamiento, de hasta doce componentes, bajo
`app`, `backend`, `lib`, `packages`, `python`, `scripts`, `services`, `src` o
`tests`. Componentes y nombres base de hasta cien caracteres ASCII, letras,
dígitos, guion bajo y guion interior. Solo archivos regulares .py UTF-8 de un
enlace. Se excluyen ocultos y nombres reservados en el [script](../../scripts/descubrir.py),
como vendor, venv, secrets y settings. El filtro no sustituye al saneamiento.
Máximo 5 000 entradas, 24 componentes, 400 archivos, 256 000 bytes por archivo
y 4 000 000 en total.

Se buscan funciones de módulo, incluidas las asíncronas, salvo nombres de
prueba con prefijo `test_`. Quedan fuera métodos como candidatos, llamadas
dinámicas, funciones anidadas como candidatas, comprensiones como lugares de
llamada y otros lenguajes. El análisis aproximado no reproduce el entorno de
importación, decoradores ni todos los cambios de ámbito. Un cálculo dentro
de otra operación puede dar un falso positivo. Revisar la implementación,
sus condiciones de uso y la cobertura real antes de tomar una decisión.

## Descubrir un paquete de primer nivel

Desde la raíz de la FDA, este ejemplo crea una copia temporal y localiza `media` en `paquete_demo/calculos.py:1` sin importar el módulo.

```bash
(
  set -eu
  fda=$PWD
  cd "$(mktemp -d)"
  mkdir paquete_demo
  printf 'def media(xs):\n    return sum(xs) / len(xs)\n' > paquete_demo/calculos.py
  printf '%s\n' '{"version":1,"wp":"WP-035","tarea":"Calcular la media"}' |
    python3 -IB "$fda/scripts/descubrir.py" WP-035 paquete_demo --paquete paquete_demo
)
```

Coordinación concede el permiso con un único sufijo `--paquete NOMBRE`. El directorio debe figurar una vez entre las raíces con su grafía literal. Su nombre debe ser un identificador ASCII de hasta 100 caracteres, ajeno a las palabras reservadas y contextuales de Python 3.11, las raíces históricas y los nombres excluidos. El JSON y las importaciones son datos. Las referencias son indicios estáticos que requieren cotejo con las fuentes.

Se admiten de 1 a 8 raíces, hasta 12 componentes por raíz y profundidad 24. El inventario admite 5000 entradas, 400 fuentes, 256000 bytes por archivo y 4000000 en total. La consulta admite 16384 bytes. Una opción mal situada, un alias de mayúsculas, un solapamiento, un enlace simbólico encontrado o una fuente con varios enlaces físicos produce código 2 sin JSON. Una búsqueda válida devuelve 0, incluso sin coincidencias.
