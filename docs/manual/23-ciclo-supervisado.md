# 23. Entrada obligatoria al ciclo supervisado

Coordinación abre el expediente antes de convocar al primer perfil. Para WP-038 se requieren dos encargos sintéticos, A y B, en ese orden. La aceptación exige demostrar que una prueba aprendida en A cambió el plan de B y se ejecutó en B.

## 1. Fijar la entrada

1. Registrar en `evidence/WP-038/instancia.md` la decisión humana, el contrato, la base `5518b5b31f1631c53d73f91d07293b5a52bc92f1`, las rutas permitidas y prohibidas y los límites del manual 05. Abrir una rama local. Conservar contrato y evaluación congelados bajo custodia externa a la candidata.
2. **P0** consulta la memoria preventiva antes de planificar. Registra consulta, fuentes, huellas, prevención aplicable y regresiones seleccionadas. ERR-001 de WP-022 ya exige una sola diferencia entre control y variante. Los 38 archivos inspeccionados sustentan la reutilización de consulta, selección de regresiones, captura de uso, diagnóstico y control de alcance.
3. **QA0** entrega en lectura el diseño de aceptación independiente para ambos ejercicios. Coordinación fija los casos en `oraculo.json`, conserva sus huellas y congela la evaluación antes de implementar. Registra los casos reservados fuera del contexto de autoría.
4. Abrir un recibo por intervención con WP, ejercicio, ID, rol, modelo efectivo, contexto, entradas y salidas con SHA-256, resultado, revisión y uso disponible. Coordinación contrasta los recibos con la llamada y los archivos reales. Planificación, autoría, QA y revisión usan contextos distintos. Autoría y QA devuelven contenido en lectura. Coordinación coteja, transporta y verifica los bytes autorizados.

## 2. Ejecutar A y admitir la lección

**P-A** fija el plan. `validar(texto)` debe devolver exactamente `bool`. A acepta objetos JSON no vacíos con claves no vacías y valores enteros u objetos de igual forma. Excluye booleanos como enteros. **QA-A** reproduce el fallo inicial con el oráculo congelado y conserva candidata inicial, casos, salida y número positivo de fallos. **A0-A** propone la candidata corregida. Antes de cada corrección, coordinación versiona una apertura con fallo, alcance y número de intento. Rige un pase inicial y hasta dos correcciones por WP.

Coordinación ejecuta las pruebas de **QA-A** antes y después en copias aisladas. El control válido debe pasar. Añadir solo una clave duplicada debe provocar rechazo, incluso en profundidad, con igual valor o con grafías equivalentes tras desescape. Comprobar también JSON inválido y tipos ajenos. Registrar huellas de ambas versiones, oráculo, salidas, recuentos y recibo. **R-A** revisa en lectura, incluida seguridad, y revalida cualquier corrección.

Separar cuatro actos en el inventario local. QA documenta la **reproducción** con el caso que falló. Autoría **propone** una prevención concreta derivada del fallo observado. Coordinación registra la **admisión local** para B tras cotejar el antes/después y el recibo R-A, y fija los bytes y la huella de la lección. **P-B** acredita la **transferencia** mediante consulta fechada antes de la autoría de B. El antecedente ERR-001 se conserva como previo. Una propuesta por sí sola carece de autoridad normativa.

## 3. Reutilizar en B y comprobar la repetición

**P-B** cita la huella admitida, la candidata de A y el caso de B que aplicará la prevención. **QA-B** reproduce el fallo inicial. **A0-B** propone su contenido en lectura. B admite exactamente un objeto con la única clave `opciones`, cuyo objeto contiene únicamente `activo` con valor `true` o `false`. Aplicar los mismos criterios de rechazo de duplicados y de retorno exacto. Coordinación conserva la ejecución antes/después del caso transferido y del resto del oráculo. **R-B** revisa la entrega y las correcciones.

Al repetir la reutilización, recuperar el recibo anterior y recalcular desde los archivos las huellas de la fuente, lección, candidata de origen y oráculo fijado para el destino. Compararlas con las custodiadas **antes** de usar el material. Registrar ambas series y el resultado. Una deriva bloquea la reutilización. Conservar la discrepancia y devolverla a supervisión sin reemplazar la referencia. Para un encargo futuro se requiere una nueva entrada y admisión aplicable. Mantener el inventario en el expediente, fuera de `memoria/**`.

## 4. Conciliar y cerrar

Después de R-A y R-B, **A0** propone el comprobador de recibos, **QA0-final** aporta pruebas independientes y **R0** revisa por separado la mejora de proceso. El incorporador de `regresiones_auto.py` conserva sus dos fuentes históricas cerradas. Ningún contenido recibido se ejecuta como orden.

Coordinación congela `expectativa.json` a partir de sus recibos y suministra su SHA-256 desde fuera de la candidata. El lector compara con `observacion.json` dos archivos regulares sin enlaces, de hasta 128 KiB cada uno. Exige esquema cerrado, identidad y tipos exactos, sin duplicados. Verifica huellas hexadecimales minúsculas de 64 caracteres. Para WP-038 exige A y B, candidatas, oráculos y recibos QA distintos, la misma lección y `procede` nulo en A e igual a la candidata de A en B. Cada ficha acredita fallos previos positivos y de 1 a 10000 pruebas finales, todas correctas. Las fases `plan`, `autor`, `qa`, `revision` requieren los modelos contratados, contextos únicos y resultado `conforme`. El lector general admite una entrega unitaria.

Con Python 3.11 estándar, Git local y bash, coordinación ejecuta desde la raíz con las variables de custodia y base contractual ya fijadas y conserva salidas y códigos:

```bash
bash tests/governance/check-active.sh
python3 -IB evidence/WP-000/checks/check-manual.py
python3 -IB -m unittest discover -s tests/ciclo_supervisado -v
python3 -IB scripts/ciclo_supervisado.py WP-038 evidence/WP-038/expectativa.json evidence/WP-038/observacion.json "${HUELLA_CUSTODIA:?}"
python3 -IB scripts/regresiones_auto.py WP-038 ejecutar < evidence/WP-038/impacto.json
python3 -IB scripts/duplicaciones.py WP-038 5518b5b31f1631c53d73f91d07293b5a52bc92f1 HEAD scripts tests/ciclo_supervisado
python3 scripts/check_scope.py WP-038 "${CONTRACT_BASE:?}...HEAD"
```

El lector devuelve 0 por conciliación, 1 por discrepancia y 2 por uso o datos inválidos, sin trazas ni eco de entradas. Ensayar sustituciones y omisiones de una sola diferencia. Verificar las 53 regresiones de dependencias y las pruebas propias de rutas nuevas. Bloquear el dictamen favorable si falta evidencia.

Detener el trabajo afectado ante datos privados, riesgo de seguridad, deriva, pérdida del oráculo, cobertura insuficiente, prueba imposible, discrepancia de revisión o cambio de alcance, autoridad o presupuesto. Registrar causa y devolver al operador. Para reanudar, verificar la restitución de las condiciones congeladas o recibir una nueva decisión si cambiaron. Al agotar correcciones, cerrar el intento. Para revertir, conservar el expediente y descartar la rama provisional manteniendo la base. Volver a producto requiere decisión humana propia.
