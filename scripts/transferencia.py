"""Ensayo local de una lección pública entre dos contextos. Manual 21."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import memoria_errores as memoria  # noqa: E402
from coste_fases import campos, exigir, objeto_unico  # noqa: E402


def paquete():
    """Referencia pública cerrada, independiente de cualquier texto del emisor."""
    return {
        "leccion": "ERR-001/v1",
        "procedencia": {
            "repositorio": "FDA-Template/fda-template",
            "revision": "92dc4b68eead31e560690868b61644601ea4ad59",
            "origen": "WP-022",
            "hallazgo": "H1",
        },
        "regla": "Partir de un JSON válido y repetir solo una clave con el mismo valor.",
        "control": '{"nivel":2}',
        "variante": '{"nivel":2,"nivel":2}',
    }


def origen(identificador):
    exigir(identificador == "ERR-001")
    from regresiones_auto import leer_fijado

    texto = leer_fijado("memoria/errores.json",
                        "b5a6f0cd31ac4d39a0830414db820b48b1ab04f9632e1ac704bea56199f816a3")
    leer_fijado("evidence/WP-022/ciclos.md",
                "c01572e3c562b0c4f004505f210a5282c8af59187ad166d908312e37bbbefaa9")
    leer_fijado("tests/finops/test_coste_fases.py",
                "bc594ddd354357dfc94b39ee28808ed9960890a826fc956e12ee3d3c9ab334e9")
    registro = json.loads(texto, object_pairs_hook=objeto_unico)
    casos = memoria.validar_registro(registro)
    candidatas = [c for c in casos if c["id"] == identificador]
    exigir(len(candidatas) == 1)
    caso = candidatas[0]
    salida = paquete()
    exigir(caso["estado"] == "vigente" and caso["origen"] == salida["procedencia"]["origen"])
    exigir(caso["hallazgo"] == salida["procedencia"]["hallazgo"])
    exigir(caso["prueba"] == "test_clave_wp_repetida_como_unica_diferencia")
    return salida


def referencia(datos, *extras):
    claves = ("destino", "wp", "leccion", "revision")
    campos(datos, (*claves, *extras))
    exigir(re.fullmatch(r"laboratorio-[b-z]", datos["destino"]))
    exigir(re.fullmatch(r"WP-[0-9]{3}", datos["wp"]))
    exigir(re.fullmatch(r"ERR-[0-9]{3}/v[1-9][0-9]?", datos["leccion"]))
    exigir(re.fullmatch(r"[a-f0-9]{40}", datos["revision"]))
    return tuple(datos[c] for c in claves)


def comparar_lectores(ejemplo):
    """El valor semántico debe coincidir aun cuando el lector pierda la repetición."""
    resultados = {}
    for nombre, lector in (("permisivo", dict), ("estricto", objeto_unico)):
        respuestas = {}
        for caso in ("control", "variante"):
            try:
                respuestas[caso] = json.loads(ejemplo[caso], object_pairs_hook=lector) == {"nivel": 2}
            except ValueError:
                respuestas[caso] = False
        resultados[nombre] = respuestas
    exigir(resultados["permisivo"] == {"control": True, "variante": True})
    exigir(resultados["estricto"] == {"control": True, "variante": False})
    return resultados


def destino(datos, wp):
    exigir(isinstance(datos, dict))
    ficha = {"autorizacion": None, "pr": None, **datos}
    campos(ficha, ("version", "wp", "paquete", "contexto", "autorizacion", "pr"))
    exigir(type(ficha["version"]) is int and ficha["version"] == 1 and ficha["wp"] == wp)
    ejemplo = paquete()
    exigir(ficha["paquete"] == ejemplo)
    contexto, permiso, pr = ficha["contexto"], ficha["autorizacion"], ficha["pr"]
    objetivo = referencia(contexto, "politica")
    exigir(contexto["politica"] in ("claves_unicas", "admite_repetidas"))
    coincide = contexto["leccion"] == ejemplo["leccion"]
    if permiso is not None:
        vinculo = referencia(permiso, "aprobada")
        exigir(type(permiso["aprobada"]) is bool)
        coincide = coincide and vinculo == objetivo
    if pr is not None:
        vinculo = referencia(pr, "numero", "estado")
        exigir(type(pr["numero"]) is int and 1 <= pr["numero"] <= 999999999)
        exigir(pr["estado"] in ("abierta", "cerrada"))
        coincide = coincide and vinculo == objetivo

    resultado = dict(wp=wp, simulacion=True, adoptada=False, leccion=ejemplo["leccion"])
    if not coincide:
        estado = "referencia_ajena"
    elif contexto["politica"] != "claves_unicas":
        estado = "incompatible"
    elif not permiso or not permiso["aprobada"]:
        estado = "falta_autorizacion"
    elif not pr or pr["estado"] != "abierta":
        estado = "falta_pr"
    else:
        resultado["lectores"] = comparar_lectores(ejemplo)
        estado = "ensayo_completo"
    return dict(resultado, estado=estado)


def main(args):
    try:
        exigir(len(args) in (2, 3) and re.fullmatch(r"WP-[0-9]{3}", args[0]))
        if args[1] == "origen" and len(args) == 3:
            resultado = origen(args[2])
            codigo = 0
        else:
            exigir(args[1:] == ["destino"])
            resultado = destino(memoria.leer(sys.stdin.buffer, 16384), args[0])
            codigo = 0 if resultado["estado"] == "ensayo_completo" else 1
    except (ValueError, KeyError, TypeError, RecursionError, RuntimeError, OSError):
        print("Verifique solicitud, procedencia y ejemplo del manual 21.", file=sys.stderr)
        return 2
    print(json.dumps(resultado, ensure_ascii=False))
    return codigo


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
