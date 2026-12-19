# Preparación de WP-022

El 19 de diciembre de 2026 el operador autorizó el encargo de una sola vez
desde reposo, con autor Codex, hasta dos correcciones, revisión independiente
Astra en lectura y apertura de PR para su fusión humana. Asumió cuota
desconocida de esta sesión, sin consumo de servicios de pago adicionales.
Quedan excluidos producto, ACTIVE, agentes, CI y permisos. La configuración
es de simulación. Esta delegación no se traslada al siguiente WP.

| Comprobación de preparación | Referencia |
|---|---|
| Resultado inequívoco | Elección previa y acumulado posterior por fase, capa y modelo |
| Incluido y excluido | Apartado de alcance del contrato y límites de la autorización |
| Rutas concretas | Once entradas, incluidas evidencias y prueba de aceptación |
| Comandos sin intervención | Seis comandos fijos en el contrato |
| Aceptación medible | Criterios A a E y caso WP-900 |
| Gasto y ciclos | 0 EUR adicionales, cuota desconocida aceptada, máximo C1 y C2 |
| Requisitos y decisiones | Encargo del operador, DEC-018, ADR-001 y ADR-002 sin cambios |

Coordinación contrastó las alternativas antes de programar en el contrato
`3458e4e06100049fddfdc9a3fe0bba5de4726281`. Una hoja manual no detecta duplicados
automáticamente. Un conector de facturación excede la autoridad disponible.
La alternativa local permite probar los cálculos sin alterar el ejecutor.
No se contrató una segunda opinión de planificación.

## Aislamiento

Se trabajó en una copia limpia de la base declarada. Para el código nuevo se
utilizó sandbox-exec de macOS con entorno vacío salvo PATH, HOME inexistente
y LC_ALL=C. Se denegaron red y escritura, y la lectura de datos de /Users y
del área temporal salvo los directorios necesarios para resolver la ruta de
trabajo y las rutas de scripts, pruebas, ejemplos y evidencia de este WP.
La sonda local confirmó denegación de conexión a loopback, creación en la
raíz y lectura de CLAUDE.md, con ejecución de un proceso hijo de Python.
Docker devolvió HTTP 500 en la preparación. El perfil inicial impedía resolver
el directorio de trabajo. Se corrigió el acceso a los directorios de la ruta
y se repitieron las sondas antes de probar el calculador. No hay requisito de
Docker para esta utilidad. Estos resultados no certifican otros ejecutores.

## Comportamiento previo

Pruebas y ejemplo fijados en `3b714cd9c4e3a50a1a65b9a76dc3840f61df89c5`.
Se normaliza la ruta del directorio temporal a `<repo>` en esta traza previa.

```text
python3 -I -B -m unittest discover -s tests/finops -v -k historial
test_historial_acumulado_y_grupos (test_coste_fases.CosteFases.test_historial_acumulado_y_grupos) ... FAIL

======================================================================
FAIL: test_historial_acumulado_y_grupos (test_coste_fases.CosteFases.test_historial_acumulado_y_grupos)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<repo>/tests/finops/test_coste_fases.py", line 30, in test_historial_acumulado_y_grupos
    r = self.cli()
        ^^^^^^^^^^
  File "<repo>/tests/finops/test_coste_fases.py", line 21, in cli
    self.assertEqual(proc.returncode, code, proc.stderr)
AssertionError: 2 != 0 : /Library/Frameworks/Python.framework/Versions/3.11/Resources/Python.app/Contents/MacOS/Python: can't open file '<repo>/scripts/coste_fases.py': [Errno 2] No such file or directory


----------------------------------------------------------------------
Ran 1 test in 0.035s

FAILED (failures=1)
EXIT 1
```
