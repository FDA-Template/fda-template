[← Manual](MANUAL.md)

# 09 — De una necesidad a una entrega supervisada

**Instancia supervisada local del 21 de diciembre de 2026** · [Ciclo y límites del perfil Astra](23-ciclo-supervisado.md). Solo WP-038 y los encargos separados WP-035 a WP-037. Se conserva la pausa ordinaria.

**Excepción de instancia integrada en FDA mediante PR88 (23-10-2026).**
[DEC-019](../../specs/decisions/DEC-019-preparar-autoria-codex.md) y
[ADR-002](../../specs/adr/ADR-002-autoria-codex-supervisada.md) autorizan publicar
WP-020 y una sola C4 externa con Codex después de fusión humana y gates conformes.
La aceptación y el permiso condicionado ya constan. WP-020 no implementa
producto; no se abre C4 por publicar o aprobar técnicamente documentos.

Rige exclusivamente el modo experimental de
[DEC-018](../../specs/decisions/DEC-018-entregas-supervisadas.md), después de su
fusión humana. No acredita salida de la pausa ni una plataforma autónoma lista.

## 1. Cómo encargar trabajo

El operador explica qué quiere conseguir en una tarea vinculada al repositorio
destinatario. El coordinador consulta código y documentación, y pregunta solo
por decisiones de negocio que no pueda resolver con las fuentes disponibles.
No exige que el operador elija lenguajes o bibliotecas sin una recomendación.

Ejemplo de petición, no autorización ya concedida: «Quiero descargar las
oportunidades pendientes para revisarlas en Excel. Examina lo existente,
propón el cambio más pequeño que resuelva esto y cómo comprobaremos el resultado».

Al retomar un encargo, [contrastar en lectura](11-diagnostico.md) la revisión
de origen, el contrato, el último intento, la PR y la aceptación. Comunicar
al operador la discrepancia y la decisión pendiente. Enlazar la evidencia en
la ficha existente cuando el contrato lo permita. Un aviso por sí solo no
autoriza cambios de estado ni una nueva ejecución.

## 2. Decidir una solución proporcionada

Primero reutilizar la arquitectura adecuada existente. Si hace falta una
decisión material, registrar en el WP unas pocas alternativas, recomendación,
motivo, coste total estimado, limitaciones, riesgo, capacidad esperada y señal
para revisar la decisión. Declarar supuestos e incertidumbre; consultar fuentes
actuales para soporte, precios o compatibilidad. Una prueba exploratoria requiere
alcance y presupuesto propios dentro del mismo encargo, no autorización abierta.

Lo profesional incluye pruebas, seguridad y mantenimiento. Escalar significa
soportar el crecimiento previsto y conservar una vía de ampliación comprobable.
La IA no garantiza la mejor opción universal. Una decisión ya aceptada no se
reabre por preferencia de un modelo nuevo sin evidencia relevante.

### Comprobación breve antes de implementar

Una consulta de lectura puede terminar con una respuesta. Si hay un cambio,
convertir la necesidad en un WP verificable, o dividirla por resultados útiles
si no cabe en uno. El coordinador contrasta el borrador con el problema original.
Para un cambio pequeño basta justificar qué se reutiliza y con qué prueba se
verifica. Ante varias vías viables, comparar al menos la más pequeña y una
alternativa, incluida la de no cambiar si resuelve la necesidad. Valorar con los
mismos criterios utilidad, riesgo, tiempo de entrega, mantenimiento, consumo de
IA y reserva para revisar. Si una opción falla la aceptación, descartarla aunque
parezca más barata. Explicar qué evidencia podría cambiar la elección.

En la FDA, al contrastar el borrador y antes de programar, el coordinador
consulta la [memoria de errores](16-memoria-errores.md) con una descripción
breve y saneada. Incorpora al plan los avisos aplicables y su prueba o explica
por qué se descartan. Anota también si faltan coincidencias o la consulta falla.
La revisión comprueba esas decisiones. Al cerrar, identifica en la ficha los
fallos corregidos que convendría registrar. Usar el alcance autorizado. Esta
consulta local no añade una aprobación ni transfiere información entre proyectos.

Si el aprendizaje puede servir en otro contexto, seguir el [manual 21](21-transferencia.md).
Revisar procedencia y vigencia en origen. Proponer solo una regla general
con datos sintéticos y referencia pública apta para compartir. En destino
contrastar el contrato y reproducir el caso. Exigir autorización propia, WP
y PR de adopción revisada con fusión humana. Mantener el expediente de cada
proyecto en su repositorio. Una simulación no acredita esos permisos.

Si la tarea afecta a funciones Python y el alcance permite la lectura, el
coordinador usa el [descubrimiento local](17-descubrimiento.md) al preparar
el plan. Busca en los directorios saneados de código y pruebas, comprueba los
indicios en las fuentes y deja en el WP la revisión, el alcance y las referencias
útiles o las lagunas encontradas. Un resultado vacío se limita a ese análisis.
Los detalles del destino permanecen en su repositorio.

Antes de programar, el coordinador [comprueba la reutilización](18-reutilizacion.md).
Contrasta lo solicitado con las opciones encontradas y deja en el WP la
decisión, su motivo, alternativa, compatibilidad y pruebas. Si se dispone del
descubrimiento Python autorizado, preparar la consulta y revisar el plan local
en la misma copia. Resolver las dudas con evidencia o registrar el impedimento
y elevar las decisiones materiales. En otros casos, documentar el contraste
manual y su cobertura. El revisor comprueba que la decisión y las pruebas
corresponden al comportamiento real. La consulta no autoriza cambios.

El planificador comprueba que el encargo está listo. El coordinador deja su
conclusión en el WP antes de programar. Si hay incertidumbre material y el encargo
lo cubre, una segunda opinión de planificación en lectura puede cuestionar el
plan y sus pruebas. Consignar el motivo, el perfil y el resultado. No supone
otra revisión completa de la candidata ni concede permiso de escritura. Sin
autorización para esa consulta, documentar la comprobación del coordinador y
elevar las decisiones pendientes según las reglas vigentes.

## 3. Gates antes de ejecutar

| Gate | Evidencia necesaria |
|---|---|
| Encargo | WP aprobado, revisión de origen fija, resultado, rutas, exclusiones, comandos, riesgo y rollback. |
| Autoridad | Acciones incluidas, quién ejecuta/revisa/publica e identidad del humano que acepta y fusiona. La autorización queda registrada en el repo destinatario. |
| Presupuesto | Techo y fuente de coste admitida antes de invocar al autor; sumar intentos y revisiones, con margen dentro del techo. Sin gasto nuevo autorizado no se crean servicios ni se hacen llamadas de pago. |
| Runtime | Claude Code conforme a ADR-001; versión, acceso y disponibilidad comprobados sin leer secretos. Codex como coordinador no implica migración de runtime. |
| Entorno | Entorno desechable con escritura limitada al proyecto y pruebas; sin credenciales de GitHub/producción, sin home del operador montado y sin permisos de fusión, despliegue o administración. |
| Red y datos | Datos sintéticos o autorizados; red del código bajo prueba cerrada salvo destinos explícitos imprescindibles. La conexión del runtime al proveedor del modelo se distingue del acceso del código a la red. No se presume aislamiento por usar worktree. |
| Verificación del perímetro | Pruebas inocuas negativas demuestran denegación fuera de la raíz y de red no autorizada, sin intentar leer secretos. Registrar capacidades reales y fallos; ninguna solicitud de escalación amplía el piloto. |
| Aceptación | Casos que fallan antes y pasan después, regresiones pertinentes y demostración reproducible; evaluador conservado fuera de la autoridad de modificación del implementador. |

Un gate pendiente deja el WP sin ejecutar. La preparación de lectura puede
continuar; no se construye un orquestador para solucionar el gate por defecto.
Si el entorno disponible no puede cumplirlo, reducir la tarea o elegir un
entorno existente apto mediante decisión concreta. No declarar capacidades
instaladas por la mera existencia de este manual.

## 4. Contrato y autorización agrupada

Un WP breve en el repositorio destinatario fija: objetivo, aceptación,
permitidos/prohibidos, base Git, herramientas/red/datos, presupuesto, ciclos,
responsables, verificación y rollback. El operador aprueba el resultado,
prioridades y límites; la revisión técnica no se delega a su intuición.

La aprobación puede incluir los pasos reversibles enumerados: rama, ejecución,
pruebas, registro de evidencias, C1/C2, publicación y apertura de PR. No implica
fusión, despliegue, compras, permisos, migraciones destructivas ni cambios de
contrato. Una sola aprobación de alcance no elimina los controles técnicos de
las herramientas ni autoriza a eludirlos.

Si el destinatario utiliza `ACTIVE`, el operador registra su transición dentro
del acto autorizado de apertura y la revierte al cerrar; el implementador no
la puede modificar. `ACTIVE` de `fda-template` sigue en reposo. Contrato y
pruebas de aceptación se fijan antes de implementar, y el revisor contrasta
contra esa versión, no contra una modificación propuesta por el autor.

Si el encargo afecta a un área cubierta, se recomienda consultar la
[biblioteca de regresiones](13-biblioteca-regresiones.md) antes de fijar la
aceptación. Si el WP acuerda usarla, registrar en el contrato áreas, riesgo y
motivo, identificadores, comandos y revisión del catálogo junto con los casos
propios. Conservar las expectativas y repetir esa selección tras cada corrección,
sin retirar casos para lograr un aprobado. Las pruebas obligatorias se mantienen
con independencia del uso de la biblioteca.

Para la [selección automática](20-regresiones-automaticas.md), declarar en
el plan las rutas técnicas afectadas y el riesgo. En QA contrastar las rutas
con el cambio real, ampliar la selección si procede y ejecutar los casos.
Conservar el plan inicial, comparar identificadores y justificar los huecos
de cobertura. Repetir tras cada corrección. Si se corrige un fallo, guardar
la prueba que lo reproduce y sus resultados antes y después, con la revisión
del ciclo. Revisar la fuente antes de admitirla en la biblioteca.

## 5. Ejecución, revisión y entrega

| Al terminar | Quién comprueba y con qué decide |
|---|---|
| Análisis y plan | Coordinación contrasta necesidad, alternativa, aceptación, límites y coste previsto. El operador autoriza el perímetro. |
| Implementación | El autor reproduce el caso, muestra el cambio y ejecuta las pruebas fijadas. |
| QA | QA contrasta los criterios, los casos de error y las regresiones. Un fallo queda abierto con pasos para reproducirlo. |
| Revisión y corrección | La revisora independiente contrasta el contrato fijado, el diff y las evidencias. Tras corregir se repiten pruebas y revalidación enfocada. |
| Entrega | Coordinación distingue verificación local, controles remotos, fusión y aceptación de uso. La decisión de integración corresponde al humano. |

Para cada cambio Python con acceso autorizado, incluir la
[comprobación de duplicaciones](19-duplicaciones.md) en los comandos de
verificación del WP. Comparar la base fijada con cada candidata confirmada
en Git, incluidas las correcciones. Cubrir las raíces donde podría existir
la función original, además de las modificadas. QA registra las dos revisiones,
cobertura y avisos. El revisor contrasta cada coincidencia con la decisión
de reutilización, documenta copias a resolver, similitudes legítimas o dudas
y comprueba los resultados omitidos. Un aviso no veta la fusión, ni autoriza
refactorizar fuera de alcance. Un fallo de análisis no cuenta como revisión
correcta. En otros lenguajes registrar la cobertura manual.

Para [comparar entregas](22-metricas.md), fijar antes del trabajo la
referencia, el perfil, las oportunidades y el periodo de observación.
En el cierre contrastar el uso real, las causas de defectos y las medidas
con sus fuentes. Separar la fusión técnica de la aceptación de uso.
Registrar las lagunas incluso cuando todas las pruebas hayan pasado.

Al pasar de fase, anotar resultado, referencia de prueba y [consumo acumulado](10-coste-por-fase.md)
en la evidencia del WP. Aprovechar primero pruebas automáticas. Un paso mecánico
no requiere otra llamada al modelo. Si falta evidencia, no darlo por verificado.

El implementador desarrolla y prueba dentro del perímetro. Una única revisión
Astra con contexto nuevo y solo lectura evalúa contrato, corrección y evidencia;
añade la lente de seguridad según riesgo. Para IAM, seguridad crítica o
decisiones difíciles de revertir, hace falta criterio técnico humano antes de
ampliar el piloto, que actualmente excluye esas mutaciones.

Tras hallazgos, C1/C2 se registran antes de empezar y la misma revisora verifica
correcciones y efectos directos. Los fallos de arranque se etiquetan para medir
su causa, pero no borran costes ni reinician el contador establecido por
DEC-010. Tras C2 sin conformidad se replantea; no se abre C3 por silencio.

Antes de publicar, el coordinador comprueba el diff completo contra el contrato
fijado, los resultados y la ausencia de datos sensibles. Se aprovecha
`check_scope` cuando su modo de lectura del contrato desde merge-base es
aplicable; si no, se registra la revisión explícita del alcance, sin fingir
que existe un check requerido. El ejecutor no posee la credencial de publicación.
La rama/PR y evidencias privadas permanecen en el repositorio destinatario.

El operador recibe demostración, límites, revisiones, coste y forma de revertir.
La integración es humana y respeta los checks existentes. Probar en aislamiento,
fusionar y poner a disposición de usuarios son hitos distintos; ninguno se da
por completado por el anterior.

## 6. Medición y aprendizaje

Antes de lanzar una ejecución, registrar el ID previsto con fase, capa, ciclo y
modelo. Con salida compatible, preparar la [captura local](12-captura-consumo.md)
en la misma ejecución, incluso cuando falle. Revisar la cobertura al cambiar
de fase, antes de reintentar y al cerrar. Una discrepancia o un coste ausente
requiere contrastar la fuente antes de autorizar gasto. Si se desconoce el
tiempo humano o la aceptación, conservar esa incertidumbre.

Una ficha por entrega: estado, resultado observable, tiempo transcurrido,
minutos humanos, fuentes de coste de autor/revisor, intentos fallidos,
correcciones, defectos e incidentes. Factura adicional, cuota de suscripción y
tiempo humano se informan separadamente. No hay cifra sin fuente.

DEC-001/004 siguen gobernando el coste de las ejecuciones. La excepción
documental de DEC-018 es solo WP-019 y no habilita un piloto con medición de
coste ausente. Las métricas humanas desconocidas se declaran como tales; no se
computan como cero ni permiten afirmar rentabilidad o cumplimiento de metas.

Revisar preparación a los dos días laborables de la fusión de WP-019 y resultados
a los diez, incluso si no hubo entrega. Son puntos de decisión, no autorización
para correr, ampliar gasto o declarar éxito. Un bloqueo persistente debe producir
una propuesta concreta de reducción, no otra plataforma general.

El coordinador consulta la hoja vigente y el último cierre, y aplica el
[seguimiento del rumbo](../03-hoja-de-ruta.md): al abrir,
vínculo del WP con el resultado útil y FDA reutilizada o fricción demostrada;
al cerrar, resultado/estado real, fricción o ninguna y siguiente paso en la ficha
existente, y resume ambos avances al operador en lenguaje claro. No exige
mejorar FDA en cada entrega ni abre formularios o gates.
La revisión independiente puede señalar una desconexión; preferencias laterales
no bloquean una entrega conforme. Alcance, coste y paradas vigentes se conservan.

## 7. Primera candidata y siguiente paso

**Prioridad vigente desde el 19-12-2026.** El operador exceptuó la regla de
alternancia durante el [segundo paréntesis de la FDA](../03-hoja-de-ruta.md).
Los desarrollos de producto siguen en pausa hasta terminar los siete puntos y
confirmar la vuelta con el operador. Cada entrega necesita su propia autorización,
contrato y presupuesto. WP-026 permite [ensayar perfiles por fase](14-seleccion-modelos.md)
en la FDA con proveedores simulados, sin cambiar el ejecutor ni autorizar gasto.
WP-027 documenta una [comparación ciega](15-aprendizaje.md) sin instalar la
instrucción ensayada. Su fusión cerró el primer paréntesis. WP-028 cubre
la memoria preventiva integrada por PR 96. WP-029 incorporó por PR 97 el
descubrimiento local de funciones Python. WP-030 incorporó por PR 98 la
comprobación de reutilización al planificar. WP-031 incorporó los avisos de
duplicación por candidata en PR 99. WP-032 incorporó la selección automática
de regresiones en PR 100. WP-033 incorporó por PR 101 el ensayo de transferencia
entre contextos aislados. WP-034 mide recurrencia, reutilización y consumo,
con el balance de la serie en la hoja de ruta. Tras la fusión humana del
punto 7 y la confirmación expresa de vuelta a producto,
recuperar el último compromiso del producto según el balance de la ruta.
La secuencia histórica que figura a continuación no sustituye ese compromiso.

[La preparación de knowledge-base](../../evidence/WP-019/piloto-kb.md) identifica
un defecto pequeño y criterios verificables. Tras aceptar WP-019, el siguiente
trabajo es fijar su contrato, presupuesto y entorno en el repositorio
destinatario. No copiar allí toda la documentación de FDA; enlazar esta versión
e incorporar solo las reglas y controles aplicables.

Después de esa mejora técnica se acuerda un recorrido útil de AI-Comercial-System.
Hasta cinco entregas aportan una muestra exploratoria, sin retrasar el producto
hasta completar la muestra. Agent OS y la infraestructura nueva requieren una
necesidad observada o una garantía indispensable para la siguiente operación.

## 8. Excepción aceptada y continuación condicionada

WP-020 incorpora [la decisión](../../specs/decisions/DEC-019-preparar-autoria-codex.md),
[el ADR](../../specs/adr/ADR-002-autoria-codex-supervisada.md), el
[contrato de referencia](../../evidence/WP-020/contrato-continuacion-propuesto.md)
y [la aceptación humana](../../evidence/WP-020/autorizacion-adopcion.md).
La publicación está autorizada. ACTIVE y el producto siguen intactos.

Solo para esa C4, después de fusión humana, la elección de runtime y el gate de
entorno del editor se sustituyen por Codex nativo de confianza supervisada:
GPT-6.1 Sol medium, seis rutas por política y revisión posterior, permisos de
host más amplios y ausencia de separación técnica acreditada de credenciales.
El operador aceptó expresamente esa diferencia; no es una barrera física por
archivo ni una garantía instalada. El resto de instancias conserva los gates
ordinarios de arriba. No se modifican perfiles, permisos o hooks.

La excepción de coste admite cuota Codex desconocida, APTO técnico y PR privada
bajo DEC-019 §4, sin cierre económico, cero ficticio o nuevas APIs de pago.
El código y sus pruebas permanecen exclusivamente en Docker endurecido sin
red/home/credenciales/socket; su perímetro real se verifica antes de ejecutar.
El oráculo y las regresiones siguen fijados por hash y cualquier cambio invalida
la candidata. Docker no demuestra confinamiento del editor nativo.

Tras la fusión, coordinación fija la enmienda y permiso ya recibido en el
repositorio privado y comprueba base, modelo, entorno, alcance y pruebas. No
pide otra confirmación para pasos aprobados. Solo tras gates conformes versiona
C4 abierta y empieza el autor, máximo operativo 45 minutos hasta su candidato.
La misma Astra del producto revalida hallazgos y efectos directos. C4 se consume
aunque falle; sin C5 automática. PR privada solo si APTO, fusión humana.

Cambio material o gate fallido: parar según manual 05. Esta composición no
habilita audio, micrófono, proveedores, despliegue o nueva infraestructura.

## 9. Corrección puntual autorizada del escáner en WP-020

La PR #88 detectó un falso positivo histórico sobre un SHA-256 de integridad,
confirmado por la misma Astra. La [decisión C3](../../specs/decisions/DEC-019-preparar-autoria-codex.md)
y el [recibo humano](../../evidence/WP-020/autorizacion-C3.md) autorizan una sola
tercera corrección documental. No es una excepción general de los pilotos.

Solo se incorpora .gitleaksignore con el fingerprint exacto del contrato. No
se excluyen reglas, archivos enteros o hallazgos futuros. La enmienda y apertura
se versionan antes del archivo; se congela C3_CONTRACT_BASE conservando la base
original. El verificador existente contrasta por separado las dos etapas y se
revisa también el diff completo, sin cambiar CI, permisos o historia.

La misma revisora comprueba la excepción y sus efectos. Solo seis comprobaciones
locales conformes, revisión y checks remotos verdes de la cabeza publicada
permiten retirar el borrador. Un nuevo hallazgo exige parar, no extender el
ignore. C3 se consume aunque falle; no hay C4 documental automática. Cuota
Codex desconocida y sin facturación adicional. La C4 privada continúa esperando
fusión humana y sus gates; esta corrección no ejecuta producto.

## Comprobación previa a la presentación en la instancia WP-043

Antes de presentar la candidata, coordinación fija su OID y el impacto de los dos
tramos. QA ejecuta las pruebas directas y vincula cada ruta sin cobertura a
sus casos en esa revisión. Coordinación exige el resultado `apto` del
[control de prevención](26-prevencion.md), incluidas la consulta de memoria
vigente, las tres pruebas de las lecciones y la ejecución del selector. Conserva
los dictámenes originales y remite la misma revisión a los controles de la instancia.
