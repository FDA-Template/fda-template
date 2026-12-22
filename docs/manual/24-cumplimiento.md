[Volver al manual](MANUAL.md)

# 24 — Comprobar el cumplimiento de una entrega

Antes de presentar una candidata local, coordinación puede cotejar sus objetos Git con el contrato, el perfil de fábrica y los recibos de esa misma revisión. Un cambio de commit exige obtener evidencia para el nuevo OID. El operador decide la aceptación, la publicación y la integración.

## Preparar el expediente

1. **Antes de autoría**, fija el proyecto, WP, rama, base del mandato, contrato aprobado, oráculo independiente, perfil y lock instalado. Registra el commit que instala el contrato como base contractual. Conserva los bytes y sus SHA-256 fuera del alcance de autoría.
2. **Al cerrar la candidata**, prepara una copia Git independiente con los objetos y la rama local apuntando al OID examinado. Puede ser un repositorio ordinario con directorio `.git` propio o una réplica bare con `HEAD` simbólico. Coordinación custodia la asociación entre el proyecto y esa copia. Usa una configuración local saneada, sin filtros externos, alternates, promisor, grafts ni red. Protege la copia y los recibos frente a escrituras durante toda la comprobación.
3. **Después de las pruebas**, conserva la salida observada como `pruebas.txt`. QA registra el resultado, los recuentos, el OID y la huella de esa salida. Revisión examina la misma candidata en lectura, incluye seguridad y referencia el recibo de QA. Coordinación coteja los cuatro contextos y los modelos con las llamadas efectivas.
4. **Cierra el manifiesto** con las huellas de esos archivos exactos, incluidos espacios y saltos de línea. Conserva su SHA-256 por un canal externo bajo control de coordinación. Para cada entrega, usa un directorio de custodia propio, separado tanto de la copia Git como de la distribución FDA de confianza. Una huella elegida junto con la candidata carece de valor como ancla independiente.

Los archivos de custodia son regulares, sin enlaces físicos o simbólicos. El máximo por archivo, contrato o lock es de 128 KiB. Usa rutas físicas a directorios independientes. Cada JSON se codifica en UTF-8 y tiene claves únicas, incluso en objetos anidados. Los esquemas de custodia son cerrados. Los OID Git son 40 dígitos hexadecimales minúsculos y las huellas SHA-256 tienen 64. Los identificadores de contexto admiten de 1 a 160 caracteres ASCII imprimibles sin espacios, incluida la barra.

## Archivos de custodia

| Archivo | Campos y procedencia |
|---|---|
| `manifiesto.json` | `version` entera igual a 1, `proyecto` en la forma `organizacion/repositorio`, `wp` en la forma `WP-NNN`, `rama` en la forma `wp/WP-NNN-descripcion`, OID `base`, `base_contrato` y `candidata`, ruta `contrato` y `contrato_sha256`, `perfil_sha256`, `lock_sha256`, `qa_sha256`, `revision_sha256`, `pruebas_sha256`, `contexto_plan` y `contexto_autor`. |
| `perfil.json` | Objeto de política reproducido abajo. La huella del manifiesto se calcula sobre la serialización custodiada. |
| `pruebas.txt` | Registro de pruebas ejecutadas sobre el OID candidato. Se cotejan todos sus bytes. El archivo debe tener contenido. |
| `qa.json` | `wp` y `candidata` del manifiesto, `rol` igual a `qa`, `modelo` igual a `gpt-6.2-astra`, `contexto` propio, `resultado` igual a `conforme`, `pruebas_sha256`, enteros `total` y `correctas` iguales y entre 1 y 10000. |
| `revision.json` | `wp` y `candidata` del manifiesto, `rol` igual a `revision`, `modelo` igual a `gpt-6.3-astra`, `contexto` propio, `resultado` igual a `conforme`, `qa_sha256`, `seguridad` y `solo_lectura` con el booleano `true`. |

Los literales del perfil fijan la procedencia de la distribución y su política de operación.

```json
{
  "revision": "998770f3a3554d9e9869c898d2e78cba9c2bc6d7",
  "verificador": "scripts/ciclo_supervisado.py",
  "sha256": "686719cb3b6e40c11005cf6673e234d30d67fb21e65f6d28a5c5d5223f18bd34",
  "roles": {
    "plan": "gpt-6.2-astra",
    "autor": "gpt-6.2-astra",
    "qa": "gpt-6.2-astra",
    "revision": "gpt-6.3-astra",
    "coordinacion": "Codex"
  },
  "contextos_separados": true,
  "revision_solo_lectura": true,
  "seguridad": true,
  "correcciones": 2,
  "producto_autorizado": false,
  "publicacion": false,
  "autofusion": false,
  "entrada": "docs/PROCESO-FDA.md"
}
```

En un proyecto con lock, `fda.lock.json` debe estar presente con los mismos bytes en las tres revisiones. Su campo `project` identifica el proyecto, `repository` vale `https://github.com/FDA-Template/fda-template`, `revision` coincide con la del perfil y `perfil_local` reproduce el objeto completo. Se admiten metadatos adicionales en la raíz del lock. El único caso de `lock_sha256` nulo corresponde a la propia fábrica, identificada por `FDA-Template/fda-template`, con el lock ausente en los tres árboles.

## Obtener el dictamen

Usa Python 3 en modo aislado, Git local y una distribución FDA revisada que incluya este control y sus auxiliares fijados. Desde un directorio de coordinación, proporciona la copia Git, la custodia y la huella recibida por el canal independiente.

```sh
python3 -IB "${COPIA_FDA:?}/scripts/cumplimiento.py" \
  "${REPLICA_GIT:?}" "${CUSTODIA:?}" "${SHA256_MANIFIESTO:?}"
```

| Salida | Código | Decisión |
|---|---:|---|
| `CONFORME` | 0 | Conservar el OID, la huella y la salida junto con los recibos para la decisión del operador. |
| `DENEGADO` | 1 | Detener la presentación. Cotejar primero el ancla y las fases, después rama, bases, contrato, lock, perfil y cambios efectivos. |
| `USO` | 2 | Corregir el número de argumentos posicionales. |

El control comprueba la rama, el orden ancestral y el contrato regular y único `work-packages/WP-NNN-*.md` en la base contractual y en la candidata. Evalúa cada ruta que cambia desde la base del mandato y desde la base contractual, incluidos el origen y el destino de renombres. Aplica las reglas de los apartados de archivos permitidos y prohibidos. Deniega cambios en enlaces, gitlinks, árboles vacíos, ACTIVE, lock y rutas de gobierno protegidas. Un listado Git de más de 16 MiB supera el límite local. [Gramática de alcance](03-redactar-un-wp.md)

La protección de gobierno incluye `specs/adr/`, `specs/decisions/` y `work-packages/_TEMPLATE.md`, incluso si el contrato permite esas rutas. En ambos rangos, un archivo regular existente conserva su modo Git, también cuando cambia su contenido. Añadir o quitar el bit de ejecución deniega la entrega aunque los bytes sean idénticos. Un archivo regular en una ruta nueva debe tener modo `100644`, incluso si procede de un renombre o una copia. Para los renombres y copias que identifica Git, el modo debe coincidir entre origen y destino.

El dictamen cubre los objetos Git fijados. La limpieza del árbol de trabajo, la verdad de los recibos, la identidad de los participantes y la integridad del equipo dependen de la custodia. El operador mantiene la distribución fiable separada del destino. Si faltan el oráculo, el origen independiente del ancla o la revisión de seguridad de ese OID, coordinación registra la entrega como pendiente. Archivar después la evidencia en otro commit crea una candidata nueva. Para adoptar el control en otro proyecto, abre un expediente externo con su contrato, su lock instalado y sus propios recibos. [Ciclo supervisado](23-ciclo-supervisado.md)
