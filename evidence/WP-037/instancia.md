# Decisión del operador · 21 de diciembre de 2026

Ámbito local supervisado de WP-038 y los encargos separados WP-035, WP-036 y WP-037.
El operador autoriza esta instancia con planificador, autor y QA en contextos distintos de GPT-6.2 Astra. Codex solo coordina. GPT-6.3 Astra en un contexto independiente revisa en lectura, incluida seguridad, y revalida las correcciones. No se delega la fusión. No se usa Claude ni se sustituye el modelo en caso de fallo.

El operador pidió que la fábrica desarrolle el software y mejore con la experiencia antes de reanudar producto. Aprobó el alcance local con los perfiles indicados el 21 de diciembre. Afecta a la elección de runtime de ADR-001 y el reparto de DEC-010 y DEC-018 exclusivamente para estos encargos. Se mantienen los invariantes I1 a I4. La decisión general previa sigue vigente fuera de la instancia. Se conserva la pausa ordinaria. No se invocan agentes históricos ni complementos en cuarentena.

Solo propuestas en ramas y commits locales, con contrato y evaluación congelados antes de implementar. Ningún agente de autoría edita la rama de entrega. Propone contenido. Coordinación coteja y transcribe los archivos autorizados sin aportar implementación. QA se verifica con pruebas independientes en copias sin red ni credenciales. Revisar la integridad del contrato y de las pruebas por fuera del candidato. La segregación de funciones no acredita por sí sola el aislamiento del cliente que llama al modelo.

Máximo 0 EUR adicionales. Solo cuota de suscripción. Anotar los contadores disponibles y las lagunas como tales, sin cierre económico. Un pase inicial y como máximo dos correcciones por WP, abiertas antes de cada intento. Se detiene el trabajo afectado al cambiar alcance, autoridad o presupuesto, al detectar un problema de seguridad o al no poder ejecutar una prueba. Sin cambios en ACTIVE, permisos, CI, hooks, cuentas o despliegues. Sin push, PR ni fusión. La integración, adopción o vuelta a producto requieren su propia decisión.

## Parámetros del caso positivo custodiado

Coordinación ha reconstruido desde el oráculo íntegro de QA0 en bf28f16e2a8e47f39f87c7e0b50ee19b983179f1 las entradas ya fijadas antes de la autoría. El WP-900, las revisiones de cuarenta letras a y b y el origen local son ficticios. El control de alcance utiliza los commits reales de WP-037 por separado. Los hashes de ambos ficheros incluyen el salto de línea final. El hash del oráculo de QA es 89ff16affb45b220578e40fd76227612b946c8bc4b20c34eab2b7924ae2fb021.

- declaracion.json · d593698786a49e3938627b81f56cc4c481094d5ac49127e749076b1dc4a042ed
- catalogo.json · 7791b35a044e8105b21419f932398ce98c4978a626ab4cc0a7f0ed2a2ed5f8db
- recibos.json · c96fb4125ba410dad0110c502f410876d07d406570699e957621928c8baff1e2

Declaración íntegra del positivo

```json
{"version": 1, "wp": "WP-900", "origen": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", "candidata": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb", "previstas": [".github/workflows/test.yml"], "reales": [".github/workflows/test.yml", "src/real.py"], "riesgo": "alto"}
```
