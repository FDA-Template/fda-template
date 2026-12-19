"""Indicadores descriptivos por grupo de entregas. Manual 22."""
import json
import re
import sys
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coste_fases as cf  # noqa: E402
from memoria_errores import leer  # noqa: E402

MEDIDAS = ("minutos", "tokens", "usd")
PERFIL = ("familia", "alcance", "riesgo")


def causas(lista):
    cf.exigir(isinstance(lista, list) and len(lista) <= 250)
    cf.exigir(all(re.fullmatch(r"ERR-[0-9]{3}|WP-[0-9]{3}-H[1-9][0-9]?", c) for c in lista))
    cf.exigir(len(set(lista)) == len(lista))
    return set(lista)


def validar(fila):
    cf.campos(fila, ("wp", "origen", *PERFIL, "estado", "ciclos", "causas",
                     "oportunidades", *MEDIDAS, "estado_coste"))
    cf.exigir(re.fullmatch(r"WP-[0-9]{3}", fila["wp"]))
    cf.exigir(fila["origen"] in ("observado", "sintetico"))
    cf.etiqueta(fila["familia"])
    cf.etiqueta(fila["alcance"])
    cf.exigir(fila["riesgo"] in ("bajo", "medio", "alto"))
    cf.exigir(fila["estado"] in ("aceptado", "integrado", "revertido"))
    for campo in ("ciclos", "minutos", "tokens"):
        valor = fila[campo]
        if campo != "ciclos" and valor is None:
            continue
        cf.exigir(type(valor) is int and 0 <= valor <= 10**15)
    opciones = fila["oportunidades"]
    if opciones is not None:
        cf.exigir(isinstance(opciones, dict) and len(opciones) <= 100)
        for clave, usada in opciones.items():
            cf.exigir(re.fullmatch(r"OP-[0-9]{3}", clave) and type(usada) is bool)
    estado = fila["estado_coste"]
    cf.exigir(estado in ("medido", "estimado", "no_disponible"))
    cf.exigir((fila["usd"] is None) == (estado == "no_disponible"))
    if fila["usd"] is not None:
        cf.importe(fila["usd"])


def texto(valor):
    """Redondear solo al publicar, sin pasar por coma flotante binaria."""
    with localcontext() as contexto:
        contexto.prec = 24
        numero = Decimal(valor.numerator) / Decimal(valor.denominator)
        return format(numero.normalize(), "f")


def porcentaje(parte, total):
    return texto(Fraction(100 * parte, total)) if total else None


def consumo(filas, medida, aceptadas):
    valores = [Fraction(f[medida]) for f in filas if f[medida] is not None]
    estimadas = sum(f["estado_coste"] == "estimado" for f in filas) if medida == "usd" else 0
    completo = len(valores) == len(filas) and not estimadas
    total = sum(valores, Fraction()) if completo else None
    unidad = None
    if completo and aceptadas and not any(f["estado"] == "integrado" for f in filas):
        unidad = total / aceptadas
    return dict(con_datos=len(valores), estimadas=estimadas,
                total=texto(total) if total is not None else None,
                por_aceptada=texto(unidad) if unidad is not None else None), unidad


def grupo(filas, historial):
    """El historial abarca la referencia y solo las entregas ya recorridas."""
    detalle = []
    for fila in filas:
        repetidas = None
        if fila["causas"] is None:
            historial = None
        else:
            actuales = set(fila["causas"])
            if historial is not None:
                repetidas = sorted(actuales & historial)
                historial.update(actuales)
        detalle.append(dict(wp=fila["wp"], recurrentes=repetidas))

    n = len(filas)
    revisadas = sum(f["causas"] is not None for f in filas)
    inventarios = [f["oportunidades"] for f in filas if f["oportunidades"] is not None]
    oportunidades = sum(map(len, inventarios)) if len(inventarios) == n else None
    usos = sum(sum(i.values()) for i in inventarios) if len(inventarios) == n else None
    afectadas = sum(bool(d["recurrentes"]) for d in detalle) if historial is not None else None
    aceptadas = sum(f["estado"] == "aceptado" for f in filas)
    resumen = dict(
        entregas=n, aceptadas=aceptadas, revertidas=sum(f["estado"] == "revertido" for f in filas),
        pendientes=sum(f["estado"] == "integrado" for f in filas),
        ciclos=sum(f["ciclos"] for f in filas), con_causas_revisadas=revisadas,
        causas=sum(len(f["causas"]) for f in filas) if revisadas == n else None,
        recurrentes=sum(len(d["recurrentes"]) for d in detalle) if historial is not None else None,
        wp_con_recurrencia=afectadas,
        recurrencia_pct=porcentaje(afectadas, n) if afectadas is not None else None,
        con_inventario=len(inventarios), oportunidades=oportunidades, reutilizadas=usos,
        reutilizacion_pct=porcentaje(usos, oportunidades), por_wp=detalle)
    unidades = {}
    for medida in MEDIDAS:
        resumen[medida], unidades[medida] = consumo(filas, medida, aceptadas)
    return resumen, unidades, historial


def informe(datos, wp):
    cf.campos(datos, ("version", "wp", "antecedentes", "referencia", "actual"))
    cf.exigir(type(datos["version"]) is int and datos["version"] == 1)
    cf.exigir(re.fullmatch(r"WP-[0-9]{3}", wp) and datos["wp"] == wp)
    historial = causas(datos["antecedentes"])
    anterior, posterior = datos["referencia"], datos["actual"]
    for bloque in (anterior, posterior):
        cf.exigir(isinstance(bloque, list) and 1 <= len(bloque) <= 100)
    filas = anterior + posterior
    for fila in filas:
        validar(fila)
    ids = [f["wp"] for f in filas]
    cf.exigir(ids == sorted(set(ids)))
    cf.exigir(all(c[:6] < ids[0] for c in historial if c.startswith("WP-")))
    conocidas = historial.copy()
    for fila in filas:
        if fila["causas"] is not None:
            for clave in causas(fila["causas"]):
                if clave.startswith("WP-"):
                    cf.exigir(clave[:6] == fila["wp"] or clave in conocidas)
                conocidas.add(clave)
    cf.exigir(len({f["origen"] for f in filas}) == 1)
    comparables = len({tuple(f[k] for k in PERFIL) for f in filas}) == 1
    base, antes, historial = grupo(anterior, historial)
    actual, ahora, _ = grupo(posterior, historial)
    diferencias = {}
    for medida in MEDIDAS:
        previo, nuevo = antes[medida], ahora[medida]
        if comparables and previo is not None and nuevo is not None:
            cambio = nuevo - previo
            diferencias[medida] = dict(cambio=texto(cambio), porcentaje=porcentaje(cambio, previo))
        else:
            diferencias[medida] = None
    return dict(wp=wp, origen=filas[0]["origen"], comparables=comparables,
                referencia=base, actual=actual, diferencias=diferencias, ahorro_atribuible=None)


def main(args):
    try:
        cf.exigir(len(args) == 1)
        resultado = informe(leer(sys.stdin.buffer, 65536), args[0])
    except (ValueError, KeyError, TypeError, RecursionError, OSError):
        print("Verifique la serie, los identificadores y las medidas del manual 22.", file=sys.stderr)
        return 2
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
