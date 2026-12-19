"""Calculador auxiliar sin efectos externos. Véase docs/manual/10-coste-por-fase.md."""
import argparse
import json
import re
import sys
from dataclasses import dataclass
from decimal import Decimal, localcontext


FASES = ("analisis", "plan", "revision_plan", "implementacion", "qa", "revision_final", "cierre")
MAX_BYTES = 2_000_000


def exigir(condicion, mensaje="Estructura o valor inválido"):
    if not condicion:
        raise ValueError(mensaje)


def objeto_unico(pares):
    objeto = dict(pares)
    exigir(len(objeto) == len(pares), "Clave JSON repetida")
    return objeto


def campos(objeto, nombres):
    exigir(isinstance(objeto, dict) and set(objeto) == set(nombres))


def etiqueta(valor):
    exigir(isinstance(valor, str) and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,63}", valor))
    return valor


def importe(valor):
    exigir(isinstance(valor, str) and re.fullmatch(r"(0|[1-9][0-9]{0,8})(\.[0-9]{1,12})?", valor),
           "Importe inválido. Use texto decimal no negativo")
    return Decimal(valor)


def texto(valor):
    return None if valor is None else format(valor, "f")


def cantidades(tokens):
    """Entrada y salida incluyen caché y razonamiento respectivamente."""
    if tokens is None:
        return None
    campos(tokens, ("entrada", "cache", "salida", "razonamiento"))
    exigir(all(type(n) is int and 0 <= n <= 10**9 for n in tokens.values()))
    exigir(tokens["cache"] <= tokens["entrada"] and tokens["razonamiento"] <= tokens["salida"])
    return tokens["entrada"] - tokens["cache"], tokens["cache"], tokens["salida"]


@dataclass
class Cuenta:
    llamadas: int = 0
    fallos: int = 0
    usd: Decimal = Decimal(0)
    sin_importe: int = 0
    tokens: int = 0
    sin_tokens: int = 0

    def sumar(self, fallo, coste, volumen):
        self.llamadas += 1
        self.fallos += fallo
        if coste is None:
            self.sin_importe += 1
        else:
            self.usd += coste
        if volumen is None:
            self.sin_tokens += 1
        else:
            self.tokens += sum(volumen)

    def resumen(self, tipo):
        completo = self.llamadas > 0 and not self.sin_importe
        return dict(llamadas=self.llamadas, fallos=self.fallos, sin_importe=self.sin_importe,
                    tokens_conocidos=self.tokens, sin_tokens=self.sin_tokens,
                    usd_conocido=texto(self.usd), usd_total=texto(self.usd) if completo else None,
                    eur_total=texto(self.usd / tipo) if tipo and completo else None)


def cotizar(volumen, precios):
    """USD para una carga con tarifa lineal de contexto corto."""
    if precios is None or volumen is None or sum(volumen[:2]) > 272_000:
        return None
    return sum(n * p for n, p in zip(volumen, precios)) / 1_000_000


def simular(eventos, perfil, tarifas):
    """Repetir todo el volumen con un único modelo por fase y tarifas lineales."""
    if not eventos:
        return None
    suma = Decimal(0)
    for fase, volumen in eventos:
        precios = tarifas.get(perfil.get(fase))
        coste = cotizar(volumen, precios)
        if coste is None:
            return None
        suma += coste
    return texto(suma)


def informe(datos, wp, seleccionado):
    campos(datos, ("version", "wp", "perfil", "presupuesto_eur", "reserva_eur",
                   "usd_por_eur", "tarifas", "perfiles", "eventos"))
    exigir(type(datos["version"]) is int and datos["version"] == 1)
    exigir(re.fullmatch(r"WP-[0-9]{3}", wp) and datos["wp"] == wp, "WP incorrecto")
    techo, reserva = importe(datos["presupuesto_eur"]), importe(datos["reserva_eur"])
    tipo = datos["usd_por_eur"]
    if tipo is not None:
        tipo = importe(tipo)
        exigir(tipo > 0, "El tipo debe ser positivo")

    tarifas = {}
    exigir(isinstance(datos["tarifas"], dict))
    for nombre, precios in datos["tarifas"].items():
        exigir(isinstance(precios, list) and len(precios) == 3)
        tarifas[etiqueta(nombre)] = [importe(p) for p in precios]
    perfiles = datos["perfiles"]
    exigir(isinstance(perfiles, dict) and 1 <= len(perfiles) <= 20)
    for nombre, mapa in perfiles.items():
        etiqueta(nombre)
        campos(mapa, FASES)
        for modelo in mapa.values():
            etiqueta(modelo)
    exigir(etiqueta(datos["perfil"]) in perfiles)
    actual = datos["perfil"] if seleccionado is None else seleccionado
    exigir(actual in perfiles, "Perfil desconocido")
    plan = {fase: dict(modelo=perfiles[actual][fase], solo_lectura=fase.startswith("revision_"))
            for fase in FASES}

    total = Cuenta()
    grupos = {"fase": {}, "capa": {}, "modelo": {}}
    ids, pasos, volumenes = set(), [], []
    exigir(isinstance(datos["eventos"], list))
    for evento in datos["eventos"]:
        campos(evento, ("id", "fase", "capa", "modelo", "resultado", "ciclo", "tokens", "usd"))
        identificador = etiqueta(evento["id"])
        exigir(identificador not in ids, "Identificador repetido")
        ids.add(identificador)
        exigir(evento["fase"] in (*FASES, "sin_desglose"))
        exigir(evento["resultado"] in ("ok", "fallo", "cancelado"))
        exigir(type(evento["ciclo"]) is int and 0 <= evento["ciclo"] <= 2)
        coste = None if evento["usd"] is None else importe(evento["usd"])
        volumen = cantidades(evento["tokens"])
        volumenes.append((evento["fase"], volumen))
        fallo = evento["resultado"] == "fallo"
        total.sumar(fallo, coste, volumen)
        for clave, cuentas in grupos.items():
            cuenta = cuentas.setdefault(etiqueta(evento[clave]), Cuenta())
            cuenta.sumar(fallo, coste, volumen)
        pasos.append(dict(id=identificador, fase=evento["fase"], resultado=evento["resultado"],
                          ciclo=evento["ciclo"], **total.resumen(tipo)))

    # Comparar sin redondear a céntimos ni dividir antes de decidir.
    if reserva > techo or (tipo and total.usd > (techo - reserva) * tipo):
        estado = "exceso"
    elif not total.llamadas or total.sin_importe or tipo is None:
        estado = "incompleto"
    else:
        estado = "dentro"
    salida = dict(wp=wp, perfil=actual, plan=plan, estado=estado, presupuesto_eur=texto(techo),
                  reserva_eur=texto(reserva), total=total.resumen(tipo), pasos=pasos,
                  simulaciones_usd={k: simular(volumenes, v, tarifas) for k, v in perfiles.items()})
    for clave, cuentas in grupos.items():
        salida["por_" + clave] = {k: v.resumen(tipo) for k, v in cuentas.items()}
    return salida


def main():
    parser = argparse.ArgumentParser(description="Compara perfiles y suma un registro JSON por stdin.")
    parser.add_argument("wp")
    parser.add_argument("--perfil")
    args = parser.parse_args()
    try:
        bruto = sys.stdin.buffer.read(MAX_BYTES + 1)
        exigir(len(bruto) <= MAX_BYTES, "Registro demasiado grande")
        datos = json.loads(bruto.decode("utf-8"), object_pairs_hook=objeto_unico)
        with localcontext() as contexto:
            contexto.prec = 48
            resultado = informe(datos, args.wp, args.perfil)
    except (ValueError, RecursionError, OSError):
        print("Entrada inválida. Revise WP, perfil, campos, importes e identificadores.", file=sys.stderr)
        return 2
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0 if resultado["estado"] == "dentro" else 3


if __name__ == "__main__":
    sys.exit(main())
