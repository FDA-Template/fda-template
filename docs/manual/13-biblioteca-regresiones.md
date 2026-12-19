[← Manual](MANUAL.md)

# 13 — Biblioteca de regresiones

Cuando se corrige un fallo, conservar una prueba capaz de detectarlo si vuelve.
El uso de la biblioteca es opcional. Si el WP la incluye, coordinación elige
antes de implementar qué pruebas repetir y documenta el motivo en el contrato.
QA contrasta los resultados con esa selección.

El [selector automático](20-regresiones-automaticas.md) amplía esta
biblioteca al consultar las correcciones revisadas y deduce áreas de las
rutas declaradas. La selección explícita por áreas y los recorridos de
interfaz de este capítulo se mantienen disponibles.

## Elegir las pruebas

Desde la raíz de la FDA, con un clon completo y de confianza, Python 3.11 y Git,
consultar el [selector](../../scripts/regresiones.py) sin ejecutar pruebas.

```bash
python3 -I -B scripts/regresiones.py WP-025 plan --areas diagnostico --riesgo bajo
```

Por ejemplo, un cambio al lector de ciclos debe seguir detectando una corrección
abierta aunque el registro anterior esté en verde. Buscar DIA-08, DIA-17 y
DIA-19 en el plan. Cada entrada identifica su área, la prueba y el encargo de
origen. El resultado de un plan es una previsión y no acredita ejecución.

| Riesgo declarado | Selección | Ejemplo para diagnóstico |
|---|---|---|
| bajo | Casos esenciales de cada área solicitada, incluidas las regresiones de correcciones previas | 7 casos |
| medio | Todos los casos de cada área seleccionada | 19 casos |
| alto | Si hay un área interna, ejecutar las tres áreas internas completas | 50 casos |

Elegir el nivel en función del impacto y justificarlo en el contrato. Para cambios
aislados y reversibles, empezar por la selección básica. Ampliar cuando se toquen
varias conductas. Aplicar revisión de seguridad y ampliar las regresiones ante
datos no confiables, permisos o controles. Conservar todas las obligaciones de
la [hoja de ruta](../03-hoja-de-ruta.md) y el [manual 09](09-piloto-supervisado.md).

Se pueden combinar áreas distintas separadas por espacios. `todas` se usa sola
e incluye interfaz. Los cinco casos de interfaz se incluyen juntos cuando se
selecciona `interfaz`, incluso a riesgo bajo. Pedir solo interfaz no ejecuta
pruebas internas. Un riesgo alto por sí solo no inventa la existencia de una
interfaz. Para un cambio mixto, declararla también.

| Área | Esenciales / total | Ejemplos y procedencia |
|---|---:|---|
| costes | 4 / 12 | COS-07 reserva para revisión y COS-12 clave duplicada aislada, [WP-022](../../evidence/WP-022/ciclos.md) |
| diagnostico | 7 / 19 | DIA-17 tablas con barras opcionales, DIA-18 opciones repetidas y DIA-19 ciclos truncados, [WP-023](../../evidence/WP-023/ciclos.md) |
| consumo | 11 / 19 | USO-14 a USO-19, Unicode, metadatos, importes y protección del identificador de sesión, [WP-024](../../evidence/WP-024/ciclos.md) |
| interfaz | 5 / 5 | UI-01 a UI-05, [escenarios controlados de WP-025](../../scripts/casos_interfaz.py) |

## Ejecutar y leer el resultado

Fijar en el WP el SHA de la biblioteca, la selección y sus identificadores.
Cambiar `plan` por `ejecutar` en la copia autorizada y aislada. Por ejemplo,
para comprobar el cálculo y la captura conjuntamente, usar este comando.

```bash
python3 -I -B scripts/regresiones.py WP-025 ejecutar --areas costes consumo --riesgo medio
```

El [catálogo](../../tests/regresiones/catalogo.json) referencia los métodos
originales. La planificación contrasta el inventario con las clases fijadas
en el selector mediante lectura del código. La ejecución importa esas pruebas
locales. No aceptar código de una rama sin las medidas de aislamiento del WP.
Conservar el informe JSON con el comando, revisión y código de salida en la
evidencia autorizada. Comparar los ID con el plan inicial. Repetir tras cada
corrección, además de todas las comprobaciones propias del encargo.

| Salida | Qué hacer |
|---|---|
| 0 | Distinguir `plan`, `correcta` y `ensayo_correcto`. En el último caso la interfaz se probó solo con ejemplos. |
| 1 | Revisar los ID con fallo, error u omisión. Una prueba saltada o marcada como fallo esperado no acredita corrección. |
| 2 | Corregir la selección, la configuración, el catálogo o el formato de entrada. No hay un resultado válido de ejecución. |

No se incluyen mensajes libres de error de las pruebas en el informe. Para
diagnosticar una incidencia, localizar por ID el método y repetirlo en el
entorno seguro del WP. Ningún código concede aceptación, fusión o autorización
para alterar el producto. El selector no escribe estados, activa CI ni invoca IA.

## Reutilizar los cinco recorridos de interfaz

```bash
python3 -I -B scripts/regresiones.py WP-025 plan --areas interfaz --riesgo medio
python3 -I -B scripts/regresiones.py WP-025 ejecutar --areas todas --riesgo alto --origen ensayo < tests/regresiones/ensayo.json
```

El segundo comando ejecuta toda la biblioteca e incluye el
[ensayo sintético](../../tests/regresiones/ensayo.json). El plan de interfaz
expone la preparación y el resultado esperado tras cada acción.

| ID | Acción que interesa | Regresión que debe detectar |
|---|---|---|
| UI-01 | Retener la primera respuesta y entregarla después de la nueva | Los datos antiguos sustituyen a los actuales |
| UI-02 | Forzar error, reintentar y seleccionar tras recuperar los datos | La vista queda bloqueada o permite actuar durante el fallo |
| UI-03 | Cambiar el orden de A y B y después retirar A | La selección cambia por posición o apunta a un elemento retirado |
| UI-04 | Avanzar el reloj y confirmar tras el vencimiento | Se permite o registra una operación caducada |
| UI-05 | Revocar acceso, recibir una respuesta tardía e intentar confirmar | Reaparecen datos o se registra una operación sin permiso |

Para otro WP, acordar primero que estas conductas correspondan a su contrato.
Un adaptador de confianza del destinatario debe provocar las acciones, observar
la interfaz y contrastar las escrituras con el sistema de destino, en un
entorno de pruebas autorizado. Representar las identidades ficticias por A y B.
No alimentar el verificador con su propio plan ni cambiar la etiqueta de un
ensayo para presentarlo como observación. Si una expectativa difiere del
contrato, resolverla antes de ejecutar. Registrar los casos no cubiertos.

Para una observación, proporcionar `--origen observada --revision` seguido del
SHA completo de la versión de producto probada. El objeto de entrada por stdin
debe llevar ese mismo `wp`, `origen`, `revision` y un mapa `casos` de ID a
listas de observaciones ordenadas. Para `ensayo`, omitir la opción de revisión
y mantener `revision` en null. Máximo 65 536 bytes UTF-8 sin claves repetidas.

Cada paso contiene las seis claves del ejemplo. Usar `paso` y `vista` del
vocabulario del plan, incluida la vista alternativa `anterior` cuando reaparecen
datos obsoletos. `seleccion` es A, B o null. `confirmar` y `datos_visibles`
son booleanos. `guardados` cuenta escrituras confirmadas desde el inicio del
escenario, un entero no negativo. La salida señala el primer paso y los campos
distintos, sin copiar datos de usuario. Este lector no conduce un navegador,
comprueba firmas ni autentica el origen o el SHA declarado. Contrastar la
evidencia del adaptador por separado. Los escenarios no sustituyen las pruebas
de autorización del servidor.

## Añadir un caso y medir su utilidad

1. En un WP con alcance suficiente, reproducir el problema con un control
   válido y una variante donde solo cambie la condición que lo provoca.
   Guardar la evidencia previa al arreglo y el resultado posterior.
2. Para una clase interna ya admitida, añadir un método de prueba y una entrada
   única en el catálogo, con ID estable, área, nombre de método, WP de origen
   y marca `esencial`. Conservar los ID publicados. Las correcciones C1/C2
   llevan el sufijo correspondiente en `fuente` y son esenciales. El selector
   admite hoy un solo WP por área y sus dos ciclos. Si la regresión procede
   de otro WP, incluso en la misma clase, incluir en el contrato la ampliación
   de fuentes de `SUITES` y `validar_catalogo`. Conservar los orígenes anteriores
   y probar que acepta el nuevo y rechaza uno ajeno. Una clase nueva requiere
   ampliar también el registro de clases. Actualizar recuentos, pruebas y manual.
3. Para otro escenario de interfaz, fijar los pasos esperados, el ensayo
   independiente y la alteración de una sola condición. Actualizar recuentos,
   aceptación y manual. Verificar selección básica y completa.
4. En tres entregas comparables, anotar por WP alcance, riesgo, casos previstos,
   ejecutados, omitidos, fallos conocidos detectados y escapados, ciclos,
   minutos humanos y [consumo](12-captura-consumo.md). Contrastar la mediana de
   ciclos con el objetivo de hasta uno y comprobar si se perdió detección.
   Una batería más corta no demuestra ahorro. Una muestra de tres orienta la
   decisión. La pausa de producto continúa hasta completar el paréntesis.
