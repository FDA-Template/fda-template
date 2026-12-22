# WP-039 — Corrección C1

La candidata inicial `18566779d4712d1635dfef0f5b9a0e5434de44fc` daba `CONFORME` (0) en siete casos que debían rechazarse. La apertura de C1 identificó las rutas de gobierno y los permisos afectados. En la candidata corregida `39c1ccc4b0c2ea6a960126af11b5df72de7a103e`, QA confirmó `DENEGADO` (1) en los siete casos y la revisión técnica y de seguridad cerró ambos hallazgos. [Apertura de C1](apertura-C1.json) · [Resumen de WP-039](resumen.json)

## H1 — Rutas de gobierno permitidas por el contrato

La lista de permitidos del contrato incluía tres rutas protegidas. La candidata inicial admitía cambios en cualquiera de ellas. Para aislar la causa, el control válido conserva el contrato permisivo sin tocar esas rutas y obtiene `CONFORME` (0). Cada variante modifica únicamente una de las tres respecto al control. Cambiar `specs/adr/ADR-001.md`, `specs/decisions/DEC-001.md` o `work-packages/_TEMPLATE.md` debe dar `DENEGADO` (1), aunque el contrato lo permita. El método `test_c1_gobierno_permitido_por_contrato` compara el control con las tres variantes. [Prueba de origen](../../tests/cumplimiento/test_cumplimiento.py)

## H2 — Permiso ejecutable y cambios exclusivos de modo

La candidata inicial admitía añadir o quitar el bit de ejecución de un archivo regular, cambiar solo el modo del contrato y añadir un ejecutable. El control corregido compara los modos Git desde la base del mandato y desde la base contractual hasta la candidata. Exige conservar el modo de los archivos existentes y crear los archivos regulares con modo `100644`. [Reglas del control](../../docs/manual/24-cumplimiento.md)

El método `test_c1_transiciones_de_permiso` exige `CONFORME` (0) a las entregas con sus modos originales. Después compara el modo, el OID del blob y la ruta para aislar cada cambio. La muestra preexistente pasa de `100644` a `100755` o de `100755` a `100644`. En el tercer caso, el contrato pasa de `100644` a `100755` con los mismos bytes. Las tres transiciones deben dar `DENEGADO` (1). El método complementario `test_c1_ejecutable_nuevo` parte del control válido de la familia y comprueba el rechazo de una ruta nueva con modo `100755`. [Pruebas de origen](../../tests/cumplimiento/test_cumplimiento.py)

El oráculo final ejecutó 14 métodos. El selector histórico devolvió código 1 con cero pruebas seleccionadas para las cuatro rutas declaradas. La comprobación de los siete rechazos procede del oráculo específico de C1. [Resultados y cobertura](resumen.json)
