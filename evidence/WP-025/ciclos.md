# Correcciones de WP-025

| Ciclo | Candidata y revisión de origen | Hallazgos autorizados | Inicio UTC | Estado | Resultado, verificaciones y revalidación | Uso |
|---|---|---|---|---|---|---|
| C1 | f695839b77e954ef99bf73bca3c7420b8cebd155 · Astra R0 | H1, H2 y H3 | 2026-12-19T18:33:15Z | cerrado | d9f648bcb555eb0391ba203be57710cf284ae112 · verificacion-C1.log · R1 NO APTO | Una pasada y una revalidación, cuota desconocida, 0 EUR adicionales |
| C2 | 00bdd32d33a4b0374b9cfa5beeb24279210ba76b · Astra R1 | H1, solo atribución del ensayo adicional | 2026-12-19T18:34:51Z | cerrado | 1d6a89750516e8d7be467dc5fd1160154305b788 · verificacion-C2.log · R2 APTO | Una pasada y una revalidación, cuota desconocida, 0 EUR adicionales |

**R0 · NO APTO técnico.** Revisión independiente de GPT-6.3 Astra high en
solo lectura. Sin hallazgos de seguridad. Solicitó estos ajustes.

- H1. Probar que el plan no ejecuta la batería, además de verificar su salida.
- H2. Documentar la ampliación de orígenes permitidos al incorporar un WP nuevo.
- H3. Evitar convertir la consulta de la biblioteca en un control obligatorio general.

**R1 · NO APTO técnico.** La misma revisora cerró H2 y H3 y confirmó que la
prueba de H1 cubre las cuatro llamadas. Sin efectos adversos de seguridad.
La batería formal de C1 identifica correctamente d9f648b. En la comprobación
adicional, la cabecera de plan-C1.log tomó por error una referencia de WP-024.
Se descarta ese registro como evidencia. Repetir la simulación con el SHA
obtenido directamente de Git y verificar de nuevo sin cambiar código ni manual.

**R2 · APTO técnico.** La misma revisora comprobó en lectura la candidata
411d953eb080075eac5126578aa50445af561306. H1 cerrado. La
[simulación repetida](plan-C2.log) obtuvo la revisión 6d387f1 desde el propio
proceso y detectó las cuatro llamadas indebidas sin alterar el informe.
H2 y H3 siguen cerrados. No cambiaron código, manual ni pruebas desde d9f648b.
La [verificación de C2](verificacion-C2.log) recoge seis salidas 0. Dos ciclos
consumidos y ningún hallazgo pendiente. Las revisiones fueron estáticas.
