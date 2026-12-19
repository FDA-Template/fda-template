# Preparación de la selección de regresiones

El operador confirmó el alcance de WP-032 el 19-12-2026 tras la integración de
PR 99. [Contrato inicial](../../work-packages/WP-032-regresiones-automaticas.md) en a8c610204738b442f68e8fa4cd3fb86f6509b65a.
Entrega desde reposo, con delegación a Codex, revisión independiente en lectura
y PR de fusión humana. La delegación no se extiende al siguiente punto.

## Decisión previa

Base de GitHub e2ab204fd0191c440804a36d756fcce027ad8184. El objetivo se concreta en
cinco criterios A a E. Trece entradas permitidas, exclusiones y rollback,
diez comandos sin interacción, dos correcciones máximas y presupuesto de
0 EUR adicionales. Sin cambios de ADR. La lectura de datos de entrada y
la carga de pruebas justifican riesgo alto y revisión de seguridad.

- La consulta de memoria sobre selección sin ejecución al planificar,
  JSON, consola y última verificación recuperó ERR-002, ERR-001 y ERR-006.
  Se prueban evidencia incompleta, repetición de una sola clave y ausencia
  de llamadas al cargador y al ejecutor durante el plan.
- En scripts, tests/descubrimiento, tests/regresiones y tests/duplicaciones,
  el descubrimiento leyó 20 archivos y excluyó tres entradas. Encontró
  seleccionar, metodos y ejecutar_prueba en la biblioteca de WP-025. La
  última tiene prueba directa. Se repite la suite original completa.
- «Incorporar regresiones verificadas» no devolvió candidatas. Revisado
  el selector, faltaba cruzar inventario y evidencias. La comprobación de
  reutilización devolvió coherente para crear ese cruce, sin pendientes,
  con huella fd856a260e7712eed13b9c841c53ece773ad1f39e278d5bfe1bfe55f4e61653d.
  Mantener el ejecutor existente evita duplicar el trato de pruebas saltadas.
- `python3 -I -B scripts/regresiones.py WP-032 plan --areas costes consumo --riesgo alto`
  devolvió 0 en la base. Se fijaron COS-01 a COS-12, DIA-01 a DIA-19 y
  USO-01 a USO-19. Se añaden los casos de C1 según los dos expedientes.

## Pruebas antes de implementar

La aceptación y los dos ejemplos quedaron fijados en
018236a421c2974cc2e3338b0cfde89ebf79c8a8. Al ejecutar
`python3 -I -B -m unittest discover -s tests/regresiones_auto -v` en esa revisión se obtuvo salida 1,
`ModuleNotFoundError: No module named 'regresiones_auto'`. Es la ausencia
inicial del selector. El fallo funcional anterior de cada caso se contrasta
por separado en los registros históricos de WP-029 y WP-031.

## Aislamiento

Python 3.11 con -I -B y entorno mínimo. Perfil de macOS sin red ni escritura
de archivos salvo salida al dispositivo nulo. Datos de usuarios y temporales
restringidos a la copia aislada con Git, scripts, memoria, ejemplos, pruebas y
evidencias de FDA autorizadas. Sondas de conexión al puerto local 1, creación
en la raíz y lectura de CLAUDE.md fuera de la lista.

```text
red denegada
escritura denegada
lectura fuera de lista denegada
EXIT 0
```

Git, gobierno y enlaces se verifican por coordinación. La salida del
validador de manual se conserva en cadenas JSON por línea con sus espacios.
