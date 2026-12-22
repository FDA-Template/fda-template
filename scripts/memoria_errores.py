"""Consulta local de lecciones de la FDA. Uso y límites en el manual 16."""
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coste_fases as cf  # noqa: E402


RAIZ = Path(__file__).resolve().parents[1]
# Solo rutas fijadas por código revisado. Las fichas nunca eligen un archivo libre.
ORIGENES = {
    "WP-022": "tests/finops/test_coste_fases.py",
    "WP-023": "tests/diagnostico/test_diagnostico.py",
    "WP-024": "tests/finops/test_captura_uso.py",
    "WP-025": "tests/regresiones/test_regresiones.py",
    "WP-027": "tests/aprendizaje/test_aprendizaje.py",
    "WP-039": "tests/cumplimiento/test_cumplimiento.py",
}
RIESGOS = ("alto", "medio", "bajo")
LIMITE = 3


def leer(flujo, maximo):
    datos = flujo.read(maximo + 1)
    cf.exigir(len(datos) <= maximo)
    return json.loads(datos.decode("utf-8"), object_pairs_hook=cf.objeto_unico)


def local(ruta):
    archivo = RAIZ / ruta
    cf.exigir(archivo.resolve() == archivo and archivo.is_file())
    return archivo


def cargar():
    with local("memoria/errores.json").open("rb") as flujo:
        return leer(flujo, 200_000)


def validar_texto(texto, limite):
    cf.exigir(isinstance(texto, str) and texto.strip() and len(texto) <= limite)
    cf.exigir(all(c.isprintable() or c in "\n\r\t" for c in texto))


def normalizar(texto):
    # Conservar la ñ. Tratar guiones y puntuación como límites de palabra.
    plano = unicodedata.normalize("NFC", texto.casefold()).translate(
        str.maketrans("áéíóúü", "aeiouu"))
    palabras = re.findall(r"[^\W_]+", plano)
    cf.exigir(palabras)
    return " ".join(palabras)


def validar_registro(base):
    cf.campos(base, ("version", "errores"))
    cf.exigir(type(base["version"]) is int and base["version"] == 1)
    casos = base["errores"]
    cf.exigir(isinstance(casos, list) and 1 <= len(casos) <= 250)
    ids, hallazgos, fuentes = set(), set(), {}
    for caso in casos:
        cf.campos(caso, ("id", "origen", "hallazgo", "estado", "riesgo", "senales",
                         "error", "causa", "prevencion", "prueba"))
        for campo in caso.keys() - {"senales"}:
            validar_texto(caso[campo], 500)
        ident, wp, h = caso["id"], caso["origen"], caso["hallazgo"]
        cf.exigir(re.fullmatch(r"ERR-[0-9]{3}", ident) and ident not in ids)
        cf.exigir(wp in ORIGENES and re.fullmatch(r"H[1-9][0-9]?", h))
        cf.exigir((wp, h) not in hallazgos)
        ids.add(ident)
        hallazgos.add((wp, h))
        cf.exigir(caso["estado"] in ("vigente", "retirado") and caso["riesgo"] in RIESGOS)
        senales = caso["senales"]
        cf.exigir(isinstance(senales, list) and 1 <= len(senales) <= 16)
        for frase in senales:
            validar_texto(frase, 100)
        cf.exigir(len(set(map(normalizar, senales))) == len(senales))
        if wp not in fuentes:
            informe = local(f"evidence/{wp}/ciclos.md").read_text(encoding="utf-8")
            pruebas = local(ORIGENES[wp]).read_text(encoding="utf-8")
            fuentes[wp] = (set(re.findall(r"\bH[0-9]+\b", informe)),
                           set(re.findall(r"^\s*def (test_\w+)\(", pruebas, re.MULTILINE)))
        hallazgos_wp, metodos = fuentes[wp]
        cf.exigir(h in hallazgos_wp and caso["prueba"] in metodos)
    return casos


def consultar(datos, wp, base):
    cf.campos(datos, ("version", "wp", "tarea"))
    cf.exigir(type(datos["version"]) is int and datos["version"] == 1)
    cf.exigir(re.fullmatch(r"WP-[0-9]{3}", wp) and datos["wp"] == wp)
    validar_texto(datos["tarea"], 2000)
    tarea = " " + normalizar(datos["tarea"]) + " "
    avisos = []
    for caso in validar_registro(base):
        if caso["estado"] != "vigente":
            continue
        motivos = [s for s in caso["senales"] if " " + normalizar(s) + " " in tarea]
        if motivos:
            origen = caso["origen"]
            aviso = {k: v for k, v in caso.items() if k not in ("senales", "estado")}
            aviso.update(motivos=motivos, fuente=f"evidence/{origen}/ciclos.md",
                         prueba=f'{ORIGENES[origen]}::{caso["prueba"]}')
            avisos.append(aviso)
    avisos.sort(key=lambda a: (-len(a["motivos"]), RIESGOS.index(a["riesgo"]), a["id"]))
    return dict(wp=wp, estado="revisar" if avisos else "sin_coincidencias",
                avisos=avisos[:LIMITE], omitidos=max(0, len(avisos) - LIMITE))


def main(args):
    try:
        cf.exigir(len(args) == 1)
        salida = consultar(leer(sys.stdin.buffer, 16_384), args[0], cargar())
    except (OSError, ValueError, RecursionError, RuntimeError):
        print("Consulta, memoria o referencia inválida. Consulta el manual 16.", file=sys.stderr)
        return 2
    print(json.dumps(salida))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
