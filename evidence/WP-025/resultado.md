# Resultado de WP-025

**APTO técnico para PR y revisión humana.** La
[verificación final](verificacion-C2.log) en 1d6a89750516e8d7be467dc5fd1160154305b788
completó los seis comandos con salida 0. Pasaron 14 pruebas de la biblioteca.
De los 55 casos del [plan](plan.json), se ejecutaron 50 pruebas internas y
cinco ensayos de interfaz. Ningún fallo, error u omisión. Estado global
`ensayo_correcto`. No se ha probado ningún producto.

La [revisión independiente de Astra](ciclos.md) concluyó APTO en R2, con dos
ciclos consumidos. Se conservan las [salidas iniciales](verificacion.log) y
[de C1](verificacion-C1.log). Para el criterio B, la
[prueba adicional de C2](plan-C2.log) detectó cuatro llamadas indebidas
simuladas en modo plan. Sustituye la simulación de C1 descartada por su
atribución errónea. [Coste](cost.md) de 0 EUR adicionales con cuota desconocida.
Quedan pendientes la revisión y fusión humanas.

| Criterio | Resultado | Evidencia |
|---|---|---|
| A | Cumple | El [catálogo](../../tests/regresiones/catalogo.json) referencia 12 métodos de costes, 19 de diagnóstico y 19 de consumo. Las tres clases originales permanecen intactas. La suite prueba referencia ausente, duplicado, pérdida de una entrada y área inválida. |
| B | Cumple | Plan y ejecución coinciden en los 55 ID y el orden. Para diagnóstico, las selecciones de riesgo bajo, medio y alto contienen 7, 19 y 50 casos. La unión de consumo y costes a riesgo medio contiene 31, sin duplicados. |
| C | Cumple | Cinco recorridos de interfaz con preparación y pasos. El ensayo correcto tiene cinco aciertos. La prueba de divergencias introduce una sola alteración por recorrido y exige localizar solo ese ID y mantener los otros cuatro. Se distingue una observación declarada por WP y SHA del ensayo sintético. |
| D | Cumple | Se prueban WP y revisión ajenos, opciones ambiguas, JSON con claves repetidas, tamaños y tipos inválidos, casos y pasos ausentes, orden incorrecto, fallos, errores y omisiones. Los datos libres del ejemplo no aparecen en la salida. |
| E | Cumple | [Sondas de aislamiento](previa.md), reposo y alcance conformes. El [manual 13](../../docs/manual/13-biblioteca-regresiones.md) recoge selección, ampliación de la biblioteca y seguimiento de correcciones y omisiones. Revisión independiente con lente de seguridad. |

**Comprobación de selección.** En f695839, además de la batería del contrato,
la ejecución de diagnóstico con riesgo bajo produjo 7 aciertos y salida 0.
Incluyó DIA-01, DIA-04, DIA-07, DIA-08, DIA-17, DIA-18 y DIA-19.

```bash
python3 -I -B scripts/regresiones.py WP-025 ejecutar --areas diagnostico --riesgo bajo
```

**Límites y deuda.** Se ejecutaron 50 pruebas de la fábrica y se contrastaron
cinco trazas sintéticas. Estos ensayos no acreditan el comportamiento de un
producto. Una integración real requiere un adaptador de confianza bajo el
contrato del destino. La selección presupone un clon de confianza y un área
y riesgo declarados. No se autentican observaciones ni se amplían los checks
de CI. Pendiente medir el efecto en tres entregas comparables. Los ciclos
anteriores no prueban una mejora de productividad.

Solo el primer commit añade el contrato. Después cambia su estado sin ampliar
rutas. Se contrastó el diff completo con main y se aplicó check_scope desde la
[base contractual](CONTRACT_BASE). Se conservaron las pruebas de aceptación
originales y el ensayo. Los bloques JSON por líneas preservan los espacios y
saltos de línea de las salidas.
