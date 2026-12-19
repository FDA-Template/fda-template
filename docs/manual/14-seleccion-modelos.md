[← Manual](MANUAL.md)

# 14 — Selección de modelos por fase y presupuesto

El operador puede pedir, por ejemplo, «usa el perfil de ahorro y conserva
las dos revisiones expertas». Coordinación elige el perfil, acuerda el gasto
máximo y fija la política antes del ensayo. La elección dirige siete peticiones
a proveedores locales simulados. El informe indica qué ocurrió con cada una.

**Límite del ensayo.** Todo importe, modelo y permiso de este capítulo es
ficticio. Ninguna petición sale del proceso. El selector no cambia el modelo
de la conversación ni el de los agentes, no concede permisos de escritura y
no impone un límite a un proveedor externo. No autoriza gasto ni ejecución real.

## Elegir y volver al perfil anterior

Desde la raíz de la FDA con Python 3.11, usar el
[selector](../../scripts/seleccion_modelos.py) con el
[ejemplo cerrado](ejemplos/seleccion-modelos.json).

```bash
python3 -I -B scripts/seleccion_modelos.py WP-900 --perfil equilibrado < docs/manual/ejemplos/seleccion-modelos.json
```

Cambiar `equilibrado` por `ahorro` o `intensivo`. Ejecutar de nuevo el primer
comando para volver. Sin `--perfil` se usa el valor de `plan.perfil`. Cada
ejecución empieza desde cero y deja intacto el archivo de entrada.

| Fase | Ahorro | Equilibrado | Intensivo | Permiso simulado |
|---|---|---|---|---|
| Análisis | base | base | medio | Lectura |
| Plan | base | base | medio | Lectura |
| Revisión del plan | experto | experto | experto | Lectura |
| Implementación | base | medio | experto | Edición simulada |
| QA | base | medio | medio | Lectura |
| Revisión final | experto | experto | experto | Lectura |
| Cierre | base | base | medio | Lectura |
| **Total ficticio en USD** | **0,13** | **0,15** | **0,20** | **56 000 tokens por ensayo** |

Estos tres recorridos usan los mismos volúmenes y resultados prefijados.
Las diferencias ilustran la configuración. Para decidir si una política ahorra
harían falta entregas comparables con calidad, correcciones y consumo reales.
El modelo de las dos revisiones se fija en `revisor`, fuera del perfil.
El ejemplo de ahorro del [calculador](10-coste-por-fase.md) con revisión media
se puede estudiar allí, pero aquí quedaría bloqueado si se exige experto.

## Cómo protege el saldo

1. Convertir el techo y el margen adicional de corrección de EUR a USD con el
   tipo fijado en el plan. El saldo es el techo menos los recibos anteriores.
2. Antes de **cada** envío, proteger el margen de corrección más la suma de
   límites de las revisiones posteriores. Añadir el límite completo de la fase
   actual una sola vez. Si el saldo es menor, detenerse sin enviar. La igualdad
   permite continuar. Los cálculos usan decimales sin redondear a céntimos.
3. Exigir proveedor disponible y tarifa para el modelo elegido. Enviar el modelo,
   fase, capa, permiso y límite. Nunca sustituir un proveedor por otro.
4. Anotar el recibo, incluso si cobra un fallo. Contrastar modelo, permiso,
   importe, límite y coste calculado a partir de tokens y tarifa. Cualquier
   discrepancia detiene el recorrido. Si el proveedor ya superó su límite, el
   exceso queda registrado. No se puede deshacer ese consumo.
5. Conservar el saldo real del ensayo tras cada paso. No hay reintentos ni
   liberación automática del margen de corrección. La reserva protege las
   revisiones y el margen, sin garantizar que todas las demás fases quepan.

En el ejemplo, 0,20 EUR a 1,25 USD por EUR dan 0,25 USD. Antes del análisis
se protegen 0,025 USD de margen y 0,08 para dos revisiones. Sumando 0,04 de
límite para análisis se necesitan 0,145 USD. Al revisar el plan quedan
protegidos 0,065 USD. El perfil equilibrado llega al cierre con 0,11 USD,
consume 0,01 y termina con 0,10 USD, de los que 0,025 siguen reservados.

**Prueba de parada.** En una copia del ejemplo, cambiar `presupuesto_eur` a
`"0.16"` con perfil equilibrado. El cierre tendría 0,06 USD disponibles frente
a los 0,065 exigidos. Se verán seis recibos, un cierre sin enviar y salida 1.
Con `"0.164"` se alcanza el límite exacto. Para comprobar otra causa, restaurar
el ejemplo y cambiar `proveedores.medio.disponible` a `false`. Se detiene antes
de implementación tras tres llamadas.

## Preparar una variante

Usar solo etiquetas técnicas públicas, sin prompts ni datos privados. El JSON
UTF-8 de hasta 2 000 000 bytes exige las claves del ejemplo una sola vez.

- `plan` sigue el [formato v1](10-coste-por-fase.md) con `eventos` vacío y WP
  igual al argumento. Cada perfil asigna un modelo a las siete fases. Para
  añadir uno, copiar el mapa completo y cambiar las fases autorizadas. Para
  otro modelo, definir también su tarifa y proveedor. Los nombres de modelo
  y capa deben ser explícitos. No usar `sin_desglose`.
- `revisor` identifica el modelo obligatorio del contrato simulado. Cambiar
  el contrato exige una decisión aparte. La comprobación de igualdad protege
  frente a cambios de perfil, no frente a manipulación de la propia política.
- `limites_usd` fija un máximo positivo para cada fase. `capas` asigna cada una
  a una capa funcional. Ningún campo de entrada permite elevar permisos.
- `proveedores` fija por modelo una disponibilidad booleana y un recibo repetible
  con resultado `ok` o `fallo`, tokens e importe USD en texto decimal. Usar
  `null` en tokens o importe para ensayar lagunas. El proveedor devuelve su
  recibo prefijado. El selector lo contrasta por separado con la tarifa lineal
  por millón del plan, incluyendo caché y sin duplicar razonamiento. Una entrada
  superior a 272 000 tokens queda sin cotización. Las tarifas deben reproducir
  exactamente el recibo para este ejercicio.

## Leer el resultado

| Código | Resultado | Qué revisar |
|---|---|---|
| 0 | `completo` | Las siete peticiones y sus recibos sintéticos. |
| 1 | `detenido` | `motivo` y último paso. Si `enviada` es falso no hay nuevo recibo. Una incompatibilidad de revisor o la falta de cambio detiene antes de la primera fase. |
| 2 | Entrada inválida | WP, estructura, perfil, opciones y decimales. No se genera informe. |

`pasos` conserva la petición, el saldo anterior, el importe protegido, el recibo
observado cuando existe y el acumulado. `total`, `por_fase`, `por_capa` y
`por_modelo` contabilizan solo envíos, incluidos fallos. Si falta un importe,
`usd_total` queda en `null` y `usd_conocido` refleja la parte atribuida.

Para un futuro uso real harían falta una decisión sobre el ejecutor, permisos
impuestos y verificados fuera de estos datos, límites efectivos del proveedor,
inventario de cada intento y [captura y conciliación](12-captura-consumo.md)
con una fuente independiente. Mantener el [piloto](09-piloto-supervisado.md)
y los [umbrales de coste](06-costes-y-metricas.md). Este ensayo no verifica
la disponibilidad comercial, el aislamiento de un modelo real ni su calidad.
