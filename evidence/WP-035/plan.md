**LISTO condicionado a congelar P0 y QA0 antes de A0** sobre `5518b5b31f1631c53d73f91d07293b5a52bc92f1`.

**Autoridad.** Solo coordinación concede permiso mediante uno de estos formatos, con 1–8 raíces totales y un único sufijo opcional:

```text
descubrir.py WP RAÍZ… [--paquete NOMBRE]
reutilizacion.py WP preparar|revisar RAÍZ… [--paquete NOMBRE]
duplicaciones.py WP BASE CANDIDATA RAÍZ… [--paquete NOMBRE]
```

`NOMBRE` debe figurar literalmente como raíz completa, una vez, con grafía exacta en el árbol. Exigir `[A-Za-z_][A-Za-z0-9_]{0,99}`. Rechazar palabras clave y contextuales de Python 3.11, nombres ocultos y coincidencias por `casefold` con `RAICES` o `EXCLUIR`. Rechazar permiso sin raíz, raíz adicional sin permiso, subruta usada como paquete, opción incompleta, repetida, intercalada o `--paquete=NOMBRE`. JSON, nombres de módulos y contenido local o Git son únicamente datos.

**Datos y reutilización.** `buscar.json` identifica `validar_raices` y sus consumidores en descubrimiento y duplicaciones. `memoria.json` carece de coincidencias. Mantener la lista cerrada impediría analizar `paquete_demo` en su ubicación. Ampliar `descubrir.validar_raices`, compartir la interpretación del sufijo y propagar el permiso por `recoger`, `reutilizacion.preparar` y `duplicaciones.fuentes` para ambas revisiones. En `preparar`, conservar exactamente el material histórico con raíces ordenadas y añadir únicamente con permiso el elemento estructurado `{"paquete":NOMBRE}`. `revisar` recalcula la huella.

Mantener exclusiones, rechazo de duplicados y solapamientos por `casefold`, 12 componentes por raíz, 100 caracteres por componente, profundidad 24, 5000 entradas, 400 fuentes, 256000 bytes por archivo y 4000000 totales por inventario. Conservar límites de stdin de 16384/65536 bytes respectivamente. Rechazar enlaces simbólicos y fuentes locales multienlace. En cada commit verificar ancestros existentes, incluso si desaparece la ruta solicitada. Admitir ausencia genuina en una revisión si hay fuente en la otra. Análisis estático sin ejecutar fuentes.

**Comprobación.** Congelar en `tests/raices/test_raices.py` un positivo sintético con función, consumidor y prueba en `paquete_demo`. Exigir descubrimiento con referencias, preparar/revisar coherente y aviso `exacta` al copiar la función entre commits. Éxito y avisos devuelven 0. Huella válida desactualizada devuelve 1 con `actualizar_busqueda`. Entrada inválida devuelve 2 sin JSON parcial. Aplicar ERR-001 variando una propiedad por negativo, incluidos alias, `..`, exclusiones, límites y padre enlazado alternativamente en base y candidata. Control histórico sin opción con salida y huella de referencia. Manuales 17–19 documentarán la opción y la renovación de huella previa tras preparar y cotejar referencias.

QA independiente ejecutará toda la verificación prescrita, incluidas las 53 regresiones. Registrar P0/QA0/A0/QA1/R0, recibos, candidata y lagunas. R0 independiente en lectura revalida correcciones. Máximo dos correcciones abiertas previamente, 0 EUR adicionales. Detener por prueba ausente, fallo de seguridad o desvío de alcance, autoridad o coste. Conservar evidencia y descartar rama provisional sin fusión.
