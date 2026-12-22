Resultado del alcance original antes de la enmienda y de C1.
OK
{"base": "7e19e5b2f62453db61bc293e783d5baaf203a4d1", "contrato": "work-packages/WP-035-raices.md", "contrato_blob": "d186bb3402c52170fce8688859f51768ee2f0e56", "head": "e46f456a8a2c0b5c466e892edaed15654a15b499", "merge_base": "7e19e5b2f62453db61bc293e783d5baaf203a4d1", "violaciones": [], "wp": "WP-035"}

Se cotejó el texto completo de la función en la línea 54 y la referencia de la línea 89, y el fichero de prueba completo respecto a WP-030. Solo difiere la clave huella del ejemplo. El operador autorizó el único archivo adicional antes de tocarlo. El alcance enmendado se comprueba por separado a partir de 81e5912d6d787082319679227c4d829800e9cc96.

Contraste externo adicional en C2 sin alterar el oráculo fijado. Se adjunta contraste-C2.json sobre el mismo SHA que la batería. En un repositorio efímero se crea paquete_demo con un archivo y 4998 hermanos vacíos. Se añade un hermano y luego otro en revisiones sucesivas. El directorio .git cuenta solo en local. Los tres lectores aceptaban un padre superior a 5000 en C1. En C2 se acepta el límite y se rechaza el exceso con código 2 sin traza ni datos parciales. Sin opción se compararon byte a byte la salida estándar y el error, además del código, con la base limpia 5518b5b3, usando reutilizacion-media.json de la base y los campos de entrada correspondientes a cada comando. Referencias, huella y estado coherente coinciden.
Además del plan inicial se ejecutaron scripts/regresiones_auto.py WP-035 plan y ejecutar con impacto-real.json, que incluye los tres lectores y el archivo de pruebas nuevo. Ambos devuelven 1 por falta de mapa en las posiciones 2 y 4. Las 53 seleccionadas pasaron. Las dos rutas no mapeadas, reutilización y raíces, tienen baterías propias adicionales de 20 y 10 pruebas superadas. No se afirma cobertura automática completa ni se cambia el mapa cerrado de la base. El log de la batería contractual y los resultados de esta comprobación adicional son distintos y se conservan ambos.

Comprobación independiente después de QA-C2 y sin cambios de código. En un repositorio efímero se construyeron árboles Git con mktree -z. Se comparó cada commit consigo mismo con --paquete paquete_demo. La opción sin paquete no se modifica. En el recorrido Git de la raíz, el límite heredado cuenta filas de ls-tree -r (archivos), a diferencia del inventario local. Por favor, contrasta si la aceptación con 5001 entradas entre carpetas y archivos y el rechazo de nombre ajeno no UTF-8 son bloqueos del alcance según el contrato. No habrá más ediciones técnicas en este WP sin otra decisión. Resultados exactos del ensayo
{
  "revision": "c3ea5894574cf004dbf4134f07eace1f343f4ba1",
  "casos": [
    {
      "caso": "control",
      "entradas_con_directorios": 1,
      "salida": 0,
      "resultado": "{\"estado\": \"sin_avisos\", \"avisos\": [], \"omitidos\": 0, \"archivos_base\": 1, \"archivos_candidata\": 1, \"funciones_base\": 1, \"funciones_candidata\": 1, \"triviales_base\": 0, \"triviales_candidata\": 0, \"wp\": \"WP-035\", \"base\": \"617d0377945bafef04bc3ccfc3d0b5bff78d534c\", \"candidata\": \"617d0377945bafef04bc3ccfc3d0b5bff78d534c\", \"raices\": [\"paquete_demo\"], \"entradas_excluidas_base\": 0, \"entradas_excluidas_candidata\": 0}",
      "error": ""
    },
    {
      "caso": "2500 subdirectorios y 2500 archivos",
      "entradas_con_directorios": 5000,
      "salida": 0,
      "resultado": "{\"estado\": \"sin_avisos\", \"avisos\": [], \"omitidos\": 0, \"archivos_base\": 1, \"archivos_candidata\": 1, \"funciones_base\": 1, \"funciones_candidata\": 1, \"triviales_base\": 0, \"triviales_candidata\": 0, \"wp\": \"WP-035\", \"base\": \"7804abc2b7dabe6b905ce43c585a35ded472ec6f\", \"candidata\": \"7804abc2b7dabe6b905ce43c585a35ded472ec6f\", \"raices\": [\"paquete_demo\"], \"entradas_excluidas_base\": 2499, \"entradas_excluidas_candidata\": 2499}",
      "error": ""
    },
    {
      "caso": "2500 subdirectorios y 2501 archivos",
      "entradas_con_directorios": 5001,
      "salida": 0,
      "resultado": "{\"estado\": \"sin_avisos\", \"avisos\": [], \"omitidos\": 0, \"archivos_base\": 1, \"archivos_candidata\": 1, \"funciones_base\": 1, \"funciones_candidata\": 1, \"triviales_base\": 0, \"triviales_candidata\": 0, \"wp\": \"WP-035\", \"base\": \"aa7a5cf809858ca8cd0c7519057acd350bca1b9a\", \"candidata\": \"aa7a5cf809858ca8cd0c7519057acd350bca1b9a\", \"raices\": [\"paquete_demo\"], \"entradas_excluidas_base\": 2500, \"entradas_excluidas_candidata\": 2500}",
      "error": ""
    },
    {
      "caso": "hermano ajeno con byte no UTF-8",
      "entradas_con_directorios": 1,
      "salida": 2,
      "resultado": "",
      "error": "Revisiones, alcance o fuentes no válidos. Consulta el manual 19."
    },
    {
      "caso": "alias de mayúsculas",
      "entradas_con_directorios": 1,
      "salida": 2,
      "resultado": "",
      "error": "Revisiones, alcance o fuentes no válidos. Consulta el manual 19."
    }
  ]
}
