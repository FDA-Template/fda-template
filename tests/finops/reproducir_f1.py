"""Reproduce exclusivamente el extracto público fijado de WP-018 R2."""
import hashlib
import json
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path("scripts").resolve()))
import captura_uso as captura


def reproducir(bruto):
    if hashlib.sha256(bruto).hexdigest() != "038cbf09095c0a7df4a5d8412a66672ce9192cfd34480271ba62b948246e181b":
        raise ValueError("El extracto histórico no coincide")
    fuente = captura.cargar(bruto)
    control = dict(wp="WP-018", ids=["R2-C1", "R2-C2"], usd_referencia=fuente["totals"]["total_cost_usd"],
                   usd_por_eur=fuente["totals"]["fx"]["usd_per_eur"], tarifas={},
                   minutos_humanos=None, aceptada=False)
    filas = []
    for fila in fuente["invocations"]:
        # Adaptación de los nombres del extracto saneado. No se suplen contadores ausentes.
        modelos = {m["model"]: dict(inputTokens=m["input_tokens"], outputTokens=m["output_tokens"],
                                   costUSD=m["cost_usd"], thinkingTokens=m.get("thinking_tokens"),
                                   cacheReadInputTokens=m.get("cache_read_input_tokens"),
                                   cacheCreationInputTokens=m.get("cache_creation_input_tokens"))
                   for m in fila["model_usage"]}
        uso = captura.claude(dict(fila, type="result", modelUsage=modelos))
        filas.append(dict(wp=fuente["wp_id"], id=fila["cycle"], ciclo=int(fila["cycle"][-1]),
                          fase="implementacion", capa="alcance", fecha_utc=fila["finished_at"],
                          instrumento="claude", version_cli=fila["instrument"].split()[0], **uso))
    informe = captura.resumen("WP-018", control, filas)
    if informe["conciliacion"] != "coincide" or Decimal(informe["usd_wp"]) != Decimal("5.6754402"):
        raise ValueError("Diferencia en R2")
    return dict(informe, alcance=fuente["transition"], atribucion="retrospectiva")


if __name__ == "__main__":
    if sys.argv[1:] != ["WP-018"]:
        sys.exit(2)
    print(json.dumps(reproducir(sys.stdin.buffer.read(100_000)), indent=2))
