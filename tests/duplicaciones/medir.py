"""Contraste sobre casos fijos de revisión, sin ejecutar las funciones."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import duplicaciones as dup  # noqa: E402


def medir():
    casos = json.loads(Path(__file__).with_name("casos.json").read_text(encoding="utf-8"))
    grupos = {"aciertos": [], "descartes_correctos": [], "falsas_alarmas": [], "omisiones": []}
    for caso in casos:
        inicial = {"src/base.py": caso["original"]}
        actual = {**inicial, "src/nueva.py": caso["alta"]}
        aviso = bool(dup.comparar(inicial, actual)["avisos"])
        if caso["duplicacion"]:
            grupo = "aciertos" if aviso else "omisiones"
        else:
            grupo = "falsas_alarmas" if aviso else "descartes_correctos"
        grupos[grupo].append(caso["id"])
    positivos = len(grupos["aciertos"]) + len(grupos["omisiones"])
    negativos = len(casos) - positivos
    return dict(casos=len(casos), duplicaciones=positivos, legitimos=negativos,
                tasa_falsas_alarmas=len(grupos["falsas_alarmas"]) / negativos,
                deteccion=len(grupos["aciertos"]) / positivos, detalle=grupos)


if __name__ == "__main__":
    print(json.dumps(medir()))
