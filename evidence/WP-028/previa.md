# Preparación de WP-028

Tras confirmar la fusión humana de PR 95, el operador abrió un segundo
paréntesis de siete puntos el 19-12-2026. Autorizó solo esta entrega desde
reposo, con Codex, rama, consulta local, registro de casos reales de la FDA,
plantilla, pruebas, ruta, manual, evidencias, Astra independiente en lectura,
hasta dos correcciones y PR para su fusión. Aceptó cuota de sesión desconocida
y cero EUR adicionales para verificación técnica y PR. Sin modelos de pago,
datos privados de producto, cambios en agentes, ejecutor, permisos, CI, ACTIVE
ni productos. No hay cierre económico.

## Preparación y control de cambios

- [Contrato](../../work-packages/WP-028-memoria-errores.md) con alcance, exclusiones, once
  entradas permitidas, siete comandos, cinco criterios, límites y rollback.
  Base de main 68d74de110a503f9dc288659c1c8ffc9b5a80765, confirmada en GitHub. Solo
  contrato en c74f2c595fb08a237056245330a780424e2c2c89.
- Coordinación examinó los ciclos de WP-022, 023, 024, 025 y 027 y sus
  regresiones. Eligió texto local y casos de control frente a un índice externo.
  Se reutilizan las validaciones de campos y claves de WP-022. Plan de riesgo
  alto por entrada de datos. El comando
  `python3 -I -B scripts/regresiones.py WP-028 plan --areas costes consumo --riesgo alto`
  devolvió 0 con COS-01 a COS-12, DIA-01 a DIA-19 y USO-01 a USO-19.
- Aceptación previa en 211a2ae5b285a548c0f0bb2c6ce3acf749e2a1a1. El primer
  pase de la suite propia, antes de crear el módulo, salió con 1 por
  `ModuleNotFoundError: No module named 'memoria_errores'`. Después se
  incorporaron la consulta y las siete fichas en 035b972.
- La consulta del ejemplo reproduce la planificación sobre el antecedente
  de claves repetidas una vez construida la herramienta. Se había identificado
  a mano en WP-022 antes de implementar. La aceptación contrasta el mismo
  documento con y sin una segunda clave version de idéntico valor.

## Aislamiento

Python 3.11 con -I -B en aislamiento de macOS. Entorno mínimo sin
credenciales, HOME inexistente. Red y escritura denegadas salvo salida al
dispositivo nulo. Lectura de datos de usuarios y temporales restringida al
clon limpio en las rutas de Git, scripts, memoria, ejemplos, pruebas de
memoria, aprendizaje, diagnóstico, regresiones y finops, evidencias de
WP-028, cinco informes de ciclos y las dos muestras públicas de WP-018 y
WP-023 necesarias para regresiones. Sondas de conexión al puerto local 1,
creación en raíz del clon y lectura del documento CLAUDE.md fuera de la lista.

```text
red denegada
escritura denegada
lectura fuera de lista denegada
EXIT 0
```

La coordinación realiza comprobaciones Git, gobernanza y manual por separado.
El registro de verificación guarda las líneas del validador del manual como
cadenas JSON para conservar espacios finales y el JSON de regresiones con
saltos entre casos. No se suprimen resultados.
