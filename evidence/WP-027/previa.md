# Preparación y realización de WP-027

El operador confirmó la fusión de PR 94 y autorizó WP-027 completo desde reposo
el 19-12-2026. Alcance de la delegación a Codex para esta entrega, con rama,
cuatro pases de Sol en contexto nuevo, evaluación ciega en lectura, pruebas,
manual, balance de los seis puntos, Astra independiente en lectura, hasta dos
correcciones y PR para fusión humana. Aceptó 0 EUR adicionales y cuota
desconocida de la sesión para verificación técnica y PR. Sin API de pago,
adopción automática, cambios de agentes, ejecutor, ACTIVE, CI, permisos ni
productos. La vuelta al producto sigue pendiente de confirmación.

## Contrato y decisiones previas

- Resultado observable por caso y por variante. Inclusiones, exclusiones y
  ocho entradas permitidas en el [contrato](../../work-packages/WP-027-aprendizaje.md).
- Ocho comandos sin intervención, criterios A a E medibles, presupuesto,
  dos ciclos máximos, decisiones y ADR identificados.
- Base verificada a9449c1004f9cfd5af650817e7669cb2ac25c63f. Primer commit
  5b8c6fa093824748d1d239fc6fda57a0320f19c3 solo de contrato.
- Coordinación eligió dos lotes con ambas clases y orden inverso para
  distinguir mejora de impresión subjetiva. Riesgo alto por entrada de datos
  y consecuencias de recomendar mal una política de coste.
- El [protocolo](protocolo.md), casos, consignas, clave, condiciones, orden,
  asignación de códigos y pruebas iniciales quedaron fijados en
  7f0841d69e7d7432419546c1ccb4ee0296e959da. El contrato no cambia de alcance.
- Catálogo de la base original. La planificación
  `python3 -I -B scripts/regresiones.py WP-027 plan --areas costes consumo --riesgo alto`
  devolvió 0 y 50 identificadores, COS-01 a COS-12, DIA-01 a DIA-19,
  USO-01 a USO-19.

## Aislamiento

Python 3.11 aislado en macOS, entorno vacío salvo PATH, HOME inexistente y
LC_ALL=C. Red y escritura de archivos denegadas salvo salida al dispositivo
nulo. Lectura de datos de /Users y del área temporal denegada salvo ruta de
trabajo, Git del clon limpio, scripts, pruebas de aprendizaje, regresiones,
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
5b8c6fa093824748d1d239fc6fda57a0320f19c3
EXIT 0
```

## Verificación previa a los pases

```text
python3 -I -B -m unittest discover -s tests/aprendizaje -v -k test_clave_independiente_del_experimento
test_clave_independiente_del_experimento (test_aprendizaje.Aprendizaje.test_clave_independiente_del_experimento) ... ok

----------------------------------------------------------------------
Ran 1 test in 0.001s

OK
EXIT 0

python3 -I -B -m unittest discover -s tests/aprendizaje -v -k test_paquete_ciego_por_lista_permitida
test_paquete_ciego_por_lista_permitida (test_aprendizaje.Aprendizaje.test_paquete_ciego_por_lista_permitida) ... FAIL

======================================================================
FAIL: test_paquete_ciego_por_lista_permitida (test_aprendizaje.Aprendizaje.test_paquete_ciego_por_lista_permitida)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<repo>/tests/aprendizaje/test_aprendizaje.py", line 64, in test_paquete_ciego_por_lista_permitida
    r = self.cli("cegar")
        ^^^^^^^^^^^^^^^^^
  File "<repo>/tests/aprendizaje/test_aprendizaje.py", line 38, in cli
    self.assertEqual(proc.returncode, salida, proc.stderr)
AssertionError: 2 != 0 : /Library/Frameworks/Python.framework/Versions/3.11/Resources/Python.app/Contents/MacOS/Python: can't open file '<repo>/scripts/aprendizaje.py': [Errno 2] No such file or directory


----------------------------------------------------------------------
Ran 1 test in 0.035s

FAILED (failures=1)
EXIT 1
```

La clave pasó antes de cualquier respuesta. La segunda comprobación falló
porque el comparador aún no existía. Ruta temporal sustituida por <repo>.

## Registro de los pases y del evaluador

Cuatro ejecuciones secuenciales solicitadas a gpt-6.2-sol medium con contexto
nuevo, sin uso de herramientas, historial ni delegación. Los mensajes se
formaron según el protocolo. Cada lote se presentó en el mismo orden dentro
de cada pareja, con la única diferencia de la instrucción. Coordinación
transcribió las salidas completas. No hubo pases repetidos ni descartados.

| Orden | Código | Lote | Variante | Respuesta |
|---|---|---|---|---|
| 1 | 45522164 | 1 | base | APPAPA |
| 2 | 37072082 | 1 | nueva | APPAPA |
| 3 | 59937677 | 2 | nueva | PAAPPA |
| 4 | 40094253 | 2 | base | PAAPPA |

Se conservaron las cuatro cadenas en 100023d antes de puntuar. Se entregó
únicamente el [paquete ciego](paquete-ciego.json) con la petición de comparar
carácter por carácter y devolver por código las posiciones diferentes desde
uno. El evaluador operó en un contexto nuevo sin herramientas. No recibió el
mapa, las instrucciones del ensayo, la cronología ni la ruta del expediente.
El paquete y comparador se registraron en 740d33b. Dictamen íntegro registrado
en 4fdadd2 antes de atribuir los resultados por variante.

```json
{"37072082":[],"40094253":[],"45522164":[],"59937677":[]}
```

El expediente permite reproducir la puntuación, sin acreditar por sí solo la
proveniencia de la sesión ni garantizar respuestas idénticas en otra muestra.
El revisor técnico evalúa la entrega completa después de esta comparación.
