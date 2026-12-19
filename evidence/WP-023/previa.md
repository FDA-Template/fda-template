# Preparación y autoridad de WP-023

El operador confirmó la fusión de PR 90 el 19-12-2026 y decidió terminar el
paréntesis de mejora antes de reanudar producto. Exceptuó expresamente para
ello la regla de alternancia de DEC-018 §6. Autorizó WP-023 completo, desde
reposo, con autoría Codex, diagnóstico de lectura, ruta, manual, pruebas y
evidencias, revisión independiente Astra en lectura, C1/C2 y publicación de
rama y PR para fusión humana. Aceptó cuota desconocida de sesión y 0 EUR
adicionales para esta entrega. No se toca producto, ACTIVE, CI, permisos ni se
invocan modelos de pago. La autoridad de ejecución no se extiende a otros WPs.

## Preparación

- Objetivo observable y caso real identificados en el contrato de WP-023.
- Incluido y excluido definidos. Ocho entradas permitidas con evidencia acotada.
- Seis comandos fijos en la sección de verificación. Criterios A a E medibles.
- Presupuesto y máximo de dos correcciones declarados. ADR y decisiones identificados.
- Coordinación eligió una lectura local de Git, sin servicio ni sincronización.
  Las pruebas no necesitan una consulta autenticada a GitHub.
- La rama se preparó en un clon limpio a partir de cf70bddd206f8297a3051d08545c009ea2ee7adb.
  El primer commit 0263cc2ac7d8e1186048e5809129ef90b8ca6788 solo añadió el WP.
- Casos y metadatos fijados en 4d8ef9d52d9be0e9a7e21e7a9367868a410cd3b8.
  Más tarde se añadieron cuatro casos sin modificar los originales.
- La observación de PR 90 se obtuvo el 19-12-2026 desde GitHub y se contrastó
  campo por campo con la consulta reproducible del manual 11. Los nueve valores
  coinciden. El diff de la revisión probada 49a9a1a a la cabecera 064092e se
  comprobó por separado en la rama original de WP-022. Solo cambiaron ciclos.md,
  resultado.md y verificacion-C1.log dentro de su evidencia.

## Aislamiento

Se comprobó sandbox-exec de macOS con entorno vacío salvo PATH, HOME inexistente
y LC_ALL=C. Red y escritura de archivos denegadas, salvo salida a /dev/null,
que Git requiere para abrir sus procesos. Se denegó lectura de datos de /Users
y del área temporal salvo la ruta de trabajo, Git del clon limpio, scripts,
tests/diagnostico y evidencia del WP. No se pasaron credenciales. Resultado
de la sonda previa tras permitir el dispositivo nulo, que al principio impedía
arrancar Git.

```text
Conexión a 127.0.0.1:1 -> PermissionError
Creación en raíz -> PermissionError
Lectura directa de CLAUDE.md -> PermissionError
git rev-parse HEAD -> cf70bddd206f8297a3051d08545c009ea2ee7adb
git ls-tree HEAD -- work-packages/ACTIVE -> 100644 blob 4e7dfcbda169bd331eb34aa5ec9717e1589ed921
EXIT 0
```

Se ejecutó la aceptación inicial antes de crear el módulo. Se normaliza la
ruta temporal en esta traza previa.

```text
python3 -I -B -m unittest discover -s tests/diagnostico -v
test_diagnostico (unittest.loader._FailedTest.test_diagnostico) ... ERROR

======================================================================
ERROR: test_diagnostico (unittest.loader._FailedTest.test_diagnostico)
----------------------------------------------------------------------
ImportError: Failed to import test module: test_diagnostico
Traceback (most recent call last):
  File "/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/unittest/loader.py", line 407, in _find_test_path
    module = self._get_module_from_name(name)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/unittest/loader.py", line 350, in _get_module_from_name
    __import__(name)
  File "<repo>/tests/diagnostico/test_diagnostico.py", line 10, in <module>
    import diagnostico as d  # noqa: E402
    ^^^^^^^^^^^^^^^^^^^^^^^
ModuleNotFoundError: No module named 'diagnostico'


----------------------------------------------------------------------
Ran 1 test in 0.000s

FAILED (errors=1)
EXIT 1
```
