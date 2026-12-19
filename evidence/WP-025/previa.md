# Preparación de WP-025

El 19-12-2026 el operador confirmó la fusión de PR 92, pidió el punto 4 y
autorizó WP-025 completo desde reposo. Incluye autoría Codex, catálogo y
selección por riesgo, casos de interfaz, pruebas, manual, ruta, evidencias,
revisión independiente de Astra en lectura, hasta dos correcciones y publicación
de rama y PR para fusión humana. Aceptó 0 EUR adicionales y cuota desconocida
de la sesión para esta entrega. Sin lanzar modelos de pago, tocar productos,
ACTIVE, agentes, CI o permisos. Continúa la pausa de producto.

## Preparación

- Objetivo observable, alcance con exclusiones y once entradas permitidas.
- Seis comandos fijos sin intervención, criterios A a E medibles.
- Presupuesto y máximo de dos correcciones declarados. Decisiones y ADR identificados.
- Coordinación eligió reutilizar los métodos originales en vez de copiar su
  contenido. Las expectativas y las trazas de ensayo se fijan en archivos
  distintos. Riesgo alto para el ensayo completo por la entrada de observaciones
  y el impacto de una prueba omitida en decisiones posteriores.
- Base verificada ce68a6ad95a55029e0ac751e8a68abd5c8f9d0f0. El commit
  a1bfa2d01b50e1d7b6251f0d75de43d1b8a405e9 solo añade el contrato.
  Pruebas iniciales y ensayo fijados en 5aa6325f0727d5dcd03e15c9e4394f0e02f8eae5.
  El [plan de demostración](plan.json) se obtuvo sobre 65bbcce antes de
  la batería formal, con salida 0 y 55 ID previstos. Conserva el objeto JSON
  original con sangría para lectura. Comando utilizado

```bash
python3 -I -B scripts/regresiones.py WP-025 plan --areas todas --riesgo alto
```

## Perímetro previo

Pruebas con Python 3.11 aislado en macOS, entorno vacío salvo PATH, HOME
inexistente y LC_ALL=C. Red y escritura de archivos denegadas, salvo salida
al dispositivo nulo. Sin acceso a datos de /Users y del área temporal salvo
directorios de la ruta de trabajo, Git del clon limpio, scripts, pruebas de
diagnóstico, finops y regresiones, ejemplos del manual, evidencia de WP-025
y los dos archivos concretos ya utilizados en los WP anteriores.

```text
Conexión a 127.0.0.1:1 -> PermissionError
Creación en raíz -> PermissionError
Lectura directa de CLAUDE.md -> PermissionError
Lectura del extracto de consumo autorizado -> WP-018
Lectura del ejemplo de diagnóstico -> PR 90
Git HEAD -> ce68a6ad95a55029e0ac751e8a68abd5c8f9d0f0
Proceso hijo Python -> 42
EXIT 0
```

Ejecución previa a la implementación. Ruta temporal normalizada a <repo>.

```text
python3 -I -B -m unittest discover -s tests/regresiones -v
test_regresiones (unittest.loader._FailedTest.test_regresiones) ... ERROR

======================================================================
ERROR: test_regresiones (unittest.loader._FailedTest.test_regresiones)
----------------------------------------------------------------------
ImportError: Failed to import test module: test_regresiones
Traceback (most recent call last):
  File "/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/unittest/loader.py", line 407, in _find_test_path
    module = self._get_module_from_name(name)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/unittest/loader.py", line 350, in _get_module_from_name
    __import__(name)
  File "<repo>/tests/regresiones/test_regresiones.py", line 10, in <module>
    import regresiones as r  # noqa: E402
    ^^^^^^^^^^^^^^^^^^^^^^^
ModuleNotFoundError: No module named 'regresiones'


----------------------------------------------------------------------
Ran 1 test in 0.000s

FAILED (errors=1)
EXIT 1
```
