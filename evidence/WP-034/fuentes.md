# Origen y criterio de la serie observada

Corte de main 809beacd97b8abdbe1f078691637b0797db3cf7e. Selección retrospectiva
de los seis WP consecutivos de la segunda serie ya integrados por las PR
96 a 101. Todos entregan una herramienta de línea de comandos en Python
en la FDA, bajo riesgo alto y revisión técnica independiente. Se comparan
los tres primeros con los tres siguientes. El mismo perfil no implica la
misma dificultad. Se excluye WP-034 porque todavía no estaba integrado.

| Contrato | Ciclos y resultado | Causas de revisión | OP-001 | OP-002 en el mismo archivo | Coste |
|---|---:|---|---|---|---|
| [WP-028](../../work-packages/WP-028-memoria-errores.md) | [0](../WP-028/resultado.md) | Ninguna | [Sí](../../scripts/memoria_errores.py#L27) | Se crea el lector, sin oportunidad previa | [Sin cifra](../WP-028/cost.md) |
| [WP-029](../../work-packages/WP-029-descubrimiento.md) | [1](../WP-029/resultado.md) | Dos nuevas | [Sí](../../scripts/descubrir.py#L31) | Sí, línea 254 | [Sin cifra](../WP-029/cost.md) |
| [WP-030](../../work-packages/WP-030-reutilizacion.md) | [0](../WP-030/resultado.md) | Ninguna | [Sí](../../scripts/reutilizacion.py#L33) | Sí, línea 183 | [Sin cifra](../WP-030/cost.md) |
| [WP-031](../../work-packages/WP-031-duplicaciones.md) | [1](../WP-031/resultado.md) | Una nueva | [Sí](../../scripts/duplicaciones.py#L22) | Sin JSON de entrada | [Sin cifra](../WP-031/cost.md) |
| [WP-032](../../work-packages/WP-032-regresiones-automaticas.md) | [0](../WP-032/resultado.md) | Ninguna | [Sí](../../scripts/regresiones_auto.py#L50) | No, líneas 152 a 154 | [Sin cifra](../WP-032/cost.md) |
| [WP-033](../../work-packages/WP-033-transferencia.md) | [0](../WP-033/resultado.md) | Ninguna | [Sí](../../scripts/transferencia.py#L29) | Sí, línea 120 | [Sin cifra](../WP-033/cost.md) |

## Errores revisados

La ventana de cada WP llega hasta su veredicto técnico final. Los informes
sin corrección documentan aprobación inicial. Los siete
[antecedentes](../../memoria/errores.json) de WP-022 a WP-027 son anteriores
a la primera entrega. Se cuentan causas documentadas en revisión técnica,
no avisos que se tuvieron en cuenta al preparar el plan, ni hallazgos
resueltos durante el desarrollo anterior a la revisión independiente.

- [WP-029-H1 y H2](../WP-029/ciclos.md) se refieren a atribuir usos tras un
  alias condicional y a perder llamadas de submódulos bajo la misma raíz.
  Dos defectos corregidos en un ciclo, con regresiones distintas.
- [WP-031-H1](../WP-031/ciclos.md) trata de aceptar árboles de Python que
  no compilan. No comparte causa con ninguno de los dos fallos de resolución
  de nombres aunque los tres trabajen con análisis estático.

No se identificó repetición entre estos hallazgos o frente a las siete
causas iniciales. El corte no permite medir errores posteriores en producto.

## Dos oportunidades, no un inventario de todo el código

- **OP-001.** Necesidad de rechazar una precondición inválida con ValueError.
  Contar una vez si el módulo principal llama a un validador exigir ya
  existente. WP-028 a WP-030 y WP-033 reutilizan el de coste_fases, WP-031
  el de diagnostico y WP-032 el de regresiones. No se cuentan todas las
  invocaciones ni se da por hecho que esos validadores sean intercambiables.
- **OP-002.** Necesidad de leer un único objeto JSON UTF-8 acotado por stdin
  con rechazo de claves repetidas, existiendo ya el [lector de WP-028](../../scripts/memoria_errores.py#L25).
  El propio WP-028 lo incorpora y WP-031 opera con argumentos y Git.
  WP-029, WP-030 y WP-033 lo llaman. [WP-032](../../scripts/regresiones_auto.py#L152)
  lee hasta 65 537 bytes para aplicar un límite de 65 536, decodifica y
  reutiliza el rechazo de claves de regresiones. No reutiliza el lector
  completo. Es una oportunidad funcional. Antes de unificar conviene
  contrastar errores y el coste de acoplar la biblioteca a memoria.

Cinco usos en cinco oportunidades frente a cuatro en cinco. La diferencia
de veinte puntos porcentuales corresponde a una única decisión observada.
No es una tasa global de reutilización ni una tendencia demostrada.

## Lagunas

Los seis registros de cuota indican coste no disponible. Las verificaciones
técnicas no acreditan minutos humanos ni tokens totales atribuibles a los WP.
No se deduce aceptación de uso de la fusión. Se registran integrados y se
dejan minutos, tokens y coste en null en la [entrada](entregas.json).
Ningún dato del ensayo ficticio se utiliza para completarlos.
