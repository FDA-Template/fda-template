# Correcciones de WP-022

| Ciclo | Candidata y revisión de origen | Hallazgo autorizado | Inicio UTC | Estado | Resultado, verificaciones y revalidación | Uso |
|---|---|---|---|---|---|---|
| C1 | ed830fd21393c6669811256d6fbed389ecff41a1 · Astra R0 | H1 | 2026-12-19T13:41:22Z | cerrado | H1 resuelto en 49a9a1a97de84b9b4a1a20239c2adf3e55837fa8 · verificacion-C1.log · R1 APTO | Una pasada y una revalidación, cuota desconocida, 0 EUR adicionales |

**R0 · NO APTO.** Revisión independiente de GPT-6.3 Astra high, contexto nuevo,
solo lectura, con lente de seguridad. H1 afecta al criterio D. La prueba de
claves JSON repetidas mantiene el campo prohibido del caso anterior. Ese campo
podría causar el rechazo aunque se perdiera la detección de claves repetidas.
Se requiere un control válido y una variante donde solo cambie la repetición
de la clave. Conservar la aceptación original. Sin otros incumplimientos ni
vulnerabilidades detectados en la revisión estática. La revisora no ejecutó la
candidata. Se limita la corrección a H1, sus pruebas y evidencia.

**R1 · APTO técnico.** La misma revisora revalidó H1 y sus efectos directos
en la candidata con evidencia `989d5fe9cd8c40544622761ec9e32581d25f386a`.
El caso añadido contrasta el registro válido y la repetición de la misma clave
con idéntico valor. Perder el control de duplicados provocaría que la variante
devolviera 0 cuando se exige 2 y salida estándar vacía. Se preservaron el
calculador y la aceptación original. Revalidación estática sin ejecutar código.
La apertura se versionó en `a156384f5069b799ab1c08eaadfe7911c09a8d9f` antes
de modificar la prueba. Se consumió uno de los dos ciclos autorizados.
