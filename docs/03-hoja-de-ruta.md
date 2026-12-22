# Hoja de ruta — FDA mediante entregas supervisadas

**Instancia supervisada local del 21 de diciembre de 2026** · [Ciclo y límites del perfil Astra](manual/23-ciclo-supervisado.md). Solo WP-038 y los encargos separados WP-035 a WP-037. Se conserva la pausa ordinaria.

**Revisión:** 2026-12-19 · **Decisión:** [DEC-018](../specs/decisions/DEC-018-entregas-supervisadas.md).
**Vigencia:** modo supervisado integrado por PR87 y excepción de instancia por
PR88. La pausa ordinaria se conserva; las entregas externas necesitan su contrato
y autoridad propios. Esta revisión de rumbo no amplía esa autoridad.
**Objetivo:** convertir necesidades del operador en mejoras utilizables,
demostrando calidad, coste e intervención humana antes de ampliar la fábrica.

**FDA y producto:** construir una FDA repetible mediante entregas reales de
AI-Comercial-System y su evolución hacia Agent OS. Reutilizar la fábrica actual
y mejorarla por necesidades demostradas, sin exigir una reforma por cada función
ni confundir producto entregado con autonomía o eficiencia probadas de FDA.

## Prioridad vigente · Segundo paréntesis de la FDA

**Negocio Belleza y los demás desarrollos de producto siguen en pausa.**
Tras integrar la [PR 95](https://github.com/FDA-Template/fda-template/pull/95)
el 19 de diciembre de 2026, el operador pidió completar esta nueva serie antes
de retomar producto. La excepción a la alternancia de DEC-018 §6 se limita al
orden de trabajo. Tras la [PR 96](https://github.com/FDA-Template/fda-template/pull/96)
de [WP-028](../work-packages/WP-028-memoria-errores.md), el operador autorizó
[WP-029](../work-packages/WP-029-descubrimiento.md). Tras integrar la
[PR 97](https://github.com/FDA-Template/fda-template/pull/97) autorizó
[WP-030](../work-packages/WP-030-reutilizacion.md). Tras integrar la
[PR 98](https://github.com/FDA-Template/fda-template/pull/98) autorizó
[WP-031](../work-packages/WP-031-duplicaciones.md). Tras integrar la
[PR 99](https://github.com/FDA-Template/fda-template/pull/99) autorizó
[WP-032](../work-packages/WP-032-regresiones-automaticas.md). Tras integrar la
[PR 100](https://github.com/FDA-Template/fda-template/pull/100) autorizó
[WP-033](../work-packages/WP-033-transferencia.md). Tras integrar la
[PR 101](https://github.com/FDA-Template/fda-template/pull/101) autorizó
[WP-034](../work-packages/WP-034-metricas.md). Cada entrega requiere
su propia autorización, contrato, presupuesto y revisión.

| Orden y valor | Resultado buscado | Cómo comprobarlo |
|---|---|---|
| 1 · Muy alto · WP-028 integrado por PR 96 | [Memoria estructurada de errores y recuperación preventiva](manual/16-memoria-errores.md). Consultar antes de programar. | Siete consultas recuperan su antecedente, causa, prevención y prueba. Un caso ajeno y uno retirado evitan avisos indebidos. |
| 2 · Muy alto · WP-029 integrado por PR 97 | [Descubrir funciones existentes](manual/17-descubrimiento.md) en directorios Python autorizados del destino, sin ejecutar las fuentes. | Ante «calcular la media», localizar la función existente, sus usos y pruebas, aunque el nombre cambie. Separar coincidencias útiles de homónimos. |
| 3 · Muy alto · WP-030 integrado por PR 98 | [Comprobar la reutilización al planificar](manual/18-reutilizacion.md). Contrastar el plan con las candidatas y sus pruebas. | El WP justifica reutilizar, ampliar, extraer un componente o crear. Comparar contratos, por ejemplo el tratamiento de listas vacías y los redondeos. |
| 4 · Alto · WP-031 integrado por PR 99 | [Detectar duplicaciones](manual/19-duplicaciones.md) al verificar cada candidata Python y sus correcciones. | Probar copias exactas, variantes renombradas y similitudes legítimas. Medir falsas alarmas antes de bloquear cambios. |
| 5 · Alto · WP-032 integrado por PR 100 | [Incorporar y seleccionar automáticamente regresiones](manual/20-regresiones-automaticas.md) sobre la [biblioteca existente](manual/13-biblioteca-regresiones.md). | Un fallo corregido aporta una prueba que falla antes y pasa después. Otro cambio afín la selecciona y comunica toda omisión. |
| 6 · Alto · WP-033 integrado por PR 101 | [Transferir entre proyectos solo aprendizajes generalizables](manual/21-transferencia.md). | Probar con dos contextos aislados. Extraer un ejemplo sintético sin datos privados, revisar su procedencia y exigir autorización y PR de adopción en destino. |
| 7 · Medio-alto · WP-034 | [Medir recurrencia, reutilización y ahorro](manual/22-metricas.md). | Comparar entregas semejantes con una referencia previa. Contar errores que vuelven, oportunidades y reutilizaciones, tiempo humano, tokens y coste. Declarar lagunas y evitar atribuir ahorros sin contraste. |

**Alcance del punto 2.** En el [ejemplo de la media](manual/ejemplos/descubrimiento.json)
la función `centro` divide la suma por la longitud de la misma serie. El
homónimo `media` solo reconoce extensiones multimedia. En la FDA se localiza
la validación del catálogo, su uso y su prueba. La búsqueda es local y se
invoca al preparar el WP. Quedan fuera otros lenguajes y la decisión de
reutilizar. No se ha leído ni cambiado código de producto.

**Alcance del punto 3.** En el [plan de la media](manual/ejemplos/reutilizacion-media.json)
se propone conservar el cálculo y redondear únicamente para el nuevo informe.
En la [validación del catálogo](manual/ejemplos/reutilizacion-fda.json)
se justifica reutilizar directamente. La comprobación repite el descubrimiento
y compara los contratos declarados. Los datos dudosos, pruebas ausentes y
alternativas sin evaluar quedan visibles. El revisor contrasta las afirmaciones
con el código. No se modifica la función ni se decide por el operador.

**Alcance del punto 4.** La comprobación compara dos commits y avisa si
aumentan las copias de una función. En los quince casos etiquetados detectó
seis de siete duplicaciones y avisó en uno de ocho casos legítimos. El
[contraste](manual/19-duplicaciones.md) incluye una coincidencia histórica
de la FDA. Los avisos requieren interpretación y no impiden la fusión. Antes
de considerar un bloqueo, medir en entregas reales, revisar las omisiones y
acordar el umbral y la autoridad para aplicarlo.

**Alcance del punto 5.** La biblioteca ampliada incorpora dos pruebas de
WP-029 y una de WP-031 al contrastar fuentes revisadas. Un cambio declarado
en el detector a riesgo bajo selecciona la de WP-031. Un cambio de riesgo
alto en la biblioteca activa las 53 internas. Registrar las rutas sin cobertura
y los casos pendientes. Los cinco recorridos de interfaz requieren un
contraste separado. La incorporación se calcula localmente al invocar el
selector. Añadir fuentes ejecutables requiere revisión.

**Alcance del punto 6.** El ensayo local convierte ERR-001 de la FDA en
un ejemplo sintético para un destinatario ficticio aislado. Solo viajan
la referencia pública, la regla y dos entradas de prueba. Se comprueba
que el destino exige claves únicas y que la autorización y la PR simuladas
corresponden al mismo cambio. Toda adopción real queda pendiente de un
encargo propio en destino. No se conectan repositorios.

### Balance de los siete puntos

| Entrega | Resultado técnico | Qué falta contrastar |
|---|---|---|
| [1 · Memoria](../evidence/WP-028/resultado.md) | Siete antecedentes revisados. | Medir en uso los fallos que se escapan de las señales. |
| [2 · Descubrimiento](../evidence/WP-029/resultado.md) | El ejemplo de la media identifica una función y sus usos. | La búsqueda estática en Python puede omitir usos dinámicos. |
| [3 · Reutilización](../evidence/WP-030/resultado.md) | El plan contrasta opciones, contratos y pruebas. | Confirmar cada uso en el código final. |
| [4 · Duplicaciones](../evidence/WP-031/resultado.md) | Seis de siete copias detectadas y una falsa alarma en ocho casos legítimos. | Mantener avisos consultivos y ampliar la muestra. |
| [5 · Regresiones](../evidence/WP-032/resultado.md) | 53 casos internos y selección por impacto. | Revisar fuentes nuevas y rutas sin regla. Las cinco de interfaz van aparte. |
| [6 · Transferencia](../evidence/WP-033/resultado.md) | Una lección pública reproducida entre dos procesos aislados. | Ensayo local. No hay adopción en producto. |
| [7 · Medición](../evidence/WP-034/fuentes.md) | Dos grupos de tres WP, tres causas sin repetición registrada y nueve reutilizaciones en diez oportunidades acotadas. | Sin medidas de minutos humanos, tokens o USD atribuibles. No se acredita ahorro. |

La referencia WP-028 a WP-030 tuvo cinco reutilizaciones de cinco y una
corrección. WP-031 a WP-033 tuvo cuatro de cinco y una corrección. La
diferencia corresponde a una lectura de JSON en WP-032. Revisar la
compatibilidad de errores y dependencias antes de proponer una extracción.
Los grupos son pequeños y retrospectivos. No permiten inferir una tendencia
ni el efecto causal de las mejoras.

**Salida.** Al terminar los siete puntos, revisar con el operador qué está
integrado, qué queda en ensayo y qué falta medir. La vuelta requiere su
confirmación. Recuperar entonces el contrato y el último compromiso del
producto en su propio repositorio, según el balance anterior. La pausa y
estas herramientas no habilitan cambios en el ejecutor ni en productos.

## Primer paréntesis de mejora de la FDA · Completado por PR 95
El 19 de diciembre, tras integrar la [PR 90](https://github.com/FDA-Template/fda-template/pull/90),
el operador exceptuó la regla de alternancia de DEC-018 §6 durante este paréntesis
y autorizó [WP-023](../work-packages/WP-023-diagnostico.md). Se conserva lo ya
hecho en cada destino. La excepción afecta al orden. Cada entrega mantiene
contrato, presupuesto, autoridad y revisión propios. No se amplían los permisos
de WP-022 ni se reanuda la operación autónoma.

| Orden | Mejora y motivo | Cómo decidir si sirve |
|---|---|---|
| 1 · WP-022 integrado por PR 90 | Revisar el plan antes de gastar. Identificar fase, capa, modelo y reintentos. Comparar perfiles sin afectar al ejecutor. | Un caso reproducible separa las cifras desconocidas y las simulaciones, conserva el gasto al cambiar de perfil y detecta si falta margen para revisar. |
| 2 · WP-023 integrado por PR 91 | [Diagnóstico en lectura](manual/11-diagnostico.md). Un índice reducido reúne contrato, revisión de origen, último intento, PR, resultado de pruebas, integración y aceptación. | Una sesión nueva identifica discrepancias y la decisión pendiente sin escribir ni confundir una PR integrada con aceptación del usuario. Anotar los enlaces en la ficha existente. |
| 3 · WP-024 integrado por PR 92 | [Captura por invocación](manual/12-captura-consumo.md) con fase, capa y modelo, incluidos coordinación, fallos y revalidación. Señalar lagunas antes de escoger modelos por precio. | Contrastar identificadores y suma con una fuente admitida por WP. Explicar cualquier diferencia y mostrar cobertura, tiempo humano y coste por entrega aceptada. |
| 4 · WP-025 integrado por PR 93 | [Biblioteca de regresiones](manual/13-biblioteca-regresiones.md) para repetir las pruebas de fallos conocidos. Ajustar profundidad al riesgo. Para interfaces, probar recarga lenta, error y recuperación, selección, caducidad y revocación durante la sesión. | Comparar tres entregas similares. Buscar mediana de hasta una corrección sin perder defectos conocidos. Registrar omisiones, no solo rapidez. Tres casos orientan, no demuestran ahorro. |
| 5 · WP-026 integrado por PR 94 | [Ensayar la selección de modelos](manual/14-seleccion-modelos.md) por fase con un límite previo a cada llamada, reserva para la revisión, coste observado y parada ante proveedor no disponible. | En ensayo aislado, modelo y permisos coinciden con la política. Un cambio de perfil es reversible y no eleva privilegios. No cambiar runtime sin la decisión correspondiente. |
| 6 · WP-027 integrado por PR 95 | [Evaluar una instrucción especializada](manual/15-aprendizaje.md) con y sin ella en los mismos casos, alternando el orden y ocultando la variante al revisor. | Adoptarla por PR solo si mejora detección, tiempo o coste sin empeorar los demás criterios acordados. Vincular cada propuesta a su caso y retirar la que falle. |

**Punto 3.** Tras la [PR 91](https://github.com/FDA-Template/fda-template/pull/91),
el operador autorizó [WP-024](../work-packages/WP-024-captura-consumo.md). Se
contrasta el inventario de R2 de WP-018 con su extracto histórico real. Las dos
invocaciones suman 5,6754402 USD. La cobertura de tokens es parcial. Fase y
capa se asignan retrospectivamente. Queda por comprobar el flujo directo en
una ejecución nueva autorizada con salida estructurada. Esta sesión de chat
no aporta contadores atribuibles. Ningún producto se reactiva para medirlos.

**Punto 4.** Tras la [PR 92](https://github.com/FDA-Template/fda-template/pull/92),
el operador autorizó [WP-025](../work-packages/WP-025-biblioteca-regresiones.md).
La biblioteca reúne las pruebas de costes, diagnóstico y consumo. Los cinco
escenarios de interfaz se comprueban con datos ficticios. Falta medir el
resultado en tres entregas comparables. Los ciclos de WP-022, WP-023 y WP-024
fueron 1, 2 y 1 antes de la biblioteca. Esa referencia histórica no acredita
una reducción ni basta para asumir que las tareas eran equivalentes.

**Punto 5.** Tras la [PR 93](https://github.com/FDA-Template/fda-template/pull/93),
el operador autorizó [WP-026](../work-packages/WP-026-seleccion-modelos.md).
El ensayo dirige siete llamadas simuladas según el perfil, reserva las
revisiones y contrasta los recibos con el límite y la tarifa ficticia. Incluye
las regresiones de presupuesto, datos incompletos y conciliación de WP-025.
El ejecutor real se mantiene intacto. Queda pendiente el contraste en vivo
del punto 3 cuando haya una ejecución autorizada con telemetría.

**Punto 6.** Tras la [PR 94](https://github.com/FDA-Template/fda-template/pull/94),
el operador autorizó [WP-027](../work-packages/WP-027-aprendizaje.md). El
[protocolo REC-01](../evidence/WP-027/protocolo.md) probó una pauta de cálculo
en cuatro pases de Sol, con orden alternado y evaluación ciega. La propuesta
queda fuera de los agentes. Cualquier adopción posterior exige evidencia y PR propia.

### Balance de los seis puntos

| Entrega | Resultado comprobado | Límite o decisión |
|---|---|---|
| [1 · Planificación y coste](../evidence/WP-022/resultado.md) | El calculador separa gasto acumulado, reserva y perfiles alternativos. | Las previsiones no acreditan ahorro. |
| [2 · Diagnóstico](../evidence/WP-023/resultado.md) | Un informe local relaciona estado, última verificación y PR. | La integración no acredita aceptación de uso. Hay que contrastar versiones y decisiones. |
| [3 · Captura](../evidence/WP-024/resultado.md) | Dos invocaciones históricas conciliadas por 5,6754402 USD. | Tokens parciales y clasificación retrospectiva. Falta contraste en vivo autorizado. |
| [4 · Regresiones](../evidence/WP-025/resultado.md) | 50 pruebas internas y cinco ensayos sintéticos de interfaz. | Falta comprobar utilidad en entregas comparables y en producto. |
| [5 · Selección](../evidence/WP-026/resultado.md) | Tres perfiles y siete fases con límites y revisión protegida en simulación. | No cambia los modelos ni los permisos del ejecutor real. |
| [6 · Aprendizaje](../evidence/WP-027/ensayo.json) | Ambas variantes acertaron 12 de 12, con seis paradas y seis permisos. | Sin ganancia de detección y sin tiempo ni coste por pase. Mantener la referencia. |

**Compromiso de producto aplazado.** La fusión humana de WP-027 completó
estas seis entregas y cerró la primera excepción de orden. Tras el segundo
paréntesis y la confirmación humana, retomar el contrato y el último compromiso
del destino, comprobar en lectura
qué está integrado y resolver primero la prueba de utilidad pendiente con la
persona usuaria. Preservar el conjunto de referencia, alternar el orden de las
dos formas de consulta y registrar tiempo, omisiones, correcciones y pasos
extra. Decidir el cambio mínimo con esos resultados. Mantener los datos del
producto en su repositorio.

Se adopta la ficha única de IA-lab, la revisión proporcional y comparación de
RSC y la separación de pruebas automáticas, juicio técnico y decisión humana
de Factory. De Hermes se propone la continuidad por evidencias enlazadas.
Git sigue siendo la fuente de verdad. No se conectan servicios, se delega la
fusión ni se habilita un orquestador. Siguen vigentes DEC-018 y las condiciones
de ADR-001 para una orquestación propia.

## 1. Estado y siguiente entrega

| Elemento | Estado acreditado / siguiente acción |
|---|---|
| WP-015, comprobación local de alcance | Entregado; reutilizar. No es un check requerido de GitHub. |
| WP-014, diez acciones fijadas por SHA | Entregado. No demuestra aislamiento ni operación autónoma. |
| Pausa de DEC-003 | Continúa para operación ordinaria/autónoma. DEC-018 permite preparar el piloto supervisado con gates propios. |
| WP-016, WP-018 y OF1 | Fuera de la prioridad inmediata; no se reabren, ejecutan ni declaran resueltos. Mantienen contratos, costes e historia. |
| WP-019 / WP-020 | Integrados en main por PR87/88. Excepciones específicas conservadas; `ACTIVE` de FDA permanece en reposo. |
| WP-021 | Integrado por PR89. Se conserva la ficha de resultado y aprendizaje del encargo. |
| Primera entrega externa | Documentos anidados corregidos e integrados en knowledge-base PR1 (22-10-2026); evidencia privada en el destinatario. Rentabilidad no demostrada. |
| Recorrido comercial | Voz local con datos ficticios y accesos Mac comprobados; cupo configurable offline integrado en voice-gateway PR10 (09-11-2026). Uso recurrente y validación comercial pendientes. |
| Agent OS | Evolución prevista de AI-Comercial-System; no se crea ahora otro repositorio ni un núcleo general. |
| Hostelería / otros productos | No se abren como frentes paralelos de este piloto. No se declara validación comercial. |

La foto de recursos de WP-018 es la documentada en su expediente, no una
observación viva del proveedor. Posponer trabajo no apaga recursos ni acredita
coste de infraestructura cero. Cualquier revisión de recursos será de lectura;
su modificación exige alcance y autorización propios.

## 2. Qué se conserva

Contrato por entrega, estado versionado, alcance comprobable, pruebas,
separación autor/revisor, permisos mínimos, límites de gasto y fusión humana.
El aislamiento debe comprobarse antes de ejecutar código; un worktree solo
separa archivos. Ninguna candidata histórica no conforme se ejecuta o importa.
No se cambia CI, hooks, `CODEOWNERS`, permisos ni ADR-001 con esta reforma.

## 3. Qué cambia y por qué

La preparación de la operación autónoma deja de ser prerrequisito de toda
experiencia sobre producto. El piloto tendrá un perímetro menor, sin acceso a
producción ni capacidad de fusión o despliegue. No obtiene las garantías de una
plataforma autónoma por denominarse FDA.

La autorización de un encargo cerrado puede incluir preparación, rama,
implementación, verificación, C1/C2, publicación en el repositorio destinatario
y apertura de PR. Se registra una vez su alcance; no se pide permiso por cada
paso reversible incluido. Fusión, despliegue, gasto nuevo, permisos y cambios
de alcance siguen siendo decisiones separadas.

Se lee primero el estado actual y el contrato. Las decisiones históricas se
consultan por relevancia, conservando sus restricciones aplicables; no se
reconstruye todo el expediente en cada tarea. Se distinguen hechos, propuestas,
supuestos y capacidades todavía no verificadas.

## 4. Elección de tecnología

Antes de proponer un lenguaje o servicio, inspeccionar el proyecto y reutilizar
sus componentes adecuados. Para una decisión material comparar pocas opciones
viables: necesidad, coste de construcción y operación, mantenimiento, seguridad,
capacidad esperada y dificultad de cambiar después. Consultar documentación
vigente si la decisión depende de versiones, soporte, precios o compatibilidad.

Registrar brevemente recomendación, motivo, alternativa descartada, incertidumbre
y señal concreta que justificaría revisarla. Una duda decisiva puede resolverse
con una prueba pequeña presupuestada. No prometer una solución universalmente
óptima ni añadir infraestructura por un crecimiento hipotético. El operador
decide utilidad, prioridades y gasto; no sustituye una revisión técnica experta.

## 5. Secuencia de trabajo del piloto

Los primeros hitos tienen su estado en §1. El segundo paréntesis fija la prioridad inmediata.

1. **WP-019: concretar el cambio de rumbo.** Una PR documental con revisión
   independiente. Integración humana; no activa por sí sola un piloto.
2. **Primera entrega externa pequeña.** Preparar el WP de `knowledge-base`,
   fijar revisión de origen, criterios, presupuesto, runtime y controles del
   entorno. Ejecutar solo cuando los gates del [manual 09](manual/09-piloto-supervisado.md)
   estén aprobados y acreditados. Obtener un cambio probado y revisable; después integración
   humana en el repositorio destinatario. No migrar toda la FDA a ese repositorio.
3. **Una función útil en el proyecto comercial.** Tras esa primera experiencia,
   acordar con el operador un recorrido observable de AI-Comercial-System.
   Evitar una limpieza general, una migración de arquitectura o Agent OS como
   requisitos previos si no son necesarios para ese recorrido.
4. **Medición sobre hasta cinco tareas reales.** Las tareas aportan valor desde
   la primera; cinco no es un gate previo al producto ni una prueba estadística
   de rentabilidad. Comparar tareas de dificultad semejante con un flujo mínimo
   seguro, registrando diferencias de modelo, alcance y riesgo.
5. **Mejorar el cuello de botella demostrado.** Recuperar trabajo de plataforma
   solo si un fallo observado o la siguiente capacidad autorizada lo exige.
   Antes de retomar WP-016/018, comparar de forma acotada su coste y sus garantías
   con alternativas para el nivel de autonomía requerido. No rebajar su contrato
   por conveniencia ni presentar una revisión humana como control automático.
6. **Agent OS y escala.** Extraer componentes comunes cuando dos agentes de
   negocio diferentes los utilicen realmente. La orquestación propia conserva
   los gates M1/M2/M3 y el veto de ADR-001; no se prescribe aquí una nueva pila.

**Límites desde la fusión de WP-019, sin esperar al fin de la pausa:** a los dos
días laborables revisar si el primer WP está listo. Si solo crece preparación,
reducir el alcance o elegir una tarea más sencilla; no abrir infraestructura
automáticamente. A los diez días laborables realizar el balance aunque no haya
entregas, contando también los bloqueos. Son puntos de decisión, no promesas de
plazo ni autorizaciones por silencio. No se programa una automatización aquí.

Fuera del paréntesis acotado al inicio, no abrir dos WPs consecutivos sobre la FDA
sin una entrega externa entre ellos. Una necesidad de seguridad puede justificar
una excepción concreta registrada, con trabajo mínimo y criterio de salida.

## 6. Riesgo y revisión proporcional

Cambios reversibles y aislados: contrato breve, pruebas pertinentes y una
revisión independiente. Cambios de auth, red, secretos, entrada no confiable,
datos persistentes, dependencias o controles: lente de seguridad obligatoria y
especialista humano cuando la decisión exceda una aprobación de negocio.

Se registra la clasificación y su razón en el WP; construir un clasificador
automático no es condición del piloto. No se ejecutan migraciones destructivas,
cambios de permisos o despliegues dentro del piloto. La revisión bloquea por
incumplimiento de aceptación, seguridad o evidencia inválida; mejoras laterales
se registran sin ampliar el encargo. C1/C2 mantienen la regla de DEC-010.

## 7. Métricas y criterio para continuar

Por tarea: resultado demostrado, estado (preparado/probado/integrado/disponible),
tiempo transcurrido, minutos humanos, consumo de todos los autores y revisores,
intentos fallidos, correcciones, defectos posteriores y violaciones de alcance.
Separar factura adicional, consumo de cuota y tiempo humano. Desconocido no es
cero; sin datos comparables no se afirma ahorro ni rentabilidad.

La continuación exige entregas correctas y un coste/intervención compatibles
con el presupuesto acordado. Si las tareas pequeñas siguen exigiendo días de
preparación o dirección constante, simplificar el mecanismo responsable antes
de ampliarlo. No extrapolar autonomía profesional desde una sola entrega.

### Seguimiento del rumbo dentro del trabajo existente

El coordinador consulta la hoja vigente y el último cierre, y conecta cada WP
con un resultado útil y la capacidad de FDA que
reutiliza o la fricción demostrada que necesita mejorar. Lo anota en «Objetivo
y contexto»; «sin cambio de FDA necesario» es válido. Las subtareas del mismo
recorrido no cuentan como casos de uso independientes.

Al cerrar, la ficha existente recoge resultado y estado real, fricción del método
(o ninguna) y siguiente paso. Leer ese cierre antes del siguiente encargo y
actualizar esta hoja al cerrar hitos o cambiar prioridades. Medir el recorrido
completo con fuentes disponibles, separando autoría, esperas y tiempo humano;
no atribuir ahorro con datos desconocidos ni copiar datos privados a FDA.

Si se repite preparación o una excepción, crece FDA sin utilidad externa o avanza
el producto sin revisar una intervención persistente del método, señalar la
evidencia y recomendar el menor ajuste útil. Son señales de prioridad, no gates
nuevos: sin porcentajes fijos, alternancia obligatoria, informes separados o más
aprobaciones. No amplían alcance ni sustituyen las paradas vigentes.
El mensaje de cierre al operador resume en lenguaje claro qué avanzó en el
producto y qué se reutilizó o aprendió de FDA, sin prometer progreso no demostrado.

## 8. Riesgos y decisiones de parada

| Señal | Respuesta |
|---|---|
| Entorno sin aislamiento demostrado, acceso indebido o pruebas inválidas | No ejecutar/integrar; corregir el perímetro o reducir la tarea. |
| Gasto sin autorización o sin medición exigida | Detener llamadas facturables; no inventar cifras. |
| Tercer ciclo, cambio de alcance o ADR necesario | Replanificación humana; no reiniciar contadores. |
| Dos días de preparación sin WP listo | Decidir reducción; no convertir un plazo en otra ampliación. |
| Diez días sin resultado útil | Registrar el fracaso del experimento y revisar el método. |
| Riesgo de perder trabajo previo | Preservar candidatas y ramas; ninguna limpieza queda autorizada. |

## 9. Procedencia e historial

La autorización de cambio es el encargo del operador de 2026-10-19 registrado
en [WP-019](../work-packages/WP-019-ruta-piloto-supervisado.md), ampliado por la
[autorización precisa](../evidence/WP-019/autorizacion.md) para pausa y coste.
[DEC-018](../specs/decisions/DEC-018-entregas-supervisadas.md) define precedencia
y vigencia; el [manual 09](manual/09-piloto-supervisado.md) explica la operación.

La v2 completa, sus revisiones y anexos permanecen en
[Git, base 91d4a7c](https://github.com/FDA-Template/fda-template/blob/91d4a7c8af855ebac146c59310e44a20a8e160e4/docs/03-hoja-de-ruta.md).
Las decisiones DEC-001 a DEC-017 y evidencias históricas se conservan. Las
referencias antiguas a etapas de v2 se interpretan contra esa versión, no como
órdenes actuales que bloqueen el piloto. Fuera de DEC-018 conservan su efecto.

La investigación anterior vive en [04](04-analisis-conversaciones-ia.md) y
[05](05-analisis-investigacion-leandro-y-revalidacion.md). No se actualizan esas
fotos fijas ni se reutilizan sus porcentajes o plazos como mediciones presentes.
