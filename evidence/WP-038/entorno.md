# Aislamiento del ensayo

El primer entorno denegó la apertura de los propios directorios antecesores para rutas absolutas. Se reprodujo el fallo del entorno con aperturas de directorio sin listar contenido y se conservó el intento. Se repitió la misma batería, con las mismas fuentes y pruebas en un clon desechable del mismo árbol Git. Se permitió abrir los directorios temporales padres, manteniendo inaccesible su archivo testigo. Sin cambios del producto ni en las cuentas o permisos persistentes. Se repitieron las sondas antes de verificar. El primer fallo no se atribuye a un defecto del lector.

Tras C2, repetir expectativa.json como segunda ruta, tanto literalmente como con el componente punto, devolvió 2 en los dos casos frente a los dos ceros de la reproducción inicial. El control de dos archivos distintos se mantiene. La prueba de QA tiene el significado documentado en recibos.md. No se han alterado las 38 entradas del oráculo.
