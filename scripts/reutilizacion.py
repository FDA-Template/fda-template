"""Contrasta una decisión de planificación con el descubrimiento local. Manual 18."""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coste_fases as cf  # noqa: E402
import descubrir as d  # noqa: E402
import memoria_errores as memoria  # noqa: E402


BASE = ("version", "wp", "tarea", "requisitos")
PLAN = ("huella", "evaluaciones", "opcion", "elegida", "motivo", "alternativa",
        "prueba_prevista", "preservar", "consumidores", "contraste")
CRITERIOS = ("entradas", "salida", "vacios", "redondeo", "errores", "efectos")


def texto_opcional(valor):
    if valor is not None:
        memoria.validar_texto(valor, 600)


def contrato(valores, admitir_lagunas):
    cf.campos(valores, CRITERIOS)
    for valor in valores.values():
        if valor is not None or not admitir_lagunas:
            cf.etiqueta(valor)


def referencia(valor):
    cf.exigir(isinstance(valor, str) and len(valor) <= 2600 and re.fullmatch(
        r"(?:[a-zA-Z0-9_-]+/){1,23}[a-zA-Z0-9_-]+\.py:[1-9][0-9]{0,6}", valor))


def validar(datos, wp, modo):
    cf.exigir(modo in ("preparar", "revisar"))
    cf.campos(datos, BASE if modo == "preparar" else BASE + PLAN)
    cf.exigir(type(datos["version"]) is int and datos["version"] == 1)
    cf.exigir(re.fullmatch(r"WP-[0-9]{3}", wp) and datos["wp"] == wp)
    memoria.validar_texto(datos["tarea"], 2000)
    contrato(datos["requisitos"], False)
    if modo == "preparar":
        return
    cf.exigir(isinstance(datos["huella"], str) and re.fullmatch("[a-f0-9]{64}", datos["huella"]))
    cf.exigir(datos["opcion"] in ("reutilizar", "ampliar", "extraer", "crear"))
    if datos["elegida"] is not None:
        referencia(datos["elegida"])
    for campo in ("motivo", "alternativa", "prueba_prevista", "preservar", "contraste"):
        texto_opcional(datos[campo])
    consumidores = datos["consumidores"]
    cf.exigir(isinstance(consumidores, list) and len(consumidores) <= 20)
    cf.exigir(not consumidores or datos["opcion"] == "extraer")
    for nombre in consumidores:
        cf.etiqueta(nombre)
    fichas = datos["evaluaciones"]
    cf.exigir(isinstance(fichas, dict) and len(fichas) <= 5)
    for clave, ficha in fichas.items():
        referencia(clave)
        cf.campos(ficha, ("relacion", "observado", "motivo", "prueba"))
        texto_opcional(ficha["motivo"])
        cf.exigir(ficha["relacion"] in ("ajena", "aplicable", "incompatible"))
        if ficha["relacion"] == "ajena":
            cf.exigir(ficha["observado"] is None and ficha["prueba"] is None)
        else:
            contrato(ficha["observado"], True)
            if ficha["prueba"] is not None:
                referencia(ficha["prueba"])


def sitio(item):
    return f'{item["ruta"]}:{item["linea"]}'


def preparar(datos, raices, fuentes, paquete=None):
    informe = d.buscar(datos["tarea"], fuentes)
    incompleta = bool(informe["omitidos"])
    candidatas, rutas = {}, set()
    for c in informe["resultados"]:
        rutas.add(c["ruta"])
        ficha = {k: c[k] for k in ("funcion", "definicion_ambigua", "usos_omitidos", "pruebas_omitidas")}
        for tipo in ("usos", "pruebas"):
            ficha[tipo] = [sitio(x) for x in c[tipo]]
            rutas.update(x["ruta"] for x in c[tipo])
        candidatas[sitio(c)] = ficha
        if c["definicion_ambigua"] or c["usos_omitidos"] or c["pruebas_omitidas"]:
            incompleta = True
    # Vincular todos los archivos citados. Si no hay resultados, vincular todo el alcance.
    material = [{k: datos[k] for k in BASE}, sorted(raices), informe["resultados"],
                informe["omitidos"], {ruta: fuentes[ruta] for ruta in rutas or fuentes}]
    if paquete is not None:
        d.validar_raices(raices, paquete)
        material.append({"paquete": paquete})
    huella = hashlib.sha256(json.dumps(material, sort_keys=True).encode()).hexdigest()
    return dict(wp=datos["wp"], estado="preparado", candidatas=candidatas, huella=huella,
                archivos=informe["archivos"], omitidas=informe["omitidos"],
                pendientes=["busqueda_incompleta"] if incompleta else [])


def comparar(datos, candidatas, pendientes):
    fichas = datos["evaluaciones"]
    cf.exigir(fichas.keys() <= candidatas.keys())
    cf.exigir(datos["elegida"] is None or datos["elegida"] in candidatas)
    if fichas.keys() != candidatas.keys():
        pendientes.add("faltan_evaluaciones")
    resultados = {}
    for clave, ficha in fichas.items():
        if not ficha["motivo"]:
            pendientes.add("falta_motivo_candidata")
        relacion = ficha["relacion"]
        if relacion == "ajena":
            resultados[clave] = dict(relacion=relacion)
            continue
        prueba = ficha["prueba"]
        if prueba is None:
            pendientes.add("falta_prueba_base")
        else:
            cf.exigir(prueba in candidatas[clave]["pruebas"])
        observado = ficha["observado"]
        dudas = [k for k in CRITERIOS if observado[k] is None]
        cambios = [k for k in CRITERIOS if k not in dudas and observado[k] != datos["requisitos"][k]]
        if dudas:
            pendientes.add("contrato_incompleto")
        if relacion == "incompatible" and not cambios:
            pendientes.add("descarte_incoherente")
        resultados[clave] = dict(relacion=relacion, diferencias=cambios, desconocidos=dudas)
    return resultados


def decidir(datos, resultados, pendientes):
    opcion, elegida = datos["opcion"], datos["elegida"]
    for campo in ("motivo", "alternativa", "prueba_prevista"):
        if not datos[campo]:
            pendientes.add("falta_" + campo)
    aplicables = {k: v for k, v in resultados.items() if v["relacion"] == "aplicable"}
    if opcion == "crear":
        if elegida is not None:
            pendientes.add("seleccion_invalida")
        if aplicables:
            pendientes.add("alternativa_aplicable")
        if not datos["contraste"]:
            pendientes.add("falta_contraste")
        return
    if elegida not in aplicables:
        pendientes.add("seleccion_invalida")
        return
    diferencias = aplicables[elegida]["diferencias"]
    if opcion == "reutilizar" and diferencias:
        pendientes.add("contrato_distinto")
    if opcion in ("ampliar", "extraer"):
        if not datos["preservar"]:
            pendientes.add("falta_compatibilidad")
        if any(not c["diferencias"] and not c["desconocidos"] for c in aplicables.values()):
            pendientes.add("ampliacion_innecesaria" if opcion == "ampliar" else "reutilizacion_directa")
    if opcion == "extraer":
        if len({memoria.normalizar(c) for c in datos["consumidores"]}) < 2:
            pendientes.add("faltan_consumidores")


def comprobar(datos, wp, modo, raices, fuentes=None, paquete=None):
    validar(datos, wp, modo)
    excluidas = 0
    if fuentes is None:
        fuentes, excluidas = d.recoger(raices, paquete)
    informe = preparar(datos, raices, fuentes, paquete)
    informe["entradas_excluidas"] = excluidas
    if modo == "preparar":
        return informe
    pendientes = set(informe["pendientes"])
    if datos["huella"] != informe["huella"]:
        pendientes.add("actualizar_busqueda")
        resultados = {}
    else:
        resultados = comparar(datos, informe["candidatas"], pendientes)
        decidir(datos, resultados, pendientes)
    return dict(wp=wp, estado="pendiente" if pendientes else "coherente",
                opcion=datos["opcion"], comparacion=resultados, pendientes=sorted(pendientes),
                entradas_excluidas=excluidas, archivos=informe["archivos"])


def main(args):
    try:
        cf.exigir(len(args) >= 3)
        wp, modo, *argumentos = args
        raices, paquete = d.separar_paquete(argumentos)
        datos = memoria.leer(sys.stdin.buffer, 65_536)
        salida = comprobar(datos, wp, modo, raices, paquete=paquete)
    except (ValueError, OSError, SyntaxError, RuntimeError, OverflowError, Warning):
        print("Plan, referencias o alcance inválidos. Consulta el manual 18.", file=sys.stderr)
        return 2
    print(json.dumps(salida))
    return 1 if salida["estado"] == "pendiente" else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
