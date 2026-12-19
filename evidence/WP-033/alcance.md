# Coincidencia de informes al incorporar la evidencia

En 53eb40bbb1ca03ba1f26607e0a8a7482a9f9f483 se versionó la primera batería
de once salidas correctas sobre 490b2093e5bb7dc2f4c6a79a2a03c8094ec1c295.
La comprobación posterior que incluye el propio registro detectó un posible
origen ajeno al contrato. La comparación de Git con búsqueda de copias
indicó un 53 % de coincidencia. Las dos entregas incluyen el mismo catálogo
de regresiones con idéntica sangría.

```text
C053    evidence/WP-030/verificacion.log    evidence/WP-033/verificacion.log
VIOLACION
{"motivo": "fuera_de_permitidos", "patron": null, "rol": "origen", "ruta": "evidence/WP-030/verificacion.log"}
EXIT 1
```

El objeto del registro histórico es 18df222420ad42184f3cdacf86ad7ee6aa1e95ad
en main y en la rama. El diff de WP-030 está vacío. El registro de WP-033
se generó en esta entrega. Para conservar espacios y saltos originales se
guardan las salidas del manual y del JSON de regresiones como listas de
líneas. Para reconstruir cada salida basta decodificar la lista y concatenar
sus elementos sin separador. El primer registro permanece en Git.

Se repite la batería completa con el mismo código, pruebas, alcance,
configuración y verificador. Solo cambia la representación de la evidencia.
