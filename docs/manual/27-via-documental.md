# 27 — Clasificar una corrección documental

Para una corrección de formato, coordinación puede abreviar el resumen de entrega y concentrar las pruebas pertinentes en la nota afectada. El operador autoriza el encargo antes de autoría. QA prueba la candidata y un revisor independiente comprueba sobre ese mismo OID el significado, el riesgo bajo y el alcance. Ambos conservan los recibos que exige [el capítulo 24](24-cumplimiento.md).

## Preparación

1. Fija por un canal externo el WP, las bases, la rama y el permiso del operador. Conserva los bytes originales de `permiso.json` y su SHA-256 antes de la autoría. El esquema tiene exactamente cinco campos, como en este ejemplo sintético. Sustituye las bases por los OID completos de los commits custodiados.

   ```json
   {"wp":"WP-900","base":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","base_contrato":"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb","rama":"wp/WP-900-guia","via_breve":true}
   ```

2. Obtén la distribución externa de confianza de WP-039 en la revisión `956783deedb7b94871c7b9b54b167038c4f153de`. Conserva juntos `scripts/cumplimiento.py` y sus tres auxiliares `ciclo_supervisado.py`, `scope_rules.py` y `check_scope.py`. El clasificador fija la huella del control. El control coteja los bytes de cada auxiliar que carga.
3. Prepara tres directorios físicos disjuntos e inmutables durante la consulta. En la réplica Git local y completa deja la rama apuntando a la candidata. Usa configuración saneada, sin objetos prestados, red ni filtros externos. En la custodia conserva el permiso y el expediente de WP-039. Recibe el ancla del manifiesto del custodio independiente. En el tercer directorio conserva la FDA revisada.

```sh
python3 -IB scripts/via_documental.py WP-900 "${OID:?}" "${REPLICA_GIT:?}" \
  "${COPIA_FDA:?}" "${CUSTODIA:?}" "${SHA256_MANIFIESTO:?}" "${PERMISO_SHA:?}"
```

## Decidir con el resultado

| Resultado | Código | Significado |
|---|---:|---|
| `{"via":"breve"}` | 0 | Con permiso, pruebas, revisión y WP-039 conformes, preparar el resumen breve para la decisión del operador. |
| `{"via":"completa"}` | 1 | El permiso pide la vía completa o el cambio conforme excede la excepción de formato. Seguir el proceso completo. |
| `{"via":"detenida"}` | 2 | Resolver la falta de autoridad, datos, identidad o conformidad y conservar la evidencia antes de continuar. |

El alta solo puede añadir el contrato y, opcionalmente, la instancia regular. Después debe cambiar un solo archivo regular preexistente con modo `100644`, directamente bajo `docs/notas/`, de nombre ASCII simple terminado en `.txt`. Los dos blobs serán distintos, UTF-8 no vacío de hasta 16 KiB y texto imprimible con finales LF o CRLF. El lector compara sus contenidos después de convertir CRLF a LF y normalizar Unicode a NFC. Por ejemplo, al cambiar únicamente los finales de línea de una nota, QA verifica los dos blobs, prueba que normalizados coinciden y documenta el OID. Un cambio de una sola palabra exige la vía completa.

La evaluación usa los objetos versionados. Un cambio local del checkout carece de valor probatorio. Un OID nuevo requiere pruebas, revisión y dictamen propios. El clasificador mismo es software y su entrega sigue la vía completa. La decisión de presentar, publicar, fusionar o aceptar queda en manos del operador. [Volver al manual](MANUAL.md)
