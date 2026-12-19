[← Manual](MANUAL.md)

# 11 — Diagnóstico de una entrega

Al retomar un WP, pedir a coordinación qué se ha probado, qué está integrado,
qué ha aceptado la persona usuaria y qué decisión sigue pendiente. El
[lector local](../../scripts/diagnostico.py) produce un índice en JSON sin
modificar el repositorio. Antes de decidir, comprobar los enlaces y los
avisos. Registrar lo relevante en la ficha que ya use el encargo si procede.

## Ejemplo reproducible

Desde la raíz de un clon completo y de confianza de la FDA con Python 3.11 y
Git, ejecutar el ejemplo con la [observación de la PR 90](../../evidence/WP-023/pr-90.json).

```bash
python3 -I -B scripts/diagnostico.py WP-022 --repo FDA-Template/fda-template --revision cf70bddd206f8297a3051d08545c009ea2ee7adb --pr < evidence/WP-023/pr-90.json
```

**Lectura del resultado.** En esa revisión WP-022 sigue en revisión y ACTIVE
está en reposo. La [PR 90](https://github.com/FDA-Template/fda-template/pull/90)
se integró. El [último registro de pruebas](../../evidence/WP-022/verificacion-C1.log)
corresponde a C1 con seis salidas correctas en una revisión anterior a la
cabecera de la PR. Comprobar qué cambió desde entonces, consultar la decisión
de aceptación de uso y reconciliar el estado antes de dar el encargo por cerrado.
La ausencia de una ficha reconocible deja la aceptación desconocida.

## Consultar otro encargo

```bash
python3 -I -B scripts/diagnostico.py WP-022 --repo FDA-Template/fda-template
```

El WP siempre es explícito. Sin `--revision` se resuelve HEAD una sola vez.
Para una consulta reproducible, pasar el SHA completo de la revisión del destino
que se quiera comprobar, normalmente main actualizado. La herramienta ignora
los cambios sin confirmar. No consulta el remoto ni actualiza el clon. El
operador identifica el repositorio con `--repo` y verifica la procedencia del
clon. Sin observación de PR, el número que figure al final del mensaje de alta
del contrato, por ejemplo `(#90)`, es solo una referencia para localizarla.
La PR de alta y la de entrega pueden ser diferentes.

**Contraste con GitHub.** Cuando esté autorizada la consulta, coordinación
obtiene solo los metadatos de la PR de entrega. Ejemplo para la FDA con GitHub
CLI ya autenticado. La parte de red corresponde a la consulta externa de
coordinación. Ejecutar el lector en su perímetro sin credenciales. Para repetir
el resultado posteriormente, conservar en el destino autorizado los campos
seleccionados, la fecha de consulta y el SHA de la revisión analizada.

```bash
gh api repos/FDA-Template/fda-template/pulls/90 --jq '{repo:.base.repo.full_name,head_repo_full_name:.head.repo.full_name,number,base:.base.ref,head:.head.ref,head_sha:.head.sha,merge_commit_sha,state,merged}'
```

Entregar el objeto obtenido por entrada estándar con `--pr`, como en el ejemplo
reproducible. Mantener el número, el nombre de repositorio y la revisión del
destino correctos. No enviar el cuerpo de la PR ni credenciales. Los campos
son los de [pr-90.json](../../evidence/WP-023/pr-90.json), hasta 65 536 bytes
UTF-8 sin claves repetidas. El lector comprueba los datos aportados, sin
autenticar su origen ni garantizar que sigan vigentes.

## Qué comprueba

| Elemento | Interpretación |
|---|---|
| Contrato | Un único Markdown del WP en work-packages, con título e identificador coincidentes, estado y base Git si consta. La revisión de origen debe pertenecer al historial consultado. |
| ACTIVE | Ignora comentarios y líneas vacías. Si falta el archivo hay un aviso. Un valor nulo sin ese aviso indica reposo. El lector nunca cambia la activación. |
| Último intento | Usa el número mayor entre los registros de verificación y las filas de ciclos reconocidas. C0 representa el registro inicial. Un ciclo posterior sin registro propio queda sin pruebas acreditadas. |
| Pruebas | Compara los comandos del único bloque bash de Verificación con las marcas de comando, SHA completo y salida de la última ejecución. Solo reconoce una orden por línea. Un fallo, una línea perdida o un SHA mezclado impiden mostrar una serie correcta. |
| PR e integración | Se admite una PR del mismo repositorio, destino main y rama wp/WP-NNN-descripcion. Exige fusión declarada en PR cerrada y commit de integración presente en la historia consultada. Una PR abierta puede tener un SHA provisional que se ignora. |
| Aceptación | Hace falta una decisión explícita ligada al repositorio, WP, PR e integración observada. Un visto bueno técnico o una fusión por sí solos dejan la decisión de uso pendiente de comprobación. |

El lector reconoce en `evidence/WP-NNN/` los archivos `verificacion.log`,
`verificacion-C1.log`, `verificacion-C2.log` y los ciclos numerados posteriores
sin conceder autorización para abrirlos. En `ciclos.md` reconoce filas de tabla
con el número C seguido de dígitos positivos en la primera columna y estado
`abierto` o `cerrado` en la quinta. Ver el [ejemplo de C1](../../evidence/WP-022/ciclos.md).
Si se dispone de una decisión explícita, puede consultarse una ficha opcional
`aceptacion.json` versionada en ese directorio. Ejemplo ficticio de formato.

```json
{"repo":"ejemplo/demo","wp":"WP-123","pr":45,"merge":"1111111111111111111111111111111111111111","decision":"pendiente"}
```

Las decisiones reconocidas son `pendiente`, `aceptada` y `rechazada`.
Conservar la evidencia humana original. La ficha es una declaración que
requiere contraste, no una firma ni un requisito nuevo para entregar.
El lector no la crea. Las evidencias históricas en otros formatos requieren
lectura manual. No importar datos privados a la plantilla.

## Límites y salidas

El lector usa objetos Git, ignora el árbol de trabajo y rechaza enlaces
simbólicos en los archivos leídos. Admite archivos UTF-8 de hasta 2 000 000 bytes.
Nunca ejecuta órdenes del WP. Un registro correcto solo describe sus salidas
en el SHA indicado. No verifica la autenticidad del registro, el contenido de
las pruebas, los controles de GitHub o la equivalencia de dos revisiones.

- **0** indica que se produjo el informe. Leer `avisos` y `decisiones`.
- **2** indica datos inválidos, contrato ambiguo o lectura imposible.
- **3** indica un informe con avisos al usar `--estricto`.

Ningún código autoriza ejecutar, corregir, fusionar o cambiar el estado del WP.
