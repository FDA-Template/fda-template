[← Manual](MANUAL.md)

# 10 — Cuánto llevamos gastado y dónde

**Decisión del operador.** Basta expresar la prioridad, por ejemplo «quiero
ahorro en la preparación, revisión exigente y que se conserve margen para
corregir». Coordinación concreta los modelos y el límite en el WP, contrasta
el plan con el [manual 09](09-piloto-supervisado.md) y devuelve el acumulado
con sus lagunas. El operador puede cambiar su preferencia para la siguiente
propuesta. No se modifica un contrato en curso sin la decisión correspondiente.

**Qué está implementado.** Una herramienta local que recibe un registro preparado
por coordinación y compara escenarios. No lee sesiones, lanza modelos, modifica
su configuración, impone permisos ni detiene por sí misma al ejecutor. El modelo
que figura en el plan puede diferir del utilizado. Verificarlo en la fuente.
Solo lectura limita acciones. La lectura de contexto y la respuesta consumen
tokens, incluso cuando la revisión no solicita cambios.

Para probar qué petición recibiría cada proveedor simulado y cuándo se
detendría el proceso por saldo o discrepancias, usar el [manual 14](14-seleccion-modelos.md).
El ensayo parte de un plan sin eventos y mantiene las revisiones exigidas.

Para obtener datos automáticamente de ejecuciones con salida estructurada,
usar el [manual 12](12-captura-consumo.md). Comparte el cálculo de precios
lineales y las reglas de acumulación. Conserva los modelos de una llamada
en el mismo extracto para evitar contarla dos veces. El registro v1 de
simulación de este capítulo se mantiene independiente.

## Prueba de dos minutos

Desde la raíz, con Python 3.11 y el [ejemplo ficticio](ejemplos/coste-fases.json),
ejecutar el [calculador](../../scripts/coste_fases.py).

```bash
python3 -I -B scripts/coste_fases.py WP-900 --perfil equilibrado < docs/manual/ejemplos/coste-fases.json
```

El registro simula seis llamadas con 77 000 tokens. Hay 0,40 USD declarados
en total y 0,15 USD en implementación, incluido el intento fallido. El tipo
ilustrativo de 1,25 USD por EUR da 0,32 EUR. Con 0,10 EUR de reserva y un
techo de 0,50 EUR quedan 0,08 EUR sin reservar. No usar estos precios, tipo,
modelos o importes como datos reales.

| Perfil de ejemplo | Borrador | Revisión del plan y final | Implementación | QA |
|---|---|---|---|---|
| ahorro | base | medio | base | base |
| equilibrado | base | experto | medio | medio |
| intensivo | medio | experto | experto | medio |

Cambia `--perfil` por `ahorro` o `intensivo` para ver otro plan. Conservar
las exigencias reales del encargo, incluida la revisión Astra donde proceda.
El escenario de ahorro con un revisor inferior sirve para comparar, no para
sustituir una revisión obligatoria. El perfil equilibrado calcula 0,2192 USD
**simulados** con el volumen del ejemplo. La diferencia respecto a 0,40 USD
no demuestra ahorro. Un modelo distinto puede consumir más contexto, fallar o
necesitar otras correcciones.

## Registro por fase

1. **Antes de empezar**, copiar el ejemplo en el perímetro autorizado del WP
   destinatario. Sustituir su identificador, vaciar `eventos`, fijar techo,
   reserva restante, tipo aplicable, perfiles y tarifas. Para estimar antes
   de trabajar, usar una copia separada de un caso comparable o un volumen
   hipotético claramente marcado. Nunca mezclarlo con el registro del WP.
2. **Después de cada llamada**, añadir una fila en orden de finalización con
   el modelo usado, fase, capa funcional, resultado y consumo. Conservar el
   identificador que permite contrastar la fuente sin revelar contenido.
   Incluir coordinación, planificación, revisiones, errores, cancelaciones y
   reintentos. Si un importe ya incluye a los subagentes, anotarlo una vez,
   sin sumar sus importes individuales. Si cruza fases, usar `sin_desglose`.
   Ante tokens parciales de esa unidad usar `null`.
3. **Antes de continuar**, recalcular con el WP explícito. Comunicar el importe
   conocido, cuántas filas carecen de importe o tokens, dónde se concentra el
   gasto y cuánto falta por reservar. Contrastar próxima llamada más revisión
   y revalidación con el saldo real. Aplicar las paradas del contrato y los
   [umbrales vigentes](06-costes-y-metricas.md). Sin cobertura exigida se
   detienen las llamadas facturables. No degradar en silencio una revisión.
4. **Al cerrar**, cotejar el inventario de llamadas con la fuente, reunir
   justificantes y registrar procedencia y estado en `cost.md` según el
   [manual 06](06-costes-y-metricas.md). Explicar divergencias. Separar cuota
   de suscripción, factura adicional, infraestructura y tiempo humano. No
   computar una entrega meramente integrada como aceptada por el usuario.

## Formato del JSON v1

Se admite un único objeto UTF-8 de hasta 2 000 000 bytes. Seguir las claves
exactas del ejemplo, sin campos adicionales ni duplicados. No incluir prompts,
respuestas, secretos, nombres de personas ni identificadores privados en material
público. Las etiquetas usan hasta 64 letras ASCII, números, puntos, guiones o
guiones bajos, con primer carácter alfanumérico.

| Campo | Qué consignar |
|---|---|
| `version`, `wp`, `perfil` | Entero 1, WP con tres dígitos y perfil predeterminado. El argumento de línea solo cambia la selección de esta consulta. |
| `presupuesto_eur`, `reserva_eur` | Techo del WP y margen restante para el trabajo aún pendiente. Actualizarlo para no reservar dos veces lo ya ejecutado. |
| `usd_por_eur` | USD por 1 EUR del mes congelado. Si falta, usar `null`. No promediar meses ni trasladar el último tipo disponible. |
| `perfiles` | De 1 a 20 mapas completos con los siete nombres de fase del ejemplo. Cada valor identifica el modelo propuesto. Las revisiones siempre se proponen en lectura. |
| `tarifas` | Por modelo, tres precios en USD por millón de tokens, en orden de entrada sin caché, entrada en caché y salida. Omitir el modelo si su precio no es lineal o falta una tarifa fiable. Documentar fuente, modalidad y fecha aparte. |
| `eventos` | Lista cronológica de unidades independientes. Una lista vacía permite ver el plan, con coste pendiente. |
| `id`, `fase`, `capa`, `modelo` | Identificador único, fase del mapa, área de trabajo y modelo realmente usado. Si no se puede atribuir, usar `sin_desglose`. Para coordinación usar la fase correspondiente y capa `coordinacion`. |
| `resultado`, `ciclo` | `ok`, `fallo` o `cancelado`. Entero 0 para el intento inicial y 1 o 2 para C1 o C2. El historial de ciclos sigue en Git. |
| `tokens` | Enteros de 0 a mil millones. Entrada **incluye** caché y salida **incluye** razonamiento. Normalizar según el proveedor. Sin desglose fiable usar `null` para el bloque. |
| `usd` | Importe declarado por la fuente para esa unidad, o `null`. Nunca sustituir un dato ausente por una simulación. |

Importes y tarifas se expresan como cadenas decimales no negativas con punto,
hasta nueve enteros y doce decimales. El tipo de cambio debe ser positivo.
El programa no identifica llamadas omitidas, importes solapados con distinto
identificador ni fuentes erróneas. La conciliación humana sigue siendo necesaria.

## Interpretación y códigos de salida

- `pasos` muestra el acumulado tras cada fila. `por_fase`, `por_capa` y
  `por_modelo` son vistas alternativas del mismo gasto. No sumarlas entre sí.
  `usd_conocido` y `tokens_conocidos` son subtotales. Si falta un importe,
  `usd_total` queda en `null`. Sin cambio aplicable tampoco hay `eur_total`.
- `simulaciones_usd` recalcula todo el volumen de cada perfil por separado,
  descontando la caché de la entrada ordinaria. Si faltan tokens, fase o tarifa,
  si no hay eventos o si una entrada supera 272 000 tokens, el escenario queda
  en `null`. Es un límite conservador del ejemplo. No modela escalones,
  escrituras de caché, herramientas, descuentos, cuotas o impuestos.
- **0 · dentro** significa que los importes facilitados más la reserva caben
  en el techo, incluso en igualdad exacta. La cobertura de tokens se consulta
  aparte. No implica saldo libre, autorización de gasto, APTO ni cierre.
- **2 · entrada inválida** requiere corregir el registro o la invocación.
- **3 · incompleto o exceso** requiere revisar los datos o el presupuesto.
  Un exceso ya demostrable con la parte conocida tiene prioridad aunque falten
  importes. La comparación usa los decimales sin redondear a céntimos.
