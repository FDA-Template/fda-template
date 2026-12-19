# Preparación de WP-033

PR 100 integrada en 92dc4b68eead31e560690868b61644601ea4ad59. El árbol coincide con la
cabecera de entrega de WP-032. Desde la revisión probada solo se añadieron
su verificación y su acta. La ficha histórica sigue en revisión y la
aceptación de uso no se deduce de la fusión.

El operador autorizó el ensayo el 19-12-2026 desde reposo, con delegación
puntual a Codex, cuota de sesión desconocida y sin gasto añadido para
verificación y PR. [Contrato](../../work-packages/WP-033-transferencia.md) en el commit
7cdfbef2875af03aee1691cbbaf787541473f24e. Objetivo acotado a un intercambio
sintético con cinco criterios, doce entradas de alcance, exclusiones, once
comandos sin interacción y vuelta atrás por PR. Riesgo alto, con revisión
independiente de código y seguridad y dos correcciones máximas.

## Decisión técnica anterior a la implementación

- La consulta «Transferir una lección de claves repetidas. Validar JSON y
  argumentos de consola sin ejecutar pruebas al planificar» recuperó
  ERR-001, ERR-003 y ERR-006. Se comprueban una repetición aislada, opciones
  de identidad y la separación de lecturas entre procesos.
- Sobre scripts, tests/memoria, tests/regresiones_auto y tests/finops se
  analizaron 19 archivos y se excluyó una entrada. Se localizaron
  [leer y validar_registro](../../scripts/memoria_errores.py#L25) y
  [leer_fijado](../../scripts/regresiones_auto.py#L48). El lector de
  diagnóstico opera sobre texto ya cargado. Se prefirió el de memoria por
  su límite antes de decodificar. Los auxiliares se prueban a través de
  sus consumidores y de las suites originales.
- «Transferir lección» no devolvió candidatas. Tras contrastar memoria y
  selector, WP-030 indicó coherente crear el intercambio con huella
  446e248a64e2d2c212faa2856fa786426159c89d2c58685bbf0c7996ec9e28df.
  Una lista cerrada reduce la superficie de divulgación. Una redacción
  libre o la copia de expedientes no preservaría esta garantía.

## Cobertura y aceptación fijadas

El primer plan de riesgo alto con scripts/transferencia.py,
tests/transferencia/test_transferencia.py, scripts/memoria_errores.py,
scripts/coste_fases.py y scripts/regresiones_auto.py dio salida 1, rutas sin
cobertura 1, 2 y 3. La suite nueva cubre las dos primeras y se repite
tests/memoria para la tercera. El [plan de dependencias](../../tests/transferencia/dependencias.json)
de las dos últimas conservó los 53 ID en el mismo orden y dio salida 0.
Se añade la suite del selector automático. Los consumidores leen las dos
entradas JSON de ejemplo. No se atribuye al mapa cobertura de rutas nuevas.

Pruebas y ejemplos fijados en 17d8f4375beb8e1b71f39f5f5876c971cf27bba1. La primera
ejecución de `python3 -I -B -m unittest discover -s tests/transferencia -v` dio salida 1 con
`ModuleNotFoundError: No module named 'transferencia'`. El módulo aún
no existía. El contraste funcional se demuestra con ambos lectores.

Python aislado en macOS, sin red ni escritura de archivos, con Git local,
scripts, memoria, ejemplos, pruebas y registros de FDA autorizados. Para
la [demostración](aislamiento.md) se restringió la lectura por proceso.
Coordinación verifica alcance, reposo y enlaces. El [registro](verificacion.log) conserva
las líneas del manual y del informe de las 53 regresiones como cadenas
JSON. Ver la [comprobación de alcance](alcance.md).
