[← Manual](MANUAL.md)

# 12 — Captura automática de consumo

La pregunta al cambiar de fase es cuánto uso se puede atribuir, qué importes
proceden del ejecutor, cuánto se ha estimado y qué llamadas siguen sin datos.
El [capturador](../../scripts/captura_uso.py) lee la salida estructurada de
una ejecución ya autorizada. Extrae solo contadores y metadatos. No inicia
modelos, inspecciona el historial del chat ni accede a proveedores.

## Uso en una entrega

1. **Antes de invocar**, inventariar un ID único por ejecución dentro del WP,
   incluidos coordinación, planificación, revisión, implementación, QA, fallos
   y revalidaciones. Fijar fase, capa funcional, ciclo, versión del ejecutor y,
   cuando sea necesario, modelo. Si abarca varias capas sin desglose fiable,
   usar `sin_desglose`. Para comparar fases, separar las ejecuciones en su origen.
2. **Durante la ejecución**, dirigir stdout del ejecutor al stdin del capturador
   con los argumentos de abajo. Mantener el código de salida del productor y
   el de la captura por separado. Una invocación fallida puede haber consumido
   cuota. En Bash, usar `set -o pipefail` y recoger `PIPESTATUS` inmediatamente
   tras la tubería. No repetir la invocación para recuperar datos perdidos.
3. **Al terminar**, conservar únicamente la línea JSON saneada en la evidencia
   autorizada del WP, tras revisar sus etiquetas. Si la captura falla, dejar
   el ID en el inventario como pendiente. No concatenar entradas vacías ni
   sustituirlas por importes cero.
4. **Antes de continuar**, resumir el inventario y los extractos en orden de
   finalización. Contrastar la suma con el justificante externo a la agregación,
   el margen y la reserva del [manual 10](10-coste-por-fase.md). Aplicar los
   límites y condiciones del [manual 06](06-costes-y-metricas.md). Sin cobertura
   exigida, detener llamadas facturables. Conservar en cost.md procedencia,
   causa, fecha, referencia, huella y estado según DEC-004.

## Demostración local sin gasto

Desde la raíz, con Python 3.11. Datos y tarifas ficticios. El primer bloque
de la tubería sustituye a los ejecutores y muestra cómo obtener el resumen a
partir del [control de ejemplo](ejemplos/control-uso.json) y dos capturas.

```bash
(
  cat docs/manual/ejemplos/control-uso.json
  python3 -I -B scripts/captura_uso.py WP-900 codex --id plan-1 --fase plan --capa negocio --version-cli 0.167.0 --modelo base <<'CODEX'
{"type":"turn.started"}
{"type":"turn.completed","usage":{"input_tokens":10000,"cached_input_tokens":2000,"output_tokens":1000,"reasoning_output_tokens":200}}
CODEX
  python3 -I -B scripts/captura_uso.py WP-900 claude --id revision-1 --fase revision_final --capa negocio --version-cli 2.1.272 --nueva <<'CLAUDE'
{"type":"result","subtype":"success","is_error":false,"num_turns":1,"duration_ms":900,"total_cost_usd":0.25,"modelUsage":{"experto":{"inputTokens":10,"cacheReadInputTokens":50,"cacheCreationInputTokens":20,"outputTokens":20,"costUSD":0.25}}}
CLAUDE
) | python3 -I -B scripts/captura_uso.py WP-900 resumen
```

Se esperan dos llamadas y 11 100 tokens. Claude aporta 0,25 USD del cliente.
La estimación lineal de Codex es 0,0112 USD. No hay importe de origen de Codex
ni total económico completo. El modo estricto señalaría esas lagunas.

## Qué se captura y qué tiene que aportar coordinación

- La unidad es una ejecución independiente de CLI. Puede contener múltiples
  peticiones internas. Cada ejecución recibe un único ID y contexto. La fase
  sigue el [mapa de WP-022](ejemplos/coste-fases.json). Añadir `--ciclo 1` o
  `--ciclo 2` para correcciones, con 0 como valor inicial. ID, capa y modelo
  son etiquetas técnicas de hasta 64 caracteres ASCII alfanuméricos, puntos,
  guiones y guiones bajos, comenzando por letra o número. No usar identificadores
  de personas, cuentas, rutas, secretos ni contenido privado como etiquetas.
- **Codex.** Usar la salida JSONL de una ejecución con `codex exec --json`.
  [OpenAI Docs](https://learn.chatgpt.com/docs/non-interactive-mode) muestra
  los eventos del turno y los contadores de uso. Se admite un solo turno,
  completado o fallido. Un flujo sin terminal produce una fila incompleta.
  La entrada ya incluye la caché y la salida incluye razonamiento. Si el evento
  final omite el modelo, `--modelo` declara el configurado. Sin ese dato queda
  sin desglose. Ante discrepancia con un modelo informado se rechaza la captura.
  El importe de origen queda ausente. El cálculo auxiliar usa las tarifas
  facilitadas para entrada ordinaria, caché y salida, en USD por millón. No
  cotiza contextos de más de 272 000 tokens ni modela otras modalidades o cargos.
- **Claude.** Solo un resultado JSON de una invocación nueva e independiente de
  `claude -p --output-format json`. El argumento obligatorio `--nueva` declara
  esa condición. Debe comprobarla el coordinador. Según la [documentación de
  Anthropic](https://code.claude.com/docs/en/agent-sdk/cost-tracking), una
  reanudación puede incorporar consumo anterior. No usar esta vía con sesiones
  reanudadas, resultados acumulativos o varios resultados de una sesión.
  `total_cost_usd` se suma una vez incluso en errores. `modelUsage` desglosa
  también los subagentes. Se suman entrada sin caché, lectura y creación de
  caché y salida. Nunca añadir otra vez el agregado `usage` ni el razonamiento.
  Sin desglose compatible queda el importe bajo `sin_desglose`. Un precio de
  modelo marcado como desconocido deja el importe del instrumento en el extracto
  con `parcial` y lo excluye del total completo. Se validan también los importes
  descartados. Si faltan turnos o duración, conservar el importe y revisar
  el aviso de metadatos antes de declarar coste por entrega aceptada.
- El capturador registra hora UTC de captura y versión indicada mediante
  `--version-cli`. Si existe ID de hilo o sesión, solo conserva su SHA-256.
  Se rechaza una etiqueta de contexto o modelo que contenga ese identificador.
  No versionar material bruto, prompts, resultados de herramientas ni mensajes.
  El capturador no verifica la autenticidad del emisor. Revisar modelos y
  etiquetas antes de publicar. No usar sobre historiales privados.

## Conciliación

`resumen` recibe un objeto JSON UTF-8 por línea. La primera línea es el control
y las siguientes son los extractos saneados. Límite por ejecución del lector
de 16 000 000 bytes. Sin claves repetidas. Formato del control de ejemplo:

| Dato | Interpretación |
|---|---|
| wp, ids | WP explícito e inventario previo de llamadas. Se rechazan otras llamadas, ID repetido, sesión repetida e inventarios vacíos. Sin huella de sesión, dos ID distintos no permiten detectar automáticamente un mismo consumo. |
| usd_referencia | Total independiente de los mismos ID en USD, o null. Un descuadre requiere cotejar los justificantes. |
| usd_por_eur | Cambio mensual congelado en USD por EUR o null. La conversión divide por el tipo. No arrastrar otro mes. |
| minutos_humanos, aceptada | Minutos enteros conocidos o null, y aceptación acreditada de una entrega. false también se usa mientras no se haya acreditado. |
| tarifas | Mapa por modelo con los tres precios del manual 10. Usar un mapa vacío si no hay tarifas aplicables. Documentar aparte fuente, fecha y modalidad. |

En `pasos` se muestra el acumulado tras cada ID. `por_fase`, `por_capa`,
`por_modelo` y `por_fase_capa_modelo` son vistas alternativas. Una ejecución
con dos modelos figura en ambos, pero solo cuenta una vez en el total.
`tokens_conocidos` suma las filas de modelo con contadores completos.
`sin_tokens` cuenta invocaciones con algún desglose incompleto. `usd_estimado`
solo suma las entradas cotizadas con tarifa. `total` describe las capturas
recibidas. Si falta una esperada o un importe, `usd_wp` queda en null.
`conciliacion` compara la suma de origen con la referencia. Comprobar también
`avisos`. Una coincidencia de importes puede convivir con tokens incompletos.
Solo se informa coste por entrega para un WP aceptado y conciliado sin avisos.

Códigos de salida. **0** significa que se generó el registro o informe.
**2** señala entrada inválida. **3** corresponde a `resumen --estricto` con
avisos. Ningún código certifica facturación, APTO o permiso de gasto.

## Contraste histórico

```bash
python3 -I -B tests/finops/reproducir_f1.py WP-018 < evidence/WP-018/cost-f1.json
```

La [prueba de reproducción](../../tests/finops/reproducir_f1.py) usa el
[extracto original](../../evidence/WP-018/cost-f1.json) de la transición R2.
Ambas llamadas se atribuyen retrospectivamente a corregir la implementación
del control de alcance. Se verifica la huella y se adaptan campos saneados.
Se concilian 5,6754402 USD, incluido el fallo de C2. Faltan contadores de caché
de un modelo de C2. No se asignan horas humanas ni coste por aceptación.
La reproducción no ejecuta WP-018 ni abre otra corrección. La validación en
vivo de una nueva invocación queda pendiente de un entorno autorizado que
emita esos datos. La sesión de escritorio no se mide por instalar este lector.
