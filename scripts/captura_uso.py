"""Captura por invocación y conciliación local, sin lanzar proveedores. Manual 12."""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from decimal import Decimal, localcontext
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coste_fases as cf


def invalidar(*_):
    raise ValueError("Entrada inválida")


def cargar(linea):
    dato = json.loads(linea, parse_float=Decimal, parse_constant=invalidar,
                      object_pairs_hook=cf.objeto_unico)
    cf.exigir(isinstance(dato, dict))
    return dato


def entero(n):
    if n is not None:
        cf.exigir(type(n) is int and 0 <= n <= 10**12)
    return n


def dinero(n):
    if n is None:
        return None
    cf.exigir(type(n) in (str, int, Decimal))
    if isinstance(n, str):
        cf.exigir(re.fullmatch(r"[0-9]{1,9}(\.[0-9]{1,24})?", n))
    valor = Decimal(n)
    cf.exigir(-24 <= valor.as_tuple().exponent <= 8 and 0 <= valor < 10**9)
    return valor


def sesion(identificador, etiquetas=()):
    if identificador is None:
        return None
    cf.exigir(isinstance(identificador, str) and identificador)
    cf.exigir(all(identificador not in nombre for nombre in etiquetas))
    return hashlib.sha256(identificador.encode("utf-8")).hexdigest()


def modelo(entrada, cache, creacion, salida, razonamiento, usd):
    return dict(entrada=entrada, cache=cache, creacion=creacion, salida=salida,
                razonamiento=razonamiento, usd=cf.texto(dinero(usd)))


def codex(lineas, nombre, etiquetas):
    """Un turno de exec. Solo se conserva la telemetría terminal."""
    hilo, iniciado, fin = None, False, None
    for linea in lineas:
        evento = cargar(linea)
        tipo = evento["type"]
        cf.exigir(isinstance(tipo, str) and fin is None)
        if tipo == "thread.started":
            cf.exigir(hilo is None and not iniciado)
            hilo = evento["thread_id"]
            cf.exigir(isinstance(hilo, str) and hilo)
        elif tipo == "turn.started":
            cf.exigir(not iniciado)
            iniciado = True
        elif tipo in ("turn.completed", "turn.failed"):
            cf.exigir(iniciado or tipo == "turn.failed")
            fin = evento
        else:
            cf.exigir(tipo == "error" or tipo.startswith("item."))
    estado = "incompleto" if fin is None else ("ok" if fin["type"] == "turn.completed" else "fallo")
    uso = (fin or {}).get("usage")
    if uso is None:
        uso = {}
    cf.exigir(isinstance(uso, dict))
    if fin and fin.get("model") is not None:
        observado = cf.etiqueta(fin["model"])
        cf.exigir(nombre in ("sin_desglose", observado))
        nombre = observado
    m = modelo(uso.get("input_tokens"), uso.get("cached_input_tokens"), 0,
               uso.get("output_tokens"), uso.get("reasoning_output_tokens"), None)
    huella = sesion(hilo, (*etiquetas, nombre))
    return dict(sesion_sha256=huella, resultado=estado, turnos=1 if fin else None,
                duracion_ms=None, subtipo=(fin or {}).get("type"), usd=None, parcial=False,
                modelos={nombre: m})


SUBTIPOS = ("success", "error_during_execution", "error_max_turns", "error_max_budget_usd",
            "error_max_structured_output_retries", "otro")


def claude(dato, etiquetas=()):
    """Un solo result de sesión nueva. usage no abarca todo el árbol."""
    cf.exigir(dato.get("type") == "result" and type(dato["is_error"]) is bool)
    subtipo = dato["subtype"]
    cf.exigir(isinstance(subtipo, str) and subtipo)
    fallo = dato["is_error"] or subtipo != "success"
    modelos = {}
    mapa = dato.get("modelUsage")
    cf.exigir(mapa is None or isinstance(mapa, dict))
    for nombre, u in (mapa or {}).items():
        cf.exigir(isinstance(u, dict) and nombre != "sin_desglose")
        base = entero(u.get("inputTokens"))
        cache = entero(u.get("cacheReadInputTokens"))
        creacion = entero(u.get("cacheCreationInputTokens"))
        entrada = None if None in (base, cache, creacion) else base + cache + creacion
        coste = dinero(u.get("costUSD"))
        if u.get("costBasis") == "unknown":
            coste = None
        modelos[cf.etiqueta(nombre)] = modelo(entrada, cache, creacion, u.get("outputTokens"),
                                             u.get("thinkingTokens"), coste)
    usd = dinero(dato.get("total_cost_usd"))
    parcial = any(u.get("costBasis") == "unknown" for u in (mapa or {}).values())
    if not modelos:
        modelos["sin_desglose"] = modelo(None, None, None, None, None, usd)
    huella = sesion(dato.get("session_id"), (*etiquetas, *modelos))
    return dict(sesion_sha256=huella, resultado="fallo" if fallo else "ok",
                turnos=entero(dato.get("num_turns")), duracion_ms=entero(dato.get("duration_ms")),
                subtipo=subtipo if subtipo in SUBTIPOS else "otro", usd=cf.texto(usd),
                parcial=parcial, modelos=modelos)


def volumen(m):
    cf.campos(m, ("entrada", "cache", "creacion", "salida", "razonamiento", "usd"))
    entrada, cache, creacion, salida, razon = (
        entero(m[k]) for k in ("entrada", "cache", "creacion", "salida", "razonamiento"))
    dinero(m["usd"])
    if razon is not None and salida is not None:
        cf.exigir(razon <= salida)
    if entrada is not None:
        cf.exigir((cache or 0) + (creacion or 0) <= entrada)
    if None in (entrada, cache, creacion, salida):
        return None
    return entrada - cache, cache, salida


def validar(fila, wp):
    cf.campos(fila, ("wp", "id", "fase", "capa", "ciclo", "instrumento", "version_cli",
                     "fecha_utc", "sesion_sha256", "turnos", "duracion_ms", "resultado",
                     "subtipo", "modelos", "usd", "parcial"))
    cf.exigir(type(fila["parcial"]) is bool)
    cf.exigir(fila["wp"] == wp and fila["fase"] in (*cf.FASES, "sin_desglose"))
    cf.etiqueta(fila["id"])
    cf.etiqueta(fila["capa"])
    cf.exigir(entero(fila["ciclo"]) in (0, 1, 2))
    cf.exigir(re.fullmatch(r"[0-9]+(?:\.[0-9]+)+(?:-[a-zA-Z0-9.-]+)?", cf.etiqueta(fila["version_cli"])))
    datetime.strptime(fila["fecha_utc"], "%Y-%m-%dT%H:%M:%SZ")
    huella = fila["sesion_sha256"]
    cf.exigir(huella is None or re.fullmatch(r"[0-9a-f]{64}", huella))
    entero(fila["turnos"])
    entero(fila["duracion_ms"])
    dinero(fila["usd"])
    modelos = fila["modelos"]
    cf.exigir(isinstance(modelos, dict) and modelos)
    for nombre, datos in modelos.items():
        cf.etiqueta(nombre)
        volumen(datos)
    if huella is not None:
        etiquetas = (wp, fila["id"], fila["fase"], fila["capa"], fila["version_cli"], *modelos)
        cf.exigir(all(sesion(x) != huella for x in etiquetas))
    if fila["instrumento"] == "codex":
        estados = {None: "incompleto", "turn.failed": "fallo", "turn.completed": "ok"}
        cf.exigir(fila["resultado"] == estados[fila["subtipo"]] and fila["usd"] is None)
        cf.exigir(len(modelos) == 1)
        m = next(iter(modelos.values()))
        cf.exigir(m["usd"] is None and m["creacion"] == 0)
    else:
        cf.exigir(fila["instrumento"] == "claude" and fila["subtipo"] in SUBTIPOS)
        cf.exigir(fila["resultado"] in ("ok", "fallo"))
        cf.exigir(fila["resultado"] == "fallo" or fila["subtipo"] == "success")


class Grupo:
    """Una contribución por ejecución, o por modelo dentro de la ejecución."""
    def __init__(self):
        self.cuenta = cf.Cuenta()
        self.estimacion = Decimal(0)
        self.cotizadas = 0

    def agregar(self, fallo, coste, volumenes, estimado):
        conocidos = sum(sum(v) for v in volumenes if v is not None)
        self.cuenta.sumar(fallo, coste, (conocidos,))
        if None in volumenes:
            self.cuenta.sin_tokens += 1
        if estimado is not None:
            self.cotizadas += 1
            self.estimacion += estimado

    def salida(self, cambio):
        return dict(**self.cuenta.resumen(cambio), cotizadas=self.cotizadas,
                    usd_estimado=cf.texto(self.estimacion) if self.cotizadas else None)


def resumen(wp, control, filas):
    cf.campos(control, ("wp", "ids", "usd_referencia", "usd_por_eur", "tarifas",
                        "minutos_humanos", "aceptada"))
    ids = control["ids"]
    cf.exigir(control["wp"] == wp and isinstance(ids, list) and ids)
    esperados = {cf.etiqueta(x) for x in ids}
    cf.exigir(len(esperados) == len(ids) and type(control["aceptada"]) is bool)
    minutos = entero(control["minutos_humanos"])
    referencia, cambio = dinero(control["usd_referencia"]), dinero(control["usd_por_eur"])
    cf.exigir(cambio is None or cambio > 0)
    tarifas = {}
    cf.exigir(isinstance(control["tarifas"], dict))
    for nombre, precios in control["tarifas"].items():
        cf.exigir(isinstance(precios, list) and len(precios) == 3)
        tarifas[cf.etiqueta(nombre)] = [cf.importe(p) for p in precios]

    grupos = {"fase": {}, "capa": {}, "modelo": {}}
    total = Grupo()
    cruces = {}
    vistos, sesiones, avisos = set(), set(), set()
    pasos = []
    for fila in filas:
        validar(fila, wp)
        identidad, huella = fila["id"], fila["sesion_sha256"]
        cf.exigir(identidad in esperados and identidad not in vistos)
        vistos.add(identidad)
        if huella is not None:
            cf.exigir(huella not in sesiones)
            sesiones.add(huella)
        fallo = fila["resultado"] == "fallo"
        if fila["instrumento"] == "claude" and None in (fila["turnos"], fila["duracion_ms"]):
            avisos.add("metadatos_claude_incompletos")
        if fila["resultado"] == "incompleto":
            avisos.add("sin_final")
        if "sin_desglose" in (fila["fase"], fila["capa"]):
            avisos.add("atribucion_incompleta")
        coste = dinero(fila["usd"])
        if fila["parcial"]:
            avisos.add("precio_desconocido")
            coste = None
        volumenes, importes = [], []
        estimacion = None
        for nombre, m in fila["modelos"].items():
            v, usd = volumen(m), dinero(m["usd"])
            volumenes.append(v)
            importes.append(usd)
            if nombre == "sin_desglose":
                avisos.add("modelo_desconocido")
            elif fila["instrumento"] == "codex":
                estimacion = cf.cotizar(v, tarifas.get(nombre))
            clave = (fila["fase"], fila["capa"], nombre)
            cruces.setdefault(clave, Grupo()).agregar(fallo, usd, [v], estimacion)
            grupos["modelo"].setdefault(nombre, Grupo()).agregar(fallo, usd, [v], estimacion)
        if coste is not None:
            if None in importes:
                avisos.add("importe_por_modelo_incompleto")
            elif sum(importes) != coste:
                avisos.add("descuadre_modelos")
        total.agregar(fallo, coste, volumenes, estimacion)
        for campo in ("fase", "capa"):
            grupo = grupos[campo].setdefault(fila[campo], Grupo())
            grupo.agregar(fallo, coste, volumenes, estimacion)
        pasos.append(dict(id=identidad, fase=fila["fase"], capa=fila["capa"], ciclo=fila["ciclo"],
                          resultado=fila["resultado"], **total.salida(cambio)))

    acumulado = total.salida(cambio)
    faltan = [x for x in ids if x not in vistos]
    if faltan:
        avisos.add("faltan_invocaciones")
    if acumulado["sin_tokens"]:
        avisos.add("tokens_incompletos")
    if acumulado["sin_importe"]:
        avisos.add("importes_incompletos")
    usd_wp = None if faltan else acumulado["usd_total"]
    if referencia is None or usd_wp is None:
        conciliacion = "incompleta"
    else:
        conciliacion = "coincide" if Decimal(usd_wp) == referencia else "difiere"
    if conciliacion != "coincide":
        avisos.add("revisar_conciliacion")
    informe = dict(wp=wp, esperadas=len(ids), faltan=faltan, total=acumulado, pasos=pasos,
                   usd_wp=usd_wp, usd_referencia=cf.texto(referencia), conciliacion=conciliacion,
                   avisos=sorted(avisos), minutos_humanos=minutos, aceptada=control["aceptada"],
                   usd_por_entrega_aceptada=usd_wp if control["aceptada"] and not avisos else None)
    informe["por_fase_capa_modelo"] = [
        dict(fase=fase, capa=capa, modelo=nombre, **grupo.salida(cambio))
        for (fase, capa, nombre), grupo in cruces.items()]
    for campo, tabla in grupos.items():
        informe["por_" + campo] = {k: g.salida(cambio) for k, g in tabla.items()}
    return informe


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "Argumentos inválidos. Consulte --help.\n")


def argumentos():
    parser = Parser(allow_abbrev=False, description="Captura y conciliación de uso. Manual 12.")
    parser.add_argument("wp")
    modos = parser.add_subparsers(dest="modo", required=True)
    for instrumento in ("codex", "claude"):
        sub = modos.add_parser(instrumento, allow_abbrev=False)
        for campo in ("id", "fase", "capa", "version-cli"):
            sub.add_argument("--" + campo, required=True)
        sub.add_argument("--ciclo", type=int, default=0)
        if instrumento == "codex":
            sub.add_argument("--modelo", default="sin_desglose")
        else:
            sub.add_argument("--nueva", action="store_true", required=True)
    modos.add_parser("resumen", allow_abbrev=False).add_argument("--estricto", action="store_true")
    opciones = [s.split("=", 1)[0] for s in sys.argv[1:] if s.startswith("--")]
    cf.exigir(len(opciones) == len(set(opciones)))
    args = parser.parse_args()
    cf.exigir(re.fullmatch(r"WP-[0-9]{3}", args.wp))
    return args


def ejecutar(args, bruto):
    # Solo LF delimita registros JSONL. El CR de CRLF es espacio JSON válido.
    lineas = bruto.removesuffix("\n").split("\n") if bruto else []
    if args.modo == "resumen":
        entradas = (cargar(s) for s in lineas)
        informe = resumen(args.wp, next(entradas), entradas)
        return informe, 3 if args.estricto and informe["avisos"] else 0
    etiquetas = (args.wp, args.id, args.fase, args.capa, args.version_cli)
    if args.modo == "codex":
        datos = codex(lineas, args.modelo, etiquetas)
    else:
        datos = claude(cargar(bruto), etiquetas)
    fila = dict(wp=args.wp, id=args.id, fase=args.fase, capa=args.capa, ciclo=args.ciclo,
                instrumento=args.modo, version_cli=args.version_cli,
                fecha_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), **datos)
    validar(fila, args.wp)
    return fila, 0


def main():
    try:
        args = argumentos()
        bruto = sys.stdin.buffer.read(16_000_001)
        cf.exigir(len(bruto) <= 16_000_000)
        with localcontext() as contexto:
            contexto.prec = 64
            salida, codigo = ejecutar(args, bruto.decode("utf-8"))
    except (ValueError, KeyError, TypeError, RecursionError, OSError, StopIteration, ArithmeticError):
        print("Captura inválida. Revise origen, etiquetas, formato e inventario.", file=sys.stderr)
        return 2
    print(json.dumps(salida, ensure_ascii=False))
    return codigo


if __name__ == "__main__":
    sys.exit(main())
