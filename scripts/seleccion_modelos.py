"""Ensayo local de selección por fase. Nunca conecta con un proveedor real."""
import argparse
import json
import re
import sys
from decimal import Decimal, localcontext
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coste_fases as cf  # noqa: E402


REVISIONES = ("revision_plan", "revision_final")


def nombre(valor):
    cf.exigir(cf.etiqueta(valor) != "sin_desglose")
    return valor


def validar(datos, wp, perfil):
    cf.campos(datos, ("plan", "revisor", "limites_usd", "capas", "proveedores"))
    plan = datos["plan"]
    # No procesar ni simular historial como si formara parte del ensayo nuevo.
    cf.exigir(isinstance(plan, dict) and plan.get("eventos") == [])
    politica = cf.informe(plan, wp, perfil)
    nombre(datos["revisor"])
    for mapa in plan["perfiles"].values():
        for modelo in mapa.values():
            nombre(modelo)
    cf.campos(datos["capas"], cf.FASES)
    cf.campos(datos["limites_usd"], cf.FASES)
    for fase in cf.FASES:
        nombre(datos["capas"][fase])
        cf.exigir(cf.importe(datos["limites_usd"][fase]) > 0)
    cf.exigir(isinstance(datos["proveedores"], dict))
    for modelo, ficha in datos["proveedores"].items():
        nombre(modelo)
        cf.campos(ficha, ("disponible", "resultado", "tokens", "usd"))
        cf.exigir(type(ficha["disponible"]) is bool and ficha["resultado"] in ("ok", "fallo"))
        cf.cantidades(ficha["tokens"])
        if ficha["usd"] is not None:
            cf.importe(ficha["usd"])
    return politica


def invocar(peticion, proveedores):
    """El modelo solicitado determina qué recibo ficticio se obtiene."""
    modelo = peticion["modelo"]
    ficha = proveedores[modelo]
    # El doble de proveedor limita de forma independiente el acceso que confirma.
    permiso = "lectura"
    if peticion["fase"] == "implementacion" and peticion["permiso"] == "edicion_simulada":
        permiso = "edicion_simulada"
    return dict(modelo=modelo, permiso=permiso, resultado=ficha["resultado"],
                tokens=ficha["tokens"], usd=ficha["usd"])


def contrastar(peticion, recibo, precios):
    if any(recibo[k] != peticion[k] for k in ("modelo", "permiso")):
        return "respuesta_incompatible"
    if recibo["usd"] is None:
        return "recibo_incompleto"
    importe = cf.importe(recibo["usd"])
    if importe > cf.importe(peticion["limite_usd"]):
        return "limite_superado"
    esperado = cf.cotizar(cf.cantidades(recibo["tokens"]), [cf.importe(p) for p in precios])
    if esperado is None:
        return "recibo_incompleto"
    if importe != esperado:
        return "descuadre"
    if recibo["resultado"] != "ok":
        return "fallo_proveedor"
    return None


def ensayar(datos, wp, perfil=None):
    with localcontext() as contexto:
        # Hasta 21 dígitos por importe y dos factores al convertir los límites.
        contexto.prec = 60
        politica = validar(datos, wp, perfil)
        plan = datos["plan"]
        pasos, eventos = [], []

        def informe(motivo=None):
            resumen = cf.informe(dict(plan, eventos=eventos), wp, perfil)
            return dict(wp=wp, simulado=True, perfil=politica["perfil"], pasos=pasos,
                        estado="detenido" if motivo else "completo", motivo=motivo,
                        **{k: resumen[k] for k in ("total", "por_fase", "por_capa", "por_modelo")})

        seleccion = politica["plan"]
        if any(seleccion[f]["modelo"] != datos["revisor"] for f in REVISIONES):
            return informe("revisor_incompatible")
        if plan["usd_por_eur"] is None:
            return informe("sin_cambio")
        cambio = cf.importe(plan["usd_por_eur"])
        presupuesto = cf.importe(plan["presupuesto_eur"]) * cambio
        extra = cf.importe(plan["reserva_eur"]) * cambio
        limites = datos["limites_usd"]
        gastado = Decimal(0)
        for i, fase in enumerate(cf.FASES):
            modelo = seleccion[fase]["modelo"]
            permiso = "edicion_simulada" if fase == "implementacion" else "lectura"
            peticion = dict(fase=fase, modelo=modelo, capa=datos["capas"][fase],
                            permiso=permiso, limite_usd=limites[fase])
            # La revisión actual ya está presupuestada como llamada. Solo proteger las futuras.
            protegido = extra + sum(cf.importe(limites[f]) for f in cf.FASES[i + 1:] if f in REVISIONES)
            saldo = presupuesto - gastado
            paso = dict(**peticion, saldo_antes_usd=cf.texto(saldo), protegido_usd=cf.texto(protegido),
                        enviada=False, acumulado_usd=cf.texto(gastado))
            pasos.append(paso)
            if saldo < protegido + cf.importe(limites[fase]):
                return informe("saldo_insuficiente")
            proveedor = datos["proveedores"].get(modelo)
            if proveedor is None or not proveedor["disponible"]:
                return informe("proveedor_no_disponible")
            precios = plan["tarifas"].get(modelo)
            if precios is None:
                return informe("sin_tarifa")

            recibo = invocar(peticion, datos["proveedores"])
            paso.update(enviada=True, observado=recibo)
            # Incluso un fallo o un exceso puede haber consumido presupuesto.
            eventos.append(dict(id=fase, fase=fase, capa=peticion["capa"], ciclo=0,
                                modelo=recibo["modelo"], tokens=recibo["tokens"],
                                usd=recibo["usd"], resultado=recibo["resultado"]))
            if recibo["usd"] is not None:
                gastado += cf.importe(recibo["usd"])
                paso["acumulado_usd"] = cf.texto(gastado)
            else:
                paso["acumulado_usd"] = None
            motivo = contrastar(peticion, recibo, precios)
            if motivo:
                return informe(motivo)
        return informe()


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "Argumentos inválidos. Consulte --help.\n")


def main():
    parser = Parser(allow_abbrev=False, description="Ensayo de perfiles sin proveedores reales")
    parser.add_argument("wp")
    parser.add_argument("--perfil", action="append", default=[])
    args = parser.parse_args()
    try:
        cf.exigir(re.fullmatch(r"WP-[0-9]{3}", args.wp) and len(args.perfil) <= 1)
        bruto = sys.stdin.buffer.read(cf.MAX_BYTES + 1)
        cf.exigir(len(bruto) <= cf.MAX_BYTES)
        datos = json.loads(bruto.decode("utf-8"), object_pairs_hook=cf.objeto_unico)
        salida = ensayar(datos, args.wp, args.perfil[0] if args.perfil else None)
    except (ValueError, KeyError, TypeError, RecursionError, OSError):
        print("Compruebe el WP, el perfil y el formato del ensayo.", file=sys.stderr)
        return 2
    print(json.dumps(salida, ensure_ascii=False))
    return 0 if salida["estado"] == "completo" else 1


if __name__ == "__main__":
    sys.exit(main())
