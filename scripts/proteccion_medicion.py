"""Simula la política de una principal y agrega observaciones locales. Manual 28."""
import json
import re
import sys
from decimal import Context, Decimal


LIMITE = 128 * 1024
MEDIDAS = ("intervenciones", "minutos", "correcciones")


def exigir(condicion):
    if not condicion:
        raise ValueError


def campos(objeto, claves):
    exigir(isinstance(objeto, dict) and set(objeto) == set(claves))


def unicas(pares):
    objeto = dict(pares)
    exigir(len(objeto) == len(pares))
    return objeto


def politica(datos):
    campos(datos, ("wp", "origen", "principal", "destino", "via", "revision", "controles"))
    exigir(datos["origen"] == "sintetico")
    for nombre in ("principal", "destino"):
        exigir(re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", datos[nombre]))
    exigir(datos["via"] in ("pr", "push"))
    exigir(type(datos["revision"]) is bool and type(datos["controles"]) is bool)
    if datos["destino"] != datos["principal"]:
        decision = "fuera_de_politica"
    elif datos["via"] == "pr" and datos["revision"] and datos["controles"]:
        decision = "permitir"
    else:
        decision = "denegar"
    return {"simulado": decision}


def codigo(valor):
    return isinstance(valor, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,32}", valor)


def medir(datos):
    campos(datos, ("wp", "origen", "lotes"))
    exigir(datos["origen"] in ("sintetico", "real"))
    lotes = datos["lotes"]
    exigir(isinstance(lotes, list) and 1 <= len(lotes) <= 100)
    ids, historial = set(), set()
    completos = True
    incidencias = recurrencias = 0
    # Cada entero del documento tiene a lo sumo LIMITE cifras. Al sumar
    # hasta 100 lotes, el acarreo puede añadir a lo sumo dos cifras.
    suma_exacta = Context(prec=LIMITE + 2)
    medidas = dict.fromkeys(MEDIDAS, Decimal(0))
    for lote in lotes:
        campos(lote, ("id", *MEDIDAS, "incidencias"))
        exigir(codigo(lote["id"]) and lote["id"] not in ids)
        ids.add(lote["id"])
        for nombre in MEDIDAS:
            valor = lote[nombre]
            # Solo el token JSON entero se decodifica como Decimal.
            exigir(valor is None or (type(valor) in (int, Decimal) and valor >= 0))
            if valor is None:
                medidas[nombre] = None
            elif medidas[nombre] is not None:
                medidas[nombre] = suma_exacta.add(medidas[nombre], valor)
        causas = lote["incidencias"]
        if causas is None:
            completos = False
        else:
            exigir(isinstance(causas, list) and len(causas) <= 1000 and all(map(codigo, causas)))
            actuales = set(causas)
            incidencias += len(causas)
            recurrencias += len(historial & actuales)
            historial.update(actuales)
    return dict(origen=datos["origen"], lotes=len(lotes), **medidas,
                incidencias=incidencias if completos else None,
                causas=len(historial) if completos else None,
                recurrencias=recurrencias if completos else None)


def main(argumentos):
    try:
        wp, modo = argumentos
        exigir(re.fullmatch(r"WP-[0-9]{3}", wp) and modo in ("politica", "medir"))
        bruto = sys.stdin.buffer.read(LIMITE + 1)
        exigir(len(bruto) <= LIMITE)
        datos = json.loads(bruto.decode("utf-8"), object_pairs_hook=unicas, parse_int=Decimal)
        exigir(isinstance(datos, dict) and datos.get("wp") == wp)
        resultado = politica(datos) if modo == "politica" else medir(datos)
        # La salida es un objeto plano. Solo los totales enteros exactos
        # necesitan escritura decimal directa como número JSON sin comillas.
        partes = []
        for clave, valor in resultado.items():
            literal = format(valor, "f") if isinstance(valor, Decimal) else json.dumps(valor)
            partes.append(json.dumps(clave) + ":" + literal)
        salida = "{" + ",".join(partes) + "}"
    except (ValueError, KeyError, TypeError, RecursionError, OSError):
        print('{"estado":"invalido"}')
        return 2
    print(salida)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
