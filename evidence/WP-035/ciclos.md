# C1 abierta el 22 de diciembre de 2026 antes de invocar al autor

La suite de descubrimiento y la de duplicaciones fallaron por aplicar comprobaciones nuevas a llamadas sin permiso opcional con mocks históricos. La de reutilización falló por huella desactualizada preexistente. Mantener el rechazo de ancestros enlazados en ambas revisiones bajo el permiso. Conservar exacta la vía histórica por defecto. La única modificación al JSON autorizado es sustituir la huella previa por f2f9a17668d25b5f496093f52d660186a8b3a6586bb83d4e3ca8972b88d76c05 tras cotejo de fuentes. No cambiar el comportamiento para aceptar huellas obsoletas.

IDs C1-autor, QA-C1 y R0 en el mismo alcance y presupuesto. Repetir las comprobaciones completas.

## C1 cerrada con hallazgos de QA. C2 abierta el 22 de diciembre de 2026 antes del autor

H1, limitar el inventario adicional de los directorios padre, incluida la lectura Git antes de materializar la salida. H2, conservar el plan inicial de dependencias y añadir una selección sobre el diff técnico real con pruebas propias donde no hay mapa. H3, cotejar la vía sin opción byte a byte con la base sin afectar al oráculo. IDs C2-autor, QA-C2 y R0. C2 es la última corrección autorizada. No cambiar el ejemplo ni las pruebas fijadas.

## C2 cerrada sin conformidad el 22 de diciembre de 2026

Resultado de QA-C2 y R0 en lectura sobre la revisión 69c8df617f6faab2041430d817e6934b48dccf59. Se han agotado dos correcciones de dos. Se detiene el WP. No hay permiso de integración. Solo el operador puede decidir su replanteamiento.

- F1. El recorrido de Git con permiso explícito admite 2500 directorios y 2501 archivos. Las filas recursivas cuentan únicamente los archivos. Se debe respetar el límite de 5000 entradas sumando ambos y conservar la compatibilidad sin permiso.
- F2. La inspección del padre interpreta los nombres ajenos como UTF-8 obligatorio. Un hermano ajeno con un byte no UTF-8 impide analizar el paquete válido. La grafía y la detección de alias deben mantenerse.

Se conserva la reproducción en git-C2.json. Las baterías verdes no anulan los hallazgos independientes. El oráculo inicial, el ejemplo de reutilización y las ramas de otros expedientes se mantienen intactos.

## C3 excepcional · WP-035

| Ciclo | Origen | Hallazgos | Apertura UTC | Estado | Techo |
|---|---|---|---|---|---|
| C3 | 57942f79f21f5f2daf0c797f29c885d2a37f9f51 | F1 y F2 de R0 | 2026-12-22T09:14:19+00:00 | cerrado | 3 de 3, sin C4 |

Decisión humana en c3/decision.md y copia externa de coordinación. Solo el lector Git con permiso de paquete y el expediente de las dos comprobaciones. Se preservan las dos correcciones consumidas.

Cierre de C3 el 2026-12-22T09:24:24+00:00. La única propuesta de autor quedó en 7d06ca547cee565e9c5341ee6f91a588595e9fc3. QA-C3 emitió APTO y R-C3 emitió APTO en revisión independiente de lectura y seguridad sobre 4c0dc01ab6bd1fe6f8d53e07c341cc52c44e6299. Se agota el techo de tres. No hay C4, publicación ni fusión autorizadas. Dictamen y evidencia en c3/.
