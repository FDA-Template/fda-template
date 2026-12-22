# Procedencia del registro de pruebas

El control de alcance detectó una posible copia C052 de la verificación de WP-032. Se comprobó que la ejecución de WP-037 produjo de nuevo la tabla común de 53 casos y que no cambió ningún archivo de WP-032. El primer registro íntegro está en b65b4b65 y tiene SHA-256 f39b00af92ad7c29b6c53396315481a4712e1989a34f7b1fc7f9a6538d4b1828. Se conserva esta incidencia para revisar falsos positivos del detector de copias.

Para el informe de esta rama se serializó la salida de regresiones en una sola línea JSON y se comprobó la igualdad de todos los datos tras decodificar. Los comandos, revisión, casos y códigos permanecen identificables y se recortan espacios finales de presentación. No se alteró check_scope, su selección de copias ni su contrato.
