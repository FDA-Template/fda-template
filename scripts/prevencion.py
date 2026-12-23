"""Puerta local de presentación. Interfaz y límites en el manual 26."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile


LIMITE = 128 * 1024
REGISTRO = "b5a6f0cd31ac4d39a0830414db820b48b1ab04f9632e1ac704bea56199f816a3"
# Manifiesto SHA-256 ordenado de scripts/ y tests/ de la distribución de apertura.
HERRAMIENTAS = "fbd32c9913b746e4d9b113ddf8635eebd5d3d59266a45286b55db931324e6d4a"
METODOS = ("test_c1_gobierno_permitido_por_contrato", "test_c1_transiciones_de_permiso",
           "test_c1_ejecutable_nuevo")


def exigir(condicion):
    if not condicion:
        raise ValueError


def campos(objeto, nombres):
    exigir(isinstance(objeto, dict) and set(objeto) == set(nombres.split()))


def unico(pares):
    objeto = dict(pares)
    exigir(len(objeto) == len(pares))
    return objeto


def decodificar(bruto):
    return json.loads(bruto.decode("utf-8"), object_pairs_hook=unico, parse_constant=invalida)


def invalida(_):
    raise ValueError


def leer(ruta):
    exigir(ruta.absolute() == ruta.resolve(strict=True))
    fd = os.open(ruta, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as archivo:
        info = os.fstat(fd)
        exigir(stat.S_ISREG(info.st_mode) and info.st_nlink == 1)
        bruto = archivo.read(LIMITE + 1)
    exigir(len(bruto) <= LIMITE)
    return bruto


def documento(ruta, ancla):
    exigir(isinstance(ancla, str) and re.fullmatch("[0-9a-f]{64}", ancla))
    bruto = leer(ruta)
    exigir(hashlib.sha256(bruto).hexdigest() == ancla)
    return decodificar(bruto)


def directorio(texto):
    ruta = Path(texto).absolute()
    exigir(ruta == ruta.resolve(strict=True) and ruta.is_dir())
    return ruta


def disjuntos(uno, otro):
    return not (uno.is_relative_to(otro) or otro.is_relative_to(uno))


def verificar_distribucion(fda):
    manifiesto = hashlib.sha256()
    for nombre in ("scripts", "tests"):
        raiz = fda / nombre
        exigir(raiz.is_dir() and not raiz.is_symlink())
        for ruta in sorted(raiz.rglob("*"), key=lambda p: p.as_posix()):
            exigir(not ruta.is_symlink())
            if ruta.is_dir():
                continue
            huella = hashlib.sha256(leer(ruta)).hexdigest()
            manifiesto.update(f"{huella}  {ruta.relative_to(fda).as_posix()}\n".encode())
    exigir(manifiesto.hexdigest() == HERRAMIENTAS)
    documento(fda / "memoria/errores.json", REGISTRO)


def rutas(lista, universo):
    exigir(isinstance(lista, list) and lista and all(isinstance(p, str) for p in lista))
    conjunto = set(lista)
    exigir(len(lista) == len(conjunto) and conjunto <= universo)
    return conjunto


def cobertura(e, custodia):
    if e["recibo_sha256"] is None:
        return set()
    recibo = documento(custodia / "recibo.json", e["recibo_sha256"])
    campos(recibo, "wp oid salida_sha256 total correctas rutas")
    exigir((recibo["wp"], recibo["oid"]) == (e["wp"], e["oid"]))
    declaradas = rutas(recibo["rutas"], set(e["cambios"]))
    salida = documento(custodia / "salida.json", recibo["salida_sha256"])
    campos(salida, "wp oid casos")
    exigir((salida["wp"], salida["oid"]) == (e["wp"], e["oid"]))
    casos = salida["casos"]
    exigir(isinstance(casos, list) and 1 <= len(casos) <= 10000)
    for clave in ("correctas", "total"):
        exigir(type(recibo[clave]) is int and recibo[clave] == len(casos))
    identificadores, comprobadas = set(), set()
    for caso in casos:
        campos(caso, "id rutas resultado")
        ident = caso["id"]
        exigir(isinstance(ident, str) and ident.strip() and ident not in identificadores)
        exigir(caso["resultado"] == "ok")
        identificadores.add(ident)
        comprobadas.update(rutas(caso["rutas"], declaradas))
    exigir(comprobadas == declaradas)
    return comprobadas


def ejecutar(fda, entorno, argumentos, datos=None):
    entrada = b"" if datos is None else json.dumps(datos, ensure_ascii=False).encode("utf-8")
    return subprocess.run([sys.executable, "-IB", *argumentos], cwd=fda, env=entorno,
                          input=entrada, capture_output=True, timeout=300, check=False)


def consultar(fda, entorno, wp, tarea):
    proceso = ejecutar(fda, entorno, ["scripts/memoria_errores.py", wp],
                       dict(version=1, wp=wp, tarea=tarea))
    exigir(proceso.returncode == 0)
    respuesta = decodificar(proceso.stdout)
    campos(respuesta, "wp estado avisos omitidos")
    avisos = respuesta["avisos"]
    exigir(respuesta["wp"] == wp and isinstance(avisos, list))
    exigir(type(respuesta["omitidos"]) is int and respuesta["omitidos"] >= 0)
    exigir(respuesta["estado"] == ("revisar" if avisos else "sin_coincidencias"))
    exigir(len({aviso["id"] for aviso in avisos}) == len(avisos) <= 3)
    return avisos, respuesta["omitidos"]


def memoria(fda, entorno, e):
    _, omitidos = consultar(fda, entorno, e["wp"], e["tarea"])
    for tarea, ident, hallazgo, metodo in (
        ("rutas de gobierno", "ERR-008", "H1", METODOS[0]),
        ("permiso ejecutable", "ERR-009", "H2", METODOS[1]),
    ):
        avisos, resto = consultar(fda, entorno, e["wp"], tarea)
        exigir(len(avisos) == 1 and resto == 0)
        aviso = avisos[0]
        exigir((aviso["id"], aviso["origen"], aviso["hallazgo"]) == (ident, "WP-039", hallazgo))
        exigir(aviso["motivos"] == [tarea] and aviso["fuente"] == "evidence/WP-039/ciclos.md")
        exigir(aviso["prueba"] == "tests/cumplimiento/test_cumplimiento.py::" + metodo)
    exigir(consultar(fda, entorno, e["wp"], "calcular una media") == ([], 0))
    return omitidos == 0


def lecciones(fda, entorno):
    args = ["-m", "unittest", "discover", "-s", "tests/cumplimiento", "-p",
            "test_cumplimiento.py", "-v"]
    for metodo in METODOS:
        args.extend(["-k", metodo])
    prueba = ejecutar(fda, entorno, args)
    if prueba.returncode:
        return False
    informe = prueba.stderr.decode("utf-8")
    correctas = re.findall(r"^(test_\w+) \([^\n]+\) \.\.\. ok$", informe, re.MULTILINE)
    return (sorted(correctas) == sorted(METODOS) and
            re.search(r"^Ran 3 tests in [^\n]+\n\nOK\s*\Z", informe, re.MULTILINE) is not None)


def regresiones(fda, entorno, e, directas):
    cambios = e["cambios"]
    impacto = dict(version=1, wp=e["wp"], riesgo=e["riesgo"], cambios=cambios)
    p = ejecutar(fda, entorno, ["scripts/regresiones_auto.py", e["wp"], "ejecutar"], impacto)
    exigir(p.returncode in (0, 1))
    r = decodificar(p.stdout)
    exigir((r["wp"], r["riesgo"], r["modo"]) == (e["wp"], e["riesgo"], "ejecutar"))
    casos, huecos = r["casos"], r["sin_cobertura"]
    exigir(isinstance(casos, list) and isinstance(huecos, list))
    exigir(all(type(i) is int and 1 <= i <= len(cambios) for i in huecos))
    exigir(huecos == sorted(set(huecos)))
    exigir(len({c["id"] for c in casos}) == len(casos))
    exigir(all(c["estado"] in ("correcta", "error", "fallo", "omitida") for c in casos))
    pendientes = [c["id"] for c in casos if c["estado"] != "correcta"]
    exigir(r["pendientes"] == pendientes)
    for clave, valor in (("seleccionadas", len(casos)), ("correctas", len(casos)-len(pendientes))):
        exigir(type(r[clave]) is int and r[clave] == valor)
    incompleta = bool(huecos or pendientes or not casos)
    exigir(p.returncode == int(incompleta))
    exigir(r["estado"] == ("incompleta_o_fallida" if incompleta else "correcta"))
    if pendientes or (not casos and len(huecos) != len(cambios)):
        return False
    return all(cambios[i-1] in directas for i in huecos)


def presentar(args):
    exigir(len(args) == 5)
    wp, oid, distribucion, expediente, ancla = args
    exigir(re.fullmatch("WP-[0-9]{3}", wp) and re.fullmatch("[0-9a-f]{40}", oid))
    fda, custodia = directorio(distribucion), directorio(expediente)
    candidata = Path(__file__).resolve().parents[1]
    exigir(disjuntos(fda, custodia) and disjuntos(fda, candidata) and disjuntos(custodia, candidata))
    e = documento(custodia / "entrada.json", ancla)
    campos(e, "wp oid tarea riesgo cambios recibo_sha256")
    exigir((e["wp"], e["oid"]) == (wp, oid) and e["riesgo"] in ("alto", "medio", "bajo"))
    exigir(isinstance(e["tarea"], str) and 0 < len(e["tarea"]) <= 2000)
    cambios = e["cambios"]
    exigir(isinstance(cambios, list) and 1 <= len(cambios) <= 100)
    for ruta in cambios:
        exigir(isinstance(ruta, str) and len(ruta) <= 256)
        exigir(all(re.fullmatch("[a-zA-Z0-9_][a-zA-Z0-9_.-]*", p) for p in ruta.split("/")))
    exigir(len({p.lower() for p in cambios}) == len(cambios))
    directas = cobertura(e, custodia)
    verificar_distribucion(fda)
    with tempfile.TemporaryDirectory() as temporal:
        entorno = dict(PATH=os.defpath, HOME=temporal, TMPDIR=temporal, LC_ALL="C",
                       GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                       GIT_ALLOW_PROTOCOL="", GIT_TERMINAL_PROMPT="0")
        consultada = memoria(fda, entorno, e)
        seleccion = regresiones(fda, entorno, e, directas)
        aprobadas = lecciones(fda, entorno)
    return 0 if consultada and aprobadas and seleccion else 1


if __name__ == "__main__":
    try:
        codigo = presentar(sys.argv[1:])
    except (ValueError, KeyError, TypeError, OSError, RuntimeError, subprocess.SubprocessError):
        codigo = 2
    print(json.dumps({"estado": ("apto", "pendiente", "invalido")[codigo]}))
    sys.exit(codigo)
