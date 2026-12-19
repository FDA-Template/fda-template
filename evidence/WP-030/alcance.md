# Alcance tras incorporar las evidencias

Los diez comandos iniciales de la [verificación en b7b13b5](https://github.com/FDA-Template/fda-template/blob/e11d6c1b016cf7ef152c9c29c500fc5d9d3271dc/evidence/WP-030/verificacion.log)
salieron con 0. Al comprobar de nuevo el alcance tras añadir las evidencias
en e11d6c1b016cf7ef152c9c29c500fc5d9d3271dc, Git identificó la misma
estructura y redacción de la nota de coste de la entrega anterior.

```text
C072    evidence/WP-029/cost.md    evidence/WP-030/cost.md
VIOLACION
{"motivo": "fuera_de_permitidos", "patron": null, "rol": "origen", "ruta": "evidence/WP-029/cost.md"}
EXIT 1
```

El objeto de evidence/WP-029/cost.md en main y en e11d6c1 era en ambos casos
9029d373aa04cddcec9d8175100537bc66ad4213. El archivo previo no cambió.
Se concreta el [desglose](cost.md) de WP-030 con las actividades realizadas
en cada fase y los límites de medición. La nota inicial sigue en el historial.
Se repite la batería con la misma base, comprobador, pruebas y configuración
de Git, sin cambiar el código ni el alcance de la entrega.
