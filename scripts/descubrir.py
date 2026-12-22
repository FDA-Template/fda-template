"""Descubrimiento estático de funciones Python en una copia local. Manual 17."""
import ast
import json
import keyword
import os
import re
import sys
import warnings
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coste_fases as cf  # noqa: E402
import memoria_errores as memoria  # noqa: E402


RAICES = {"app", "backend", "lib", "packages", "python", "scripts", "services", "src", "tests"}
EXCLUIR = {"vendor", "venv", "node_modules", "dist", "build", "__pycache__", "private",
           "secret", "secrets", "credentials", "credenciales", "secretos", "settings"}
MAX_ENTRADAS = 5000
MAX_ARCHIVO = 256_000
MAX_TOTAL = 4_000_000
FUNCIONES = (ast.FunctionDef, ast.AsyncFunctionDef)
MEDIA = {"media", "promedio", "mean", "fmean", "average"}
VACIAS = {"a", "de", "del", "el", "la", "las", "los", "un", "una", "para", "y", "en", "con"}


def permitido(nombre):
    return (re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_-]{0,99}", nombre)
            and nombre.lower() not in EXCLUIR)


def separar_paquete(argumentos):
    if len(argumentos) >= 2 and argumentos[-2] == "--paquete":
        return argumentos[:-2], argumentos[-1]
    return argumentos, None


def presente_literal(nombre, nombres):
    """Distinguir ausencia de una grafía ambigua o distinta en el directorio padre."""
    clave = nombre.casefold()
    presente = False
    for hijo in nombres:
        if hijo.casefold() == clave:
            cf.exigir(hijo == nombre)
            presente = True
    return presente


def validar_raices(raices, paquete=None):
    cf.exigir(1 <= len(raices) <= 8)
    if paquete is not None:
        cf.exigir(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,99}", paquete))
        # Palabras contextuales de Python 3.11, incluso al usar un intérprete posterior.
        cf.exigir(not keyword.iskeyword(paquete) and paquete not in ("_", "case", "match"))
        cf.exigir(paquete.casefold() not in RAICES | EXCLUIR and raices.count(paquete) == 1)
    vistas = []
    for ruta in raices:
        partes = ruta.split("/")
        cf.exigir((partes[0] in RAICES or ruta == paquete)
                  and len(partes) <= 12 and all(map(permitido, partes)))
        actual = ruta.casefold() + "/"
        cf.exigir(not any(actual.startswith(x) or x.startswith(actual) for x in vistas))
        vistas.append(actual)


def hijos_acotados(directorio):
    with os.scandir(directorio) as hijos:
        for numero, hijo in enumerate(hijos, 1):
            cf.exigir(numero <= MAX_ENTRADAS)
            yield directorio / hijo.name


def recoger(raices, paquete=None):
    """Recorrer solo raíces declaradas de una copia estable, sin seguir enlaces."""
    validar_raices(raices, paquete)
    pendientes = []
    for raiz in raices:
        ruta = Path()
        for parte in raiz.split("/"):
            if paquete is not None:
                cf.exigir(presente_literal(parte, (hijo.name for hijo in hijos_acotados(ruta))))
            ruta /= parte
            cf.exigir(not ruta.is_symlink() and ruta.is_dir())
        pendientes.append(ruta)
    fuentes = {}
    total = entradas = excluidos = 0
    while pendientes:
        directorio = pendientes.pop()
        hijos = directorio.iterdir() if paquete is None else hijos_acotados(directorio)
        for ruta in hijos:
            entradas += 1
            cf.exigir(entradas <= MAX_ENTRADAS and len(ruta.parts) <= 24)
            if ruta.is_symlink():
                raise ValueError
            if ruta.is_dir() and permitido(ruta.name):
                pendientes.append(ruta)
            elif ruta.suffix == ".py" and permitido(ruta.stem):
                cf.exigir(ruta.is_file() and ruta.stat().st_nlink == 1 and len(fuentes) < 400)
                with ruta.open("rb") as flujo:
                    datos = flujo.read(MAX_ARCHIVO + 1)
                total += len(datos)
                cf.exigir(len(datos) <= MAX_ARCHIVO and total <= MAX_TOTAL)
                fuentes[ruta.as_posix()] = datos.decode("utf-8-sig")
            else:
                excluidos += 1
    cf.exigir(fuentes)
    return fuentes, excluidos


def palabras(texto):
    if not re.search(r"[^\W_]", texto):
        return set()
    separado = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", texto)
    return set(memoria.normalizar(separado).split()) - VACIAS


def cuerpo(nodo):
    """No atribuir al contenedor la lógica de una función anidada."""
    pila = list(nodo.body)
    while pila:
        actual = pila.pop()
        yield actual
        if not isinstance(actual, (*FUNCIONES, ast.ClassDef, ast.Lambda)):
            pila.extend(ast.iter_child_nodes(actual))


def argumento(llamada, nombre):
    if (isinstance(llamada, ast.Call) and isinstance(llamada.func, ast.Name)
            and llamada.func.id == nombre and len(llamada.args) == 1 and not llamada.keywords
            and isinstance(llamada.args[0], ast.Name)):
        return llamada.args[0].id
    return None


def motivos(funcion, consulta):
    nombre = palabras(funcion.name)
    doc = palabras(ast.get_docstring(funcion, clean=False) or "")
    pistas = []
    if consulta & MEDIA:
        for nodo in cuerpo(funcion):
            if isinstance(nodo, ast.BinOp) and isinstance(nodo.op, ast.Div):
                serie = argumento(nodo.left, "sum")
                if serie and serie == argumento(nodo.right, "len"):
                    pistas.append("suma_y_longitud")
                    break
        if doc & MEDIA:
            pistas.append("documentacion")
        if nombre & MEDIA:
            pistas.append("nombre")
    else:
        if consulta <= nombre:
            pistas.append("nombre")
        if consulta <= doc:
            pistas.append("documentacion")
    return pistas


def modulo(ruta):
    partes = Path(ruta).with_suffix("").parts
    return ".".join(partes[:-1] if partes[-1] == "__init__" else partes)


def enlaces(arbol, ruta):
    """Resolver nombres locales e importaciones explícitas a nivel de módulo."""
    nombres = defaultdict(list)
    propio = modulo(ruta)
    paquete = list(Path(ruta).parent.parts)
    for nodo in arbol.body:
        if isinstance(nodo, FUNCIONES):
            nombres[nodo.name].append((propio, nodo.name))
        elif isinstance(nodo, ast.Import):
            for alias in nodo.names:
                base = alias.name.split(".")[0]
                # Importar dos submódulos sin alias conserva la misma raíz.
                clave = alias.asname or base
                enlace = (alias.name if alias.asname else base, "")
                if enlace not in nombres[clave]:
                    nombres[clave].append(enlace)
        elif isinstance(nodo, ast.ImportFrom):
            partes = []
            if nodo.level:
                if nodo.level > len(paquete):
                    continue
                partes = paquete[:len(paquete) - nodo.level + 1]
            if nodo.module:
                partes.append(nodo.module)
            for alias in nodo.names:
                nombres[alias.asname or alias.name].append((".".join(partes), alias.name))
    directos = set(arbol.body)
    for nodo in cuerpo(arbol):
        # Un import bajo if, try, etc. puede cambiar el destino de un alias.
        if isinstance(nodo, (ast.Import, ast.ImportFrom)) and nodo not in directos:
            for alias in nodo.names:
                clave = alias.asname or alias.name.split(".")[0]
                if isinstance(nodo, ast.Import) and not alias.asname and (clave, "") in nombres[clave]:
                    continue
                nombres[clave].append(None)
        if isinstance(nodo, ast.Name) and isinstance(nodo.ctx, (ast.Store, ast.Del)):
            nombres[nodo.id].append(None)
        if isinstance(nodo, ast.ClassDef):
            nombres[nodo.name].append(None)
    return {k: v[0] for k, v in nombres.items() if len(v) == 1 and v[0]}


def llamadas(arbol, nombres, modulos):
    """Buscar llamadas directas. Ignorar alias ocultos por parámetros o asignaciones."""
    pila = [(arbol, set())]
    while pila:
        nodo, ocultos = pila.pop()
        if isinstance(nodo, FUNCIONES):
            locales = {a.arg for a in ast.walk(nodo.args) if isinstance(a, ast.arg)}
            for n in cuerpo(nodo):
                if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
                    locales.add(n.id)
                elif isinstance(n, ast.alias):
                    locales.add(n.asname or n.name.split(".")[0])
                elif isinstance(n, (*FUNCIONES, ast.ClassDef)):
                    locales.add(n.name)
            ocultos = ocultos | locales
        if isinstance(nodo, (ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            continue
        if isinstance(nodo, ast.Call):
            raiz, atributos = nodo.func, []
            while isinstance(raiz, ast.Attribute):
                atributos.append(raiz.attr)
                raiz = raiz.value
            if isinstance(raiz, ast.Name) and raiz.id in nombres and raiz.id not in ocultos:
                base, simbolo = nombres[raiz.id]
                cadena = [base] + ([simbolo] if simbolo else []) + atributos[::-1]
                if len(cadena) >= 2:
                    destino = ".".join(cadena[:-1])
                    rutas = modulos.get(destino, ())
                    if len(rutas) == 1:
                        yield (rutas[0], cadena[-1]), nodo.lineno
        pila.extend((hijo, ocultos) for hijo in ast.iter_child_nodes(nodo))


def buscar(tarea, fuentes):
    consulta = palabras(tarea)
    cf.exigir(consulta)
    arboles, candidatos, vinculos = {}, [], {}
    modulos = defaultdict(list)
    for ruta, texto in sorted(fuentes.items()):
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            arbol = ast.parse(texto)
        arboles[ruta] = arbol
        vinculos[ruta] = enlaces(arbol, ruta)
        nombre = modulo(ruta)
        modulos[nombre].append(ruta)
        if "." in nombre:
            modulos[nombre.split(".")[-1]].append(ruta)
        for nodo in arbol.body:
            if isinstance(nodo, FUNCIONES) and not nodo.name.startswith("test_"):
                pistas = motivos(nodo, consulta)
                if pistas:
                    candidatos.append(dict(ruta=ruta, linea=nodo.lineno, funcion=nodo.name,
                                           motivos=pistas))

    def prioridad(c):
        return ("suma_y_longitud" not in c["motivos"], "documentacion" not in c["motivos"],
                "nombre" not in c["motivos"], c["ruta"], c["linea"])

    elegidos = sorted(candidatos, key=prioridad)[:5]
    referencias = defaultdict(set)
    for ruta, arbol in arboles.items():
        nombres = vinculos[ruta]
        archivo = Path(ruta)
        prueba = (archivo.name.startswith("test_") or archivo.name.endswith("_test.py")
                  or "pruebas" in archivo.parts)
        tipo = "pruebas" if prueba else "usos"
        for (destino, funcion), linea in llamadas(arbol, nombres, modulos):
            referencias[destino, funcion, tipo].add((ruta, linea))
    for c in elegidos:
        ruta, funcion = c["ruta"], c["funcion"]
        ambigua = vinculos[ruta].get(funcion) != (modulo(ruta), funcion)
        c["definicion_ambigua"] = ambigua
        for tipo, recuento in (("usos", "usos_omitidos"), ("pruebas", "pruebas_omitidas")):
            sitios = [] if ambigua else sorted(referencias[ruta, funcion, tipo])
            c[tipo] = [dict(ruta=r, linea=n) for r, n in sitios[:10]]
            c[recuento] = max(0, len(sitios) - 10)
    return dict(estado="revisar" if elegidos else "sin_coincidencias", archivos=len(fuentes),
                resultados=elegidos, omitidos=len(candidatos) - len(elegidos))


def main(args):
    try:
        cf.exigir(len(args) >= 2 and re.fullmatch(r"WP-[0-9]{3}", args[0]))
        datos = memoria.leer(sys.stdin.buffer, 16_384)
        cf.campos(datos, ("version", "wp", "tarea"))
        cf.exigir(type(datos["version"]) is int and datos["version"] == 1 and datos["wp"] == args[0])
        memoria.validar_texto(datos["tarea"], 2000)
        raices, paquete = separar_paquete(args[1:])
        fuentes, excluidos = recoger(raices, paquete)
        salida = buscar(datos["tarea"], fuentes)
        salida.update(wp=args[0], raices=raices, entradas_excluidas=excluidos)
    except (ValueError, OSError, SyntaxError, RuntimeError, OverflowError, Warning):
        print("Consulta, alcance o código Python inválido. Consulta el manual 17.", file=sys.stderr)
        return 2
    print(json.dumps(salida))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
