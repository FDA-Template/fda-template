# Correcciones de WP-024

| Ciclo | Candidata y revisión de origen | Hallazgos autorizados | Inicio UTC | Estado | Resultado, verificaciones y revalidación | Uso |
|---|---|---|---|---|---|---|
| C1 | 094381dab460bd3c3e4ebbd45b7765cc264e3a0a · Astra R0 | H1, H2, H3, H4 | 2026-12-19T18:15:31Z | cerrado | b5da027bc24b069950654f85d74dd6d456ac3c46 · verificacion-C1.log · R1 APTO | Una pasada y una revalidación, cuota desconocida, 0 EUR adicionales |

**R0 · NO APTO.** Revisión de GPT-6.3 Astra high, contexto nuevo, solo lectura y
lente de seguridad. Las pruebas originales y la conciliación histórica constan
en la evidencia. La revisión estática identifica cuatro defectos.

- H1. Una cadena con separador Unicode válido puede dividir una línea JSON.
- H2. Faltan avisos si Claude omite número de turnos o duración.
- H3. Un precio de base desconocida puede ocultar un importe negativo.
- H4. Una etiqueta de modelo idéntica al identificador de sesión sintético
  permite reproducirlo en claro. Rechazar la colisión en ambos productores.
  La revisora no observó exposición real, acceso a secretos ni hallazgos de
  seguridad altos o críticos. Se corrige dentro de la minimización exigida
  por el criterio A antes de publicar.

**R1 · APTO.** La misma revisora comprobó H1 a H4 y sus efectos directos en
119bf10 sin ejecutar código. La corrección conserva Unicode válido en JSONL,
avisa de metadatos de Claude ausentes, valida precios descartados y rechaza
colisiones del identificador de sesión con etiquetas y modelos. Las seis
regresiones nuevas detectaron los defectos antes de la corrección. La batería
posterior acredita 31 pruebas correctas y la misma suma histórica. Sin
hallazgos de R0 abiertos. C1 se abrió antes de corregir en 533c484.
Se consumió un ciclo de los dos autorizados.
