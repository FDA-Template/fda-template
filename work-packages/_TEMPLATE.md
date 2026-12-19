# WP-XXX — <título>

estado: draft | ready | in_progress | in_review | done | blocked
prioridad: P0 | P1 | P2
agente_responsable: implementer     agente_revisor: code-reviewer
requisitos: [REQ-...]               adr: [ADR-...]
presupuesto_max_eur: 75             max_ciclos_correccion: 2

<!--
CÓMO USAR ESTA PLANTILLA
- Copia a work-packages/WP-XXX-descripcion.md y rellena TODAS las secciones.
- Definition of Ready: sin objetivo, alcance, archivos permitidos, comandos de
  validación y criterios de aceptación, el WP NO pasa a 'ready'.
- La sección "Archivos permitidos" la aplica .claude/hooks/guard.sh de forma
  determinista: lo que no esté listado, no se puede escribir. No es una
  recomendación.
- Guía para redactar un buen WP: docs/manual/03-redactar-un-wp.md
-->

## Objetivo y contexto

<!-- Una frase con el ESTADO FINAL, no la actividad.
     Bien: "El endpoint /pagos rechaza importes negativos con HTTP 400."
     Mal:  "Mejorar la validación de pagos."
     Debajo, el contexto mínimo para entenderlo sin preguntar. -->

<!-- En el objetivo: resultado útil y FDA reutilizada o fricción demostrada.
     «Sin cambio de FDA necesario» es válido; no añade un gate. -->

<!-- Antes de implementar, contrastar con el objetivo. Qué se reutiliza, opción
     mínima, alternativa si procede, motivo y señal para reconsiderar. Indicar
     quién revisó el plan y el resultado. Para cada fase, prueba, responsable,
     perfil previsto, fuente de uso y reserva para revisar. Manual 09 y 10.
     Solo una segunda opinión de planificación si está prevista y autorizada. -->

<!-- Memoria preventiva (manual 16). Antes de programar en la FDA, anotar
     los ID recuperados, decisión, prevención y prueba prevista, o indicar
     ausencia de coincidencias, omisiones o consulta no disponible.
     Usar una descripción saneada del trabajo. -->

<!-- Transferencia entre proyectos (manual 21), si procede. En origen revisar
     procedencia, vigencia, derecho a compartir y ejemplo sintético sin datos
     privados. En destino registrar compatibilidad, versión de la lección,
     pruebas, autorización del WP, revisión de código y PR de adopción.
     Revalidar si cambia la versión. No copiar el expediente entre proyectos
     ni confundir una simulación con permiso, fusión o aceptación de uso. -->

<!-- Descubrimiento (manual 17). Para Python y dentro del alcance autorizado,
     anotar revisión y directorios consultados, candidatas con ruta y línea,
     usos y pruebas relevantes, dudas y omisiones. Indicar si no se encontró
     nada o no se pudo analizar. Mantener los detalles privados en destino. -->

### Decisión de reutilización antes de programar

<!-- Manual 18. Para cambios pequeños basta una justificación breve en el WP.
     Con descubrimiento autorizado, enlazar el plan local revisado y su huella
     cuando el alcance lo permita. Sin herramienta, indicar revisión manual. -->

- Necesidad y condiciones límite frente a lo encontrado:
- Decisión (reutilizar, ampliar, extraer o crear), candidata, motivo y alternativa:
- Usos que se deben conservar, pruebas existentes, prueba prevista y dudas:

<!-- Si se extrae, identificar consumidores. Si se crea, explicar descartes y
     búsqueda complementaria. Al revisar, contrastar decisión y pruebas con
     el código y repetir la comprobación si cambia la base del plan. -->

## Alcance (incluido / fuera de alcance)

**Incluido:**
-

**Fuera de alcance:**
<!-- Explícito. Lo que no se escribe aquí acaba implementándose "de propina". -->
-

## Archivos permitidos

<!--
SEMÁNTICA DE ESTA SECCIÓN — es un contrato ejecutable, no una descripción.
La aplica .claude/hooks/guard.sh (preventivo) y la aplicará scripts/check_scope.py
(post-hoc sobre el diff, sucesor de WP-002). La igualdad final exige una
biblioteca única; hasta la convergencia rige el subconjunto temporal de DEC-012.

FORMATO
  · Un patrón por línea, empezando por "- " (guion + espacio).
  · Tras retirar el marcador se recortan SOLO espacios ASCII o tabuladores de
    los extremos. TODO el contenido restante es el patrón ejecutable.
  · NO existen comentarios ni anotaciones inline. "#", "(", ")" y backticks
    son literales; los backticks no decoran rutas y nunca se eliminan.
  · Las explicaciones van en una línea separada que no empiece como elemento
    de lista, preferiblemente con "Nota:".
  · "ninguno", "none", "n/a" y "-" son sentinelas exactos de lista vacía;
    deben aparecer solos. En permitidos, lista vacía es error fail-closed.
  · Un elemento iniciado con "*" o "+" es contrato malformado, no una lista
    alternativa. Norma y tabla vinculante: DEC-012.

  CASO DISCRIMINANTE
    Entrada "docs/(draft).md" → autoriza SOLO docs/(draft).md
    Entrada "docs/** # nota"  → "# nota" es parte literal del patrón
    Nota: solo manuales → no produce ningún patrón

  TRANSICIÓN
  · Hasta que el guard consuma la biblioteca única, los contratos aprobados,
    admitidos o activos usan el subconjunto de DEC-012: sin "#", paréntesis,
    backticks ni metadatos inline; "-" solo como sentinela; sin whitespace
    Unicode salvo espacio ASCII o tabulador.

RUTAS
  · Siempre RELATIVAS A LA RAÍZ del repositorio, sin "./" inicial.
      Bien: docs/manual/**        Mal: ./docs/manual/**   Mal: /docs/manual/**
  · Rutas absolutas dentro del repo se normalizan a relativas antes de comparar.
  · Rutas absolutas FUERA del repo se deniegan siempre, estén o no listadas.

COMODINES
  · *   coincide con cualquier cosa EXCEPTO el separador "/"
        src/*.py        →  sí: src/a.py          no: src/sub/a.py
  · **  coincide con cualquier cosa, INCLUIDO "/"
        docs/**         →  sí: docs/a.md, docs/x/y/z.md
  · ?   coincide con exactamente un carácter que no sea "/"
  · Un patrón terminado en "/" cubre todo su contenido:  build/  ≡  build/**
  · El resto de caracteres son literales: los metacaracteres de regex (. + ( ) [ ] etc.)
    NO tienen significado especial.  CLAUDE.md coincide solo con CLAUDE.md.

  ⚠️ Esto NO es fnmatch de Python: en fnmatch "*" también cruza "/", lo que haría
     que "src/*" cubriera "src/a/b/c.py". Aquí no. La semántica es la de los globs
     de shell con globstar, que es más restrictiva y por tanto más segura.

PRECEDENCIA
  · "Archivos prohibidos" GANA siempre sobre "Archivos permitidos".
  · Lo que no coincide con ningún patrón permitido, se deniega (lista blanca).

TRAVERSAL Y ENLACES
  · Una ruta tiene TRAVERSAL si y solo si, al separarla por "/", ALGUNO de sus
    componentes es exactamente ".." — dos puntos y nada más.
        Traversal:     ..    ../x    docs/../x    docs/..
        NO traversal:  notas..md   ..oculto.md   bar..   foo../bar
    Una subcadena ".." dentro de un nombre legítimo NO es traversal.
  · Se deniega coincida o no con un patrón, y se comprueba ANTES que
    "Archivos prohibidos" y "Archivos permitidos": es una decisión de buena
    formación de la ruta, no de allowlist.
  · Un componente ".." NUNCA se resuelve contra el que le precede.
    docs/../docs/x.md conserva su ".." y se deniega, aunque el plegado hubiera
    caído dentro del alcance.
  · La comprobación es puramente TEXTUAL: no se consulta el sistema de archivos
    (nada de realpath, abspath, stat, readlink ni comprobación de existencia).
  · Separar por "/" es la ÚNICA operación que esto introduce sobre la ruta. El
    tratamiento de ".", de los separadores duplicados, de los iniciales y
    finales y de las mayúsculas NO cambia.
  · Norma vinculante y tabla de conformidad de 8 casos:
      specs/decisions/DEC-002-semantica-de-traversal.md
  · Los symlinks NO amplían el alcance: un enlace situado dentro de una ruta
    permitida que apunte fuera de ella NO autoriza a escribir en el destino.
    Escribir a través de un symlink cuyo destino real cae fuera del alcance es
    una violación del contrato aunque la ruta del enlace esté permitida.
  · No crees symlinks que salgan del alcance del WP. Si necesitas uno, es señal
    de que el alcance está mal definido: detente y solicita decisión.

MAYÚSCULAS
  · La comparación distingue mayúsculas. Ojo en macOS: APFS suele ser
    case-insensitive, así que "claude.md" y "CLAUDE.md" son el MISMO archivo en
    disco pero patrones DISTINTOS para el matcher. Escribe las rutas con la
    capitalización exacta del repositorio.

BUENAS PRÁCTICAS
  · Lista lo mínimo que el cambio necesita. Ser generoso aquí anula el control:
    "src/**" en un WP que toca un archivo convierte el guard en decoración.
  · "Todo el repo" NO es una lista válida y no pasa la Definition of Ready.
  · Antes de aprobar el WP, prueba en seco cada ruta que preveas tocar:
      echo '{"tool_name":"Write","tool_input":{"file_path":"RUTA"}}' \
        | .claude/hooks/guard.sh; echo "exit=$?"     # 0 = permitido, 2 = bloqueado
-->
-

## Archivos prohibidos

<!-- Prohibición explícita: gana sobre "permitidos". Útil cuando un glob amplio
     debe tener excepciones. Escribe "ninguno" si no aplica. -->
- ninguno

## Contratos técnicos (interfaces, schemas, eventos, invariantes)

<!-- Firmas, tipos, formatos de evento, invariantes que deben seguir siendo
     ciertos después del cambio. Si el WP no cambia contratos, dilo. -->

## Entorno autorizado (herramientas, comandos, red, secretos)

- Herramientas:
- Comandos:
- Red: NINGUNA salvo lista explícita
- Secretos: NINGUNO salvo lista explícita

## Verificación (comandos de validación + criterios de aceptación medibles)

<!-- Manual 22. Para comparar, fijar antes la referencia, perfil de riesgo
     y alcance, ventana de observación, causas previas y oportunidades.
     Al cerrar, documentar por WP el uso observado de cada oportunidad,
     causas confirmadas y ciclos. Referenciar minutos humanos, tokens y
     coste USD con su estado y fuentes. Usar null para lagunas, distinguir
     fusión de aceptación y separar cualquier serie sintética. -->

<!-- Manual 20. Si se usa la selección automática, fijar riesgo y motivo,
     revisión, rutas técnicas, fuente de entrada e ID previstos antes de
     implementar. Adaptar WP y entrada en los comandos de verificación.
     python3 -I -B scripts/regresiones_auto.py WP-XXX plan < cambio.json
     python3 -I -B scripts/regresiones_auto.py WP-XXX ejecutar < cambio.json
     En QA y cada corrección, comparar las rutas con el diff, mantener los
     casos iniciales, ampliar según impacto y explicar exclusiones, omisiones
     y rutas no cubiertas. Si hay un fallo nuevo, aportar la prueba con su
     fallo previo, éxito posterior y ciclo revisado para evaluar su alta. -->

<!-- Manual 19. Cuando se analice Python, incorporar al bloque de comandos
     la siguiente línea con el WP, SHA completo de base y raíces autorizadas
     reales. Usar la herramienta de confianza. Repetir tras cada corrección.
     python3 -I -B scripts/duplicaciones.py WP-XXX SHA_BASE HEAD scripts
     Cubrir tanto las funciones previas como las nuevas. No usar una copia
     de trabajo sin confirmar como si fuera HEAD. -->

**Comandos** (ejecutables en headless, sin interacción, código de salida significativo):

```bash
```

**Criterios de aceptación** (verificables por un tercero, sin interpretar):

- [ ]

## Evidencias exigidas (qué debe aparecer en evidence/WP-XXX/)

- [ ] Salida íntegra de cada comando de validación, con su código de salida
- [ ] `cost.md` con el coste de la sesión
- [ ]

<!-- Por fase, resultado y evidencia, capa, modelo real, consumo acumulado,
     fallos y correcciones. Marcar lagunas. Conservar cost.md como registro.
     Cierre en una línea de la ficha existente con inicio, demo, decisión,
     esfuerzo humano, coste, aprendizaje o fricción y siguiente paso. Distinguir
     revisión, fusión y aceptación. Sin informe ni aprobación adicionales. -->

<!-- Duplicaciones. Registrar revisiones, raíces, omisiones, avisos y decisión
     por coincidencia frente al plan. Explicar similitudes legítimas, cobertura
     manual o límites. Los avisos por sí solos no son un bloqueo. -->

<!-- Al cerrar, indicar la prueba realizada y si alguna corrección merece
     una ficha nueva, revisión o retirada. Respetar el alcance del WP. -->

## Condiciones de parada específicas

<!-- Además de las generales de CLAUDE.md, las propias de este WP. -->
-

## Migración / rollback

<!-- Cómo se revierte si sale mal. Si no hay migración, escribe "no aplica". -->
