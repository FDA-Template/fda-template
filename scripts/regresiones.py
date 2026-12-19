"""Selecciona y ejecuta regresiones de una copia de confianza. Manual 13."""
import argparse
import ast
import contextlib
import importlib.util
import io
import json
import re
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
import casos_interfaz as ui  # noqa: E402

# Las rutas y clases ejecutables se fijan en código, nunca en la entrada.
SUITES = {
    "costes": ("finops/test_coste_fases.py", "CosteFases", "COS", "WP-022"),
    "diagnostico": ("diagnostico/test_diagnostico.py", "Diagnostico", "DIA", "WP-023"),
    "consumo": ("finops/test_captura_uso.py", "Captura", "USO", "WP-024"),
}
AREAS = (*SUITES, "interfaz")


def exigir(condicion):
    if not condicion:
        raise ValueError


def objeto(pares):
    resultado = dict(pares)
    exigir(len(resultado) == len(pares))
    return resultado


def archivo(ruta):
    path = RAIZ / "tests" / ruta
    exigir(path.resolve() == path and path.is_file())
    return path


def metodos(area, suites=SUITES):
    ruta, clase, _, _ = suites[area]
    arbol = ast.parse(archivo(ruta).read_text(encoding="utf-8"))
    clases = [n for n in arbol.body if isinstance(n, ast.ClassDef) and n.name == clase]
    exigir(len(clases) == 1)
    nombres = [n.name for n in clases[0].body
               if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test_")]
    exigir(nombres and len(nombres) == len(set(nombres)))
    return set(nombres)


def validar_catalogo(lista):
    """Contrasta las referencias sin importar ni ejecutar módulos de pruebas."""
    exigir(isinstance(lista, list))
    ids = set()
    registrados = {area: set() for area in SUITES}
    basicos = set()
    for caso in lista:
        exigir(isinstance(caso, dict) and set(caso) == {"id", "area", "prueba", "fuente", "esencial"})
        area, clave, metodo = caso["area"], caso["id"], caso["prueba"]
        exigir(isinstance(area, str) and area in SUITES)
        _, _, prefijo, wp = SUITES[area]
        exigir(isinstance(clave, str) and re.fullmatch(prefijo + r"-[0-9]{2,3}", clave))
        exigir(isinstance(metodo, str) and clave not in ids and metodo not in registrados[area])
        exigir(type(caso["esencial"]) is bool)
        exigir(caso["fuente"] in (wp, wp + "/C1", wp + "/C2"))
        exigir(caso["fuente"] == wp or caso["esencial"])
        ids.add(clave)
        registrados[area].add(metodo)
        if caso["esencial"]:
            basicos.add(area)
    exigir(basicos == SUITES.keys())
    for area in SUITES:
        exigir(registrados[area] == metodos(area))


def seleccionar(areas, riesgo):
    exigir(len(areas) == len(set(areas)))
    elegidas = set(AREAS) if areas == ["todas"] else set(areas)
    exigir(elegidas and elegidas <= set(AREAS))
    if riesgo == "alto" and elegidas.intersection(SUITES):
        elegidas.update(SUITES)
    seleccion = []
    if elegidas.intersection(SUITES):
        contenido = archivo("regresiones/catalogo.json").read_text(encoding="utf-8")
        catalogo = json.loads(contenido, object_pairs_hook=objeto)
        validar_catalogo(catalogo)
        seleccion.extend(c for c in catalogo if c["area"] in elegidas
                         and (riesgo != "bajo" or c["esencial"]))
    if "interfaz" in elegidas:
        seleccion.extend(ui.plan())
    exigir(seleccion)
    return [area for area in AREAS if area in elegidas], seleccion


def cargar_clase(area, suites=SUITES):
    ruta, nombre, _, _ = suites[area]
    spec = importlib.util.spec_from_file_location("fda_" + area, archivo(ruta))
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    clase = getattr(modulo, nombre)
    exigir(issubclass(clase, unittest.TestCase))
    return clase


def ejecutar_prueba(prueba):
    resultado = unittest.TestResult()
    unittest.TestSuite([prueba]).run(resultado)
    if resultado.errors:
        return "error"
    if resultado.failures or resultado.unexpectedSuccesses:
        return "fallo"
    if resultado.testsRun != 1 or resultado.skipped or resultado.expectedFailures:
        return "omitida"
    return "correcta"


def ejecutar(casos, trazas, suites=SUITES):
    clases = {}
    for caso in casos:
        area = caso["area"]
        if area == "interfaz":
            resultado = ui.comprobar(caso, trazas)
            caso.pop("pasos")
            caso.pop("preparacion")
            caso.update(resultado)
            continue
        # Los detalles de unittest pueden contener datos de entrada. Publicar solo estados.
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                if area not in clases:
                    clases[area] = cargar_clase(area, suites)
                prueba = clases[area](caso["prueba"])
                caso["estado"] = ejecutar_prueba(prueba)
        except Exception:
            caso["estado"] = "error"


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "Argumentos inválidos. Consulte --help.\n")


def argumentos():
    parser = Parser(allow_abbrev=False, description="Biblioteca de regresiones de la FDA")
    parser.add_argument("wp")
    parser.add_argument("modo", choices=("plan", "ejecutar"))
    parser.add_argument("--areas", nargs="+", required=True, choices=(*AREAS, "todas"))
    parser.add_argument("--riesgo", choices=("bajo", "medio", "alto"), required=True)
    parser.add_argument("--origen", choices=("ensayo", "observada"))
    parser.add_argument("--revision", help="SHA de la versión de interfaz observada")
    opciones = [s.partition("=")[0] for s in sys.argv[1:] if s.startswith("--")]
    exigir(len(opciones) == len(set(opciones)))
    args = parser.parse_args()
    exigir(re.fullmatch(r"WP-[0-9]{3}", args.wp))
    return args


def informe(args):
    areas, casos = seleccionar(args.areas, args.riesgo)
    trazas = {}
    if args.modo == "ejecutar" and "interfaz" in areas:
        exigir(args.origen is not None)
        bruto = sys.stdin.buffer.read(65537)
        exigir(len(bruto) <= 65536)
        datos = json.loads(bruto.decode("utf-8"), object_pairs_hook=objeto)
        trazas = ui.validar(datos, args.wp, args.origen, args.revision)
    else:
        exigir(args.origen is None and args.revision is None)

    estado = "plan"
    for caso in casos:
        caso["estado"] = "prevista"
    if args.modo == "ejecutar":
        exigir(Path.cwd().resolve() == RAIZ)
        ejecutar(casos, trazas)
        estado = "ensayo_correcto" if args.origen == "ensayo" else "correcta"
        if any(c["estado"] != "correcta" for c in casos):
            estado = "incompleta_o_fallida"
    resumen = {"seleccionadas": len(casos)}
    for tipo in ("prevista", "correcta", "omitida", "fallo", "error"):
        resumen[tipo + "s" if tipo != "error" else "errores"] = sum(c["estado"] == tipo for c in casos)
    return dict(wp=args.wp, modo=args.modo, riesgo=args.riesgo, areas=areas,
                origen=args.origen, revision=args.revision, estado=estado,
                resumen=resumen, casos=casos)


def main():
    try:
        resultado = informe(argumentos())
    except (ValueError, KeyError, TypeError, RecursionError, OSError, SyntaxError):
        print("Verifique opciones, catálogo, raíz del repositorio y observaciones.", file=sys.stderr)
        return 2
    print(json.dumps(resultado, ensure_ascii=False))
    return 1 if resultado["estado"] == "incompleta_o_fallida" else 0


if __name__ == "__main__":
    sys.exit(main())
