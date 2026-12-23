# 25 — Reanudar desde el diario de un WP

Un único custodio serializa los intentos y conserva la rama, el commit inicial y la punta autorizada fuera de la sesión. Prepara una réplica Git local completa, independiente e inmutable durante la consulta, con configuración saneada, sin alternates, grafts, objetos prometidos, filtros externos ni red. Invoca el lector de confianza desde coordinación.

```sh
python3 -IB scripts/reanudacion.py WP-900 "${REPLICA_GIT:?}" "${INICIO:?}" "${OID:?}"
```

En INICIO el contrato regular de la rama está en curso. El diario sintético `evidence/WP-900/pasos.json` puede comenzar con `{"wp":"WP-900","pasos":["preparar","medir"],"eventos":[]}`. El lector coteja el mismo contrato, el orden de los pasos y el prefijo del diario en cada commit de la línea custodiada, hasta cien revisiones contando ambos extremos. Archivos locales, recibos sueltos y conversaciones carecen de valor probatorio.

| Salida para el primer paso del ejemplo | Código | Decisión del custodio |
|---|---:|---|
| `{"estado":"pendiente","paso":"preparar"}` | 0 | Proponer ese paso a supervisión. |
| `{"estado":"incierto","paso":"preparar"}` | 1 | Detener cualquier reintento y reconciliar externamente el efecto. |
| `{"estado":"completo","paso":null}` | 0 | Conservar la punta y el informe para el operador. |
| `{"estado":"invalido","paso":null}` | 2 | Comprobar la identidad, los objetos y el historial antes de decidir. |

1. Tras obtener autorización, añade `{"paso":"preparar","estado":"iniciado"}` al diario. Versiona el inicio, fija la nueva punta bajo custodia y reléela en un proceso nuevo. Solo el custodio que acaba de registrar el inicio y conserva la exclusión durante todo el intento puede intentar el efecto autorizado.
2. Tras observar el efecto, conserva los bytes exactos de un recibo regular, por ejemplo `{"wp":"WP-900","paso":"preparar","resultado":"confirmado"}`, en `evidence/WP-900/recibos/preparar.json`. En el mismo commit añade `{"paso":"preparar","estado":"confirmado","sha256":"<huella de los bytes>"}`. Fija y relee la punta antes de pasar a `medir`.
3. Ensaya la interrupción entre ambas anotaciones. Un proceso nuevo sobre la misma punta debe devolver `incierto`, incluso tras colocar un recibo suelto en el checkout. Reconciliar el intento requiere evidencia externa de si el efecto ocurrió. Si la observación acredita el efecto, documenta la confirmación. Si falta certeza, mantén la parada.

El informe solo describe la evidencia. La prevención de una repetición depende de la exclusión entre custodios, el registro anterior al efecto y la conservación de la punta, también al cambiar de proceso. Los recibos del ejemplo son sintéticos. [Volver al manual](MANUAL.md)
