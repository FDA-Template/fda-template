# Procedencia del registro de pruebas

El control de alcance detectó una posible copia C052 de la verificación de WP-032. Se comprobó que la ejecución de WP-037 produjo de nuevo la tabla común de 53 casos y que no cambió ningún archivo de WP-032. El primer registro íntegro está en b65b4b65 y tiene SHA-256 53626fdd0d5d507fdad1a4962c6a6d7bf2aba00ed46ea2e5a7bc8bceca77a0f1. Se conserva esta incidencia para revisar falsos positivos del detector de copias.

Para el informe de esta rama se serializó la salida de regresiones en una sola línea JSON y se comprobó la igualdad de todos los datos tras decodificar. Los comandos, revisión, casos y códigos permanecen identificables y se recortan espacios finales de presentación. No se alteró check_scope, su selección de copias ni su contrato.

La recepción inicial b65b4b65 arrojó este resultado reproducido.

```text
VIOLACION
{"motivo": "fuera_de_permitidos", "patron": null, "rol": "origen", "ruta": "evidence/WP-032/verificacion.log"}

```

Diferencia completa de 367fb4a2 a b65b4b65. Solo se añadieron datos de ejecución.

evidence/WP-037/perimetro-0.txt
evidence/WP-037/verificacion.log

Se cotejaron las fuentes, pruebas y manual sin diferencias desde 367fb4a2. La cabeza posterior 5d78a4b0 quedó dentro del alcance tras documentar la coincidencia del registro. El proveedor de revisión recibió por error una cabecera anterior junto al control posterior. Repetir sobre una única candidata.
