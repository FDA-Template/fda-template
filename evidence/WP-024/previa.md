# Preparación de WP-024

El 19-12-2026 el operador confirmó la fusión de PR 91, pidió el punto 3 de la
hoja de ruta y autorizó WP-024 completo. Desde reposo, con autoría Codex,
captura de resultados de Codex y Claude, agrupación por fase, capa y modelo,
conciliación histórica, calculador, manual, ruta, pruebas y evidencia. Incluye
revisión independiente de Astra en lectura, hasta dos correcciones y publicación
de rama y PR para fusión humana. Aceptó 0 EUR adicionales y cuota desconocida
de la sesión para esta entrega. Sin lanzar modelos de pago, acceder a historiales
privados, tocar producto, ACTIVE, agentes, CI o permisos. Continúa el paréntesis.

## Comprobaciones de preparación

- Objetivo observable y caso real identificados en el contrato de WP-024.
- Alcance y exclusiones explícitos. Trece entradas concretas, incluida evidencia.
- Seis comandos fijos sin intervención, criterios A a E medibles.
- Presupuesto y máximo de dos correcciones declarados. Decisiones y ADR identificados.
- Coordinación eligió procesar stdout de una invocación por encima de la
  transcripción manual o del acceso permanente a cuentas. Para evitar arrastres
  se acota Claude a sesiones nuevas e independientes. Los modelos y capas de
  la sesión de escritorio no se presumen observables.
- Base verificada 45cba57c08a527debdec483044d8bca2ce2b6626. El commit
  41f6ca681469b1b96cd9418d5837abe15f8e72a4 solo incorpora el contrato.
  Pruebas iniciales fijadas en b1c6b36d2be0d242a5cade3cef49b5b51eda6cf7.
  El código de WP-022 conserva su interfaz. El caso real usa solo el extracto
  público de R2 de WP-018, sin ejecutar trabajo histórico.

## Perímetro previo

Pruebas con Python 3.11 aislado en macOS, entorno vacío salvo PATH, HOME
inexistente y LC_ALL=C. Red y escritura de archivos denegadas, salvo el
dispositivo nulo. Sin acceso a datos de /Users y del área temporal salvo
directorios de ruta de trabajo, scripts, tests/finops, ejemplos del manual,
evidencia de WP-024 y exclusivamente el extracto cost-f1.json de WP-018.

```text
Conexión a 127.0.0.1:1 -> PermissionError
Creación en raíz -> PermissionError
Lectura directa de CLAUDE.md -> PermissionError
Lectura autorizada del extracto -> WP-018
Proceso hijo Python -> 42
EXIT 0
```

Antes de implementar, comprobar la carencia del capturador. Ruta temporal
normalizada a <repo> en la traza.

```text
python3 -I -B -m unittest discover -s tests/finops -v -k codex_saneado
test_codex_saneado_y_estimacion_sin_doble_conteo (test_captura_uso.Captura.test_codex_saneado_y_estimacion_sin_doble_conteo) ... FAIL

======================================================================
FAIL: test_codex_saneado_y_estimacion_sin_doble_conteo (test_captura_uso.Captura.test_codex_saneado_y_estimacion_sin_doble_conteo)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<repo>/tests/finops/test_captura_uso.py", line 60, in test_codex_saneado_y_estimacion_sin_doble_conteo
    p = self.plan()
        ^^^^^^^^^^^
  File "<repo>/tests/finops/test_captura_uso.py", line 50, in plan
    return self.cli(self.codex, lineas(*self.inicio, self.fin))
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<repo>/tests/finops/test_captura_uso.py", line 43, in cli
    self.assertEqual(proc.returncode, code, proc.stderr)
AssertionError: 2 != 0 : /Library/Frameworks/Python.framework/Versions/3.11/Resources/Python.app/Contents/MacOS/Python: can't open file '<repo>/scripts/captura_uso.py': [Errno 2] No such file or directory


----------------------------------------------------------------------
Ran 1 test in 0.036s

FAILED (failures=1)
EXIT 1
```
