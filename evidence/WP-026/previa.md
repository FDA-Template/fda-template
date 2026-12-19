# Preparación de WP-026

El operador confirmó la fusión de PR 93 y autorizó WP-026 completo desde
reposo el 19-12-2026. Codex como autor de esta instancia, preparación, rama,
selección simulada por fase con permisos y presupuesto, pruebas, manual, ruta,
evidencias, revisión independiente en lectura por Astra, dos correcciones como
máximo y publicación de PR para fusión humana. Acepta 0 EUR adicionales y
cuota desconocida de sesión para verificación técnica y PR. Sin cambiar
ejecutor, productos, ACTIVE, agentes, CI o permisos ni usar proveedores de pago.

## Contrato y preparación

- Objetivo observable en las siete peticiones y sus límites, alcance y exclusiones explícitos.
- Diez entradas permitidas. Base main comprobada en 43ef163ec12059ad4a7f3e2768281e20b6e30b96.
- [Contrato](../../work-packages/WP-026-seleccion-modelos.md) fijado por separado en c73fcb2d4fc1f7aa1ca136305bb363a8f49c7757.
- Siete comandos sin interacción, criterios A a E medibles, coste, dos ciclos, ADR y decisiones identificados.
- Coordinación eligió un doble local para comprobar la selección y el momento
  de parada sin cambiar la ejecución real. Reutiliza el cálculo de WP-022.
  Los riesgos de permisos, datos de entrada y atribución justifican el nivel alto.
- Pruebas iniciales y ejemplo fijados en 6915afb7f3c094407928cea3d469cb347612f34a.
  El plan de la biblioteca se obtuvo con salida 0 mediante
  `python3 -I -B scripts/regresiones.py WP-026 plan --areas costes consumo --riesgo alto`.
  Los ID previstos en el contrato son COS-01, COS-02, COS-03, COS-04, COS-05, COS-06, COS-07, COS-08, COS-09, COS-10, COS-11, COS-12, DIA-01, DIA-02, DIA-03, DIA-04, DIA-05, DIA-06, DIA-07, DIA-08, DIA-09, DIA-10, DIA-11, DIA-12, DIA-13, DIA-14, DIA-15, DIA-16, DIA-17, DIA-18, DIA-19, USO-01, USO-02, USO-03, USO-04, USO-05, USO-06, USO-07, USO-08, USO-09, USO-10, USO-11, USO-12, USO-13, USO-14, USO-15, USO-16, USO-17, USO-18, USO-19.
- [Comparación](perfiles.json) con datos ficticios. El extracto conserva para
  cada perfil el comando, salida, totales y observaciones de fase, modelo,
  permiso y USD, en ese orden. Se repitió ahorro al final para comprobar la vuelta.

## Aislamiento

Python 3.11 aislado en macOS, entorno vacío salvo PATH, HOME inexistente y
LC_ALL=C. Sin red ni escritura de archivos, salvo salida al dispositivo nulo.
Lecturas de datos de /Users y del área temporal denegadas salvo la ruta de
trabajo, Git del clon limpio, scripts, pruebas de selección, regresiones,
diagnóstico y finops, ejemplos del manual, evidencia de este WP y los dos
archivos públicos de pruebas anteriores. Sondas de conexión local a 127.0.0.1
puerto 1, creación de un archivo en la raíz y lectura de CLAUDE.md.

```text
Red local denegada
Escritura en raíz denegada
Lectura fuera del ámbito denegada
evidence/WP-018/cost-f1.json lectura permitida
evidence/WP-023/pr-90.json lectura permitida
tests/regresiones/catalogo.json lectura permitida
scripts/coste_fases.py lectura permitida
c73fcb2d4fc1f7aa1ca136305bb363a8f49c7757
EXIT 0
```

## Prueba anterior a la implementación

Ejecutado `python3 -I -B -m unittest discover -s tests/seleccion -v` sobre las pruebas fijadas.
Ruta temporal del clon sustituida por <repo>.

```text
test_seleccion_modelos (unittest.loader._FailedTest.test_seleccion_modelos) ... ERROR

======================================================================
ERROR: test_seleccion_modelos (unittest.loader._FailedTest.test_seleccion_modelos)
----------------------------------------------------------------------
ImportError: Failed to import test module: test_seleccion_modelos
Traceback (most recent call last):
  File "/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/unittest/loader.py", line 407, in _find_test_path
    module = self._get_module_from_name(name)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/unittest/loader.py", line 350, in _get_module_from_name
    __import__(name)
  File "<repo>/tests/seleccion/test_seleccion_modelos.py", line 12, in <module>
    import seleccion_modelos as sm  # noqa: E402
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
ModuleNotFoundError: No module named 'seleccion_modelos'


----------------------------------------------------------------------
Ran 1 test in 0.000s

FAILED (errors=1)
EXIT 1
```
