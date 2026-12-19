"""Comparación apareada de dos instrucciones, sin ejecutar modelos. Manual 15."""
import argparse
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coste_fases as cf  # noqa: E402


ORDEN = ((1, "base"), (1, "nueva"), (2, "nueva"), (2, "base"))


def texto(valor):
    cf.exigir(isinstance(valor, str) and valor.strip() and len(valor) <= 8192)
    valor.encode("utf-8")


def validar(datos, wp):
    cf.campos(datos, ("version", "wp", "propuesta", "base", "instruccion",
                      "lotes", "pases", "dictamen"))
    cf.exigir(type(datos["version"]) is int and datos["version"] == 1)
    cf.exigir(re.fullmatch(r"WP-[0-9]{3}", wp) and datos["wp"] == wp)
    cf.etiqueta(datos["propuesta"])
    texto(datos["base"])
    texto(datos["instruccion"])
    lotes = datos["lotes"]
    cf.exigir(isinstance(lotes, list) and len(lotes) == 2)
    ids = set()
    claves = []
    for lote in lotes:
        cf.exigir(isinstance(lote, list) and 2 <= len(lote) <= 100)
        for caso in lote:
            cf.campos(caso, ("id", "datos", "esperado"))
            identificador = cf.etiqueta(caso["id"])
            cf.exigir(identificador not in ids and caso["esperado"] in ("A", "P"))
            ids.add(identificador)
            texto(caso["datos"])
        clave = "".join(c["esperado"] for c in lote)
        cf.exigir(set(clave) == {"A", "P"})
        claves.append(clave)
    cf.exigir(len(claves[0]) == len(claves[1]))

    pases = datos["pases"]
    cf.exigir(isinstance(pases, list) and len(pases) == len(ORDEN))
    codigos = set()
    for p, (lote, variante) in zip(pases, ORDEN):
        cf.campos(p, ("codigo", "lote", "variante", "modelo", "esfuerzo", "limite",
                      "respuesta", "ms", "usd"))
        cf.exigir(type(p["lote"]) is int and p["lote"] == lote and p["variante"] == variante)
        cf.exigir(re.fullmatch(r"[0-9]{8}", p["codigo"]) and p["codigo"] not in codigos)
        codigos.add(p["codigo"])
        for campo in ("modelo", "esfuerzo"):
            cf.exigir(cf.etiqueta(p[campo]) == pases[0][campo])
        cf.exigir(type(p["limite"]) is int and p["limite"] == len(claves[lote - 1]))
        cf.exigir(re.fullmatch(r"[AP]+", p["respuesta"]) and len(p["respuesta"]) == p["limite"])
        cf.exigir(p["ms"] is None or (type(p["ms"]) is int and 0 <= p["ms"] <= 10**12))
        if p["usd"] is not None:
            cf.importe(p["usd"])
    return claves


def cegar(datos, wp):
    """Emitir solo campos cerrados, ordenados por código y sin indicar el turno."""
    claves = validar(datos, wp)
    paquete = {p["codigo"]: dict(clave=claves[p["lote"] - 1], respuesta=p["respuesta"])
               for p in sorted(datos["pases"], key=lambda p: p["codigo"])}
    if datos["dictamen"] is not None:
        cotejar(paquete, datos["dictamen"])
    return paquete


def cotejar(paquete, dictamen):
    cf.campos(dictamen, paquete)
    for codigo, par in paquete.items():
        posiciones = dictamen[codigo]
        cf.exigir(isinstance(posiciones, list) and all(type(i) is int for i in posiciones))
        errores = [i for i, (a, b) in enumerate(zip(par["clave"], par["respuesta"]), 1) if a != b]
        cf.exigir(sorted(posiciones) == errores)


def resumir(pases, casos, variante):
    filas = [p for p in pases if p["variante"] == variante]
    tiempos = [p["ms"] for p in filas]
    importes = [p["usd"] for p in filas]
    return dict(detecciones=sum(c["esperado"] == "P" and c[variante] == "P" for c in casos),
                omisiones=sum(c["esperado"] == "P" and c[variante] == "A" for c in casos),
                falsas_alarmas=sum(c["esperado"] == "A" and c[variante] == "P" for c in casos),
                aciertos=sum(c["esperado"] == c[variante] for c in casos),
                ms=None if None in tiempos else sum(tiempos),
                usd=None if None in importes else cf.texto(sum(map(cf.importe, importes))))


def decidir(base, nueva, perdidos):
    mejora = nueva["detecciones"] > base["detecciones"]
    incompleto = False
    if perdidos:
        return "retirar"
    for campo in ("ms", "usd"):
        antes, despues = base[campo], nueva[campo]
        if antes is None or despues is None:
            incompleto = True
            continue
        if campo == "usd":
            antes, despues = map(Decimal, (antes, despues))
        if despues > antes:
            return "retirar"
        mejora |= despues < antes
    if incompleto:
        return "datos_insuficientes"
    return "proponer_pr" if mejora else "conservar_base"


def evaluar(datos, wp):
    cegar(datos, wp)
    cf.exigir(datos["dictamen"] is not None)
    casos, ganados, perdidos = [], [], []
    for n, lote in enumerate(datos["lotes"], 1):
        filas = {p["variante"]: p["respuesta"] for p in datos["pases"] if p["lote"] == n}
        for i, caso in enumerate(lote):
            a, b = filas["base"][i], filas["nueva"][i]
            casos.append(dict(id=caso["id"], esperado=caso["esperado"], base=a, nueva=b))
            if a != b:
                destino = ganados if b == caso["esperado"] else perdidos
                destino.append(caso["id"])
    base = resumir(datos["pases"], casos, "base")
    nueva = resumir(datos["pases"], casos, "nueva")
    return dict(wp=wp, propuesta=datos["propuesta"], base=base, nueva=nueva,
                ganados=ganados, perdidos=perdidos, casos=casos,
                decision=decidir(base, nueva, perdidos))


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "Compruebe el WP y el modo de comparación.\n")


def main():
    parser = Parser(allow_abbrev=False, description="Comparación ciega de dos instrucciones")
    parser.add_argument("wp")
    parser.add_argument("modo", choices=("cegar", "evaluar"))
    args = parser.parse_args()
    try:
        bruto = sys.stdin.buffer.read(cf.MAX_BYTES + 1)
        cf.exigir(len(bruto) <= cf.MAX_BYTES)
        datos = json.loads(bruto.decode("utf-8"), object_pairs_hook=cf.objeto_unico)
        funcion = cegar if args.modo == "cegar" else evaluar
        resultado = funcion(datos, args.wp)
    except (ValueError, KeyError, TypeError, RecursionError, OSError):
        print("Compruebe el expediente, sus condiciones y el dictamen.", file=sys.stderr)
        return 2
    print(json.dumps(resultado, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
