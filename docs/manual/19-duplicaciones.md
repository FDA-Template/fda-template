[← Manual](MANUAL.md)

# 19 — Detectar duplicaciones en cada cambio

Al verificar un WP, la [herramienta local](../../scripts/duplicaciones.py)
compara el código Python de dos commits y localiza funciones cuya estructura
aparece más veces. Sirve para detectar que una implementación ha acabado
copiando una operación que el [plan](18-reutilizacion.md) proponía reutilizar.

## Cómo incorporarlo a una entrega

1. Desde una copia Git completa, de confianza, saneada, sin credenciales ni
   acceso a red, fijar el SHA de origen del WP y los directorios permitidos.
   Incluir los módulos de origen y los de destino. Mantener todo en el
   repositorio del encargo. No analizar rutas con secretos ni datos privados.
2. En la [plantilla](../../work-packages/_TEMPLATE.md) incluir el comando
   con los valores reales antes de aprobar el WP. Para otro repositorio usar
   la ruta absoluta al script de la FDA de confianza y ejecutar desde la raíz
   del destino. Conservar junto al script sus módulos de apoyo de la FDA.
3. Tras confirmar el cambio en Git, ejecutar la batería de verificación.
   El comando analiza automáticamente todas las funciones elegibles dentro
   de esas raíces. Usar la misma base al verificar cada corrección. La
   referencia HEAD se resuelve una vez. Los cambios sin confirmar quedan
   fuera, incluidos los preparados para el siguiente commit.
4. QA guarda la salida y el código de retorno. Antes de publicar, comprobar
   que se revisó el código de la candidata actual. Si cambió el código,
   repetir. Revisar cada coincidencia con el autor y dejar la decisión en la
   evidencia del WP. No se instala ningún proceso en segundo plano, hook ni
   control de GitHub.

Ejemplo de verificación del cambio de WP-031 desde su base. Si se ejecuta en
otro HEAD el resultado corresponde a esa revisión, no al cierre histórico.

```bash
python3 -I -B scripts/duplicaciones.py WP-031 784d1f20b584b459011b81a1e8773119bea7b9ce HEAD scripts
```

## Ejemplo histórico reproducible

```bash
python3 -I -B scripts/duplicaciones.py WP-031 ce68a6ad95a55029e0ac751e8a68abd5c8f9d0f0 43ef163ec12059ad4a7f3e2768281e20b6e30b96 scripts
```

Entre las PR 92 y 93, una comparación pasó de una a dos apariciones. Las
funciones `objeto` de [diagnóstico](../../scripts/diagnostico.py#L19)
y [regresiones](../../scripts/regresiones.py#L31) construyen un diccionario
y comparan dos longitudes para detectar claves repetidas. La segunda invierte
los operandos de la igualdad. Revisar el manejo del error y las dependencias
antes de compartir implementación. El aviso no modifica esas funciones.

## Cómo interpretar un aviso

| Tipo | Qué coincide |
|---|---|
| `exacta` | Árbol sintáctico de la función, incluido el nombre, sin posiciones, comentarios, formato ni documentación inicial. |
| `renombrada` | Estructura tras normalizar nombre de función y, en ámbitos simples, parámetros y variables locales. |
| `igualdad_invertida` | Indicio adicional al ordenar comparaciones de igualdad entre dos llamadas simples a len sobre identificadores. Revisar posibles efectos del orden de evaluación. |

Ambas ubicaciones se refieren a la candidata. Se emparejan primero las
apariciones conservadas por archivo y nombre, después las copias trasladadas
y las variantes renombradas. Si una estructura ya aparecía dos veces y pasa
a tres, solo se avisa de una aparición adicional. Si las dos son nuevas, la
primera sirve de referencia. Los términos original y nueva son orientativos
cuando hay varios traslados. La herramienta no determina autoría ni intención.

- **Salida 0** con `sin_avisos` o `revisar`. Revisar los SHA, las raíces, la
  cantidad de archivos y funciones analizados, entradas excluidas y funciones
  triviales. Hasta veinte avisos por informe. Si `omitidos` es positivo,
  completar la revisión manualmente o acotar manteniendo los dos lados.
- **Salida 2** si la revisión es inválida, la base no es antecesora, no hay
  fuentes elegibles en ninguna de las dos versiones para una raíz, se supera
  un límite o falla la lectura o el análisis. No hay un resultado parcial.
- Registrar si corresponde reutilizar, adaptar, extraer o conservar por un
  motivo concreto. Si una corrección excede el alcance, elevarla por separado.
  Revisar las dos funciones y sus pruebas. Los avisos son consultivos.

## Cobertura y medición

Se comparan funciones completas de módulo y métodos directos de clases de
módulo, también asíncronos. No se ejecutan las fuentes. Se excluyen cuerpos
vacíos, marcadores y devoluciones o expresiones simples sin operación binaria,
booleana, comparación o condicional. Se conservan literales, operadores,
atributos, nombres externos, decoradores y argumentos por defecto. En ámbitos
complejos como funciones anidadas, comprensiones o importaciones locales se
limita el renombrado al nombre de la función. No se buscan fragmentos sueltos.
Una sustitución que mantiene la cantidad de copias puede pasar inadvertida.

Se usan las raíces y filtros del [descubrimiento](17-descubrimiento.md),
con un máximo por revisión de 5 000 entradas de Git, 400 archivos Python,
256 000 bytes por archivo y 4 000 000 en total. Solo blobs regulares UTF-8.
Rechazar enlaces y submódulos bajo esas raíces. Usar dos SHA completos de
40 caracteres hexadecimales en minúsculas o HEAD para el segundo argumento
de revisión. Trabajar con los commits presentes localmente.

```bash
python3 -I -B tests/duplicaciones/medir.py
```

En los [15 casos sintéticos](../../tests/duplicaciones/casos.json) fijados
antes de implementar, se detectaron 6 de 7 duplicaciones (85,7 %) y se
descartaron 7 de 8 coincidencias legítimas. La tasa de falsas alarmas fue
1 de 8 (12,5 %). Una media con un paso intermedio se escapó. Un descuento y
una comisión que comparten temporalmente porcentaje se señalaron pese a
tener reglas independientes. Esta muestra pequeña y dirigida no estima el
rendimiento en producto. Medir en cambios reales antes de plantear un veto.

## Comparar un paquete entre commits

Desde la raíz de la FDA, este ejemplo crea dos revisiones locales y obtiene un aviso `exacta` para `paquete_demo/copia.py`.

```bash
(
  set -eu
  fda=$PWD
  cd "$(mktemp -d)"
  git init -q --template=
  mkdir paquete_demo
  printf 'def media(xs):\n    return sum(xs) / len(xs)\n' > paquete_demo/calculos.py
  git add paquete_demo
  git -c user.name=QA -c user.email=qa@example.invalid commit -qm base
  base=$(git rev-parse HEAD)
  cp paquete_demo/calculos.py paquete_demo/copia.py
  git add paquete_demo/copia.py
  git -c user.name=QA -c user.email=qa@example.invalid commit -qm copia
  python3 -IB "$fda/scripts/duplicaciones.py" WP-035 "$base" HEAD paquete_demo --paquete paquete_demo
)
```

Solo el sufijo final concede permiso para el paquete literal en ambos commits. Cada componente existente de la raíz debe ser un árbol con grafía exacta. Una raíz puede faltar en una revisión si contiene una fuente admisible en la otra. Un padre sustituido por un enlace invalida la comparación aunque haya desaparecido el archivo solicitado.

Cada inventario admite hasta 5000 entradas, profundidad 24, 400 fuentes, 256000 bytes por archivo y 4000000 en total. El informe muestra hasta 20 avisos. `exacta` expresa coincidencia estructural según el analizador estático y requiere revisión humana. Una comparación válida devuelve 0 con o sin avisos. Una revisión, un enlace o un alcance inválidos producen código 2 sin JSON parcial.
