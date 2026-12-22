"""Avisos de duplicación de funciones Python entre dos commits. Manual 19."""
import ast
import json
import re
import subprocess
import sys
import warnings
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import descubrir as d  # noqa: E402
from diagnostico import SHA, WP, exigir, git  # noqa: E402


LIMITE = 20


def fuentes(revision, raices, paquete=None):
    """Solo blobs de rutas autorizadas. Validar el inventario antes de abrirlos."""
    d.validar_raices(raices, paquete)
    filas = git("ls-tree", "-r", "-l", "-z", "--full-tree", revision, "--", *raices)
    exigir(not filas or filas.endswith("\0"))
    entradas = filas.split("\0")[:-1]
    exigir(len(entradas) <= 5000)
    seleccion, vistas = {}, set()
    total = 0
    for fila in entradas:
        meta, ruta = fila.split("\t", 1)
        modo, clase, oid, tam = meta.split()
        exigir(modo in ("100644", "100755") and clase == "blob" and re.fullmatch(SHA, oid))
        exigir(ruta not in vistas and any(ruta.startswith(r + "/") for r in raices))
        vistas.add(ruta)
        partes = ruta.split("/")
        exigir(len(partes) <= 24 and not set(partes) & {"", ".", ".."})
        if not ruta.endswith(".py") or not all(d.permitido(n) for n in partes[:-1] + [partes[-1][:-3]]):
            continue
        exigir(tam.isascii() and tam.isdigit())
        total += int(tam)
        exigir(int(tam) <= d.MAX_ARCHIVO and total <= d.MAX_TOTAL and len(seleccion) < 400)
        seleccion[ruta] = oid, int(tam)
    directorios = {}
    for raiz in raices:
        partes = raiz.split("/")
        if paquete is None:
            # El inventario ya comprueba la raíz. Verificar sus ancestros por ruta exacta.
            for i in range(1, len(partes)):
                padre = "/".join(partes[:i])
                fila = git("ls-tree", "-z", "--full-tree", revision, "--", padre)
                if not fila:
                    break
                meta, nombre = fila.split("\t", 1)
                modo, clase, oid = meta.split()
                exigir(nombre == padre + "\0" and modo == "040000" and clase == "tree"
                       and re.fullmatch(SHA, oid))
            continue
        # Con permiso, comprobar también la grafía de cada componente y de la raíz.
        arbol = revision
        for parte in partes:
            if arbol not in directorios:
                listado = git("ls-tree", "-z", "--full-tree", arbol)
                exigir(not listado or listado.endswith("\0"))
                hijos = {}
                for fila in listado.split("\0")[:-1]:
                    meta, nombre = fila.split("\t", 1)
                    hijos[nombre] = meta
                directorios[arbol] = hijos
            hijos = directorios[arbol]
            if not d.presente_literal(parte, hijos):
                break
            modo, clase, arbol = hijos[parte].split()
            exigir(modo == "040000" and clase == "tree" and re.fullmatch(SHA, arbol))
    archivos = {}
    for ruta, (oid, tam) in seleccion.items():
        texto = git("cat-file", "blob", oid)
        exigir(len(texto.encode("utf-8")) == tam)
        archivos[ruta] = texto.removeprefix("\ufeff")
    return archivos, len(entradas) - len(archivos)


def normalizar(funcion):
    """Renombrar solo identificadores ligados a este ámbito, nunca globales o atributos."""
    funcion.name = "$funcion"
    nodos = [n for s in funcion.body for n in ast.walk(s)]
    complejos = (*d.FUNCIONES, ast.Lambda, ast.ClassDef, ast.Global, ast.Nonlocal, ast.Import,
                 ast.ImportFrom, ast.ExceptHandler, ast.comprehension, ast.Match)
    if any(isinstance(n, complejos) for n in nodos):
        return
    args = funcion.args
    parametros = [*args.posonlyargs, *args.args, args.vararg, *args.kwonlyargs, args.kwarg]
    nombres = {}
    for parametro in parametros:
        if parametro is not None:
            nombre = f"$p{len(nombres)}"
            nombres[parametro.arg] = nombre
            parametro.arg = nombre
    for nodo in nodos:
        if isinstance(nodo, ast.Name) and isinstance(nodo.ctx, ast.Store):
            nombres.setdefault(nodo.id, f"$v{len(nombres)}")
    for nodo in nodos:
        if isinstance(nodo, ast.Name) and nodo.id in nombres:
            nodo.id = nombres[nodo.id]


def firmas(funcion):
    """Tres niveles sobre el mismo árbol, sin evaluar nombres ni expresiones."""
    cuerpo = funcion.body
    if ast.get_docstring(funcion, clean=False) is not None:
        cuerpo.pop(0)
    if not cuerpo:
        return None
    if len(cuerpo) == 1 and isinstance(cuerpo[0], (ast.Return, ast.Expr, ast.Pass)):
        # Evitar stubs, accesos triviales y envoltorios que solo delegan.
        if not any(isinstance(n, (ast.BinOp, ast.BoolOp, ast.Compare, ast.IfExp))
                   for n in ast.walk(cuerpo[0])):
            return None
    exacta = ast.dump(funcion)
    normalizar(funcion)
    renombrada = ast.dump(funcion)
    for nodo in d.cuerpo(funcion):
        if isinstance(nodo, ast.Compare) and len(nodo.ops) == 1 and isinstance(nodo.ops[0], ast.Eq):
            izq, der = nodo.left, nodo.comparators[0]
            a, b = d.argumento(izq, "len"), d.argumento(der, "len")
            if a and b and a > b:
                nodo.left, nodo.comparators[0] = der, izq
    return exacta, renombrada, ast.dump(funcion)


def inventario(archivos):
    grupos = defaultdict(list)
    excluidas = 0
    for ruta, codigo in sorted(archivos.items()):
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            arbol = ast.parse(codigo)
            # Validar también las reglas de ámbito. Descartar el código sin ejecutarlo.
            compile(arbol, "<fuente>", "exec", dont_inherit=True)
        definiciones = [("", n) for n in arbol.body if isinstance(n, d.FUNCIONES)]
        for clase in arbol.body:
            if isinstance(clase, ast.ClassDef):
                definiciones.extend((clase.name + ".", n) for n in clase.body if isinstance(n, d.FUNCIONES))
        for prefijo, nodo in definiciones:
            sitio = dict(ruta=ruta, linea=nodo.lineno, funcion=prefijo + nodo.name)
            claves = firmas(nodo)
            if claves is None:
                excluidas += 1
            else:
                exacta, renombrada, grupo = claves
                grupos[grupo].append((sitio, exacta, renombrada))
    return grupos, excluidas


def separar(antes, ahora):
    """Reservar primero ubicaciones conservadas, luego traslados y renombrados."""
    usados = set()
    pendientes = antes
    for clave in (lambda x: (x[0]["ruta"], x[0]["funcion"]), lambda x: x[1], lambda x: x[2]):
        disponibles = defaultdict(list)
        for i in reversed(range(len(ahora))):
            if i not in usados:
                disponibles[clave(ahora[i])].append(i)
        resto = []
        for previa in pendientes:
            candidatos = disponibles[clave(previa)]
            if candidatos:
                usados.add(candidatos.pop())
            else:
                resto.append(previa)
        pendientes = resto
    libres = [i for i in range(len(ahora)) if i not in usados]
    usados.update(libres[:len(pendientes)])
    if not antes:
        usados.add(0)
    return ([x for i, x in enumerate(ahora) if i in usados],
            [x for i, x in enumerate(ahora) if i not in usados])


def comparar(base, candidata):
    previos, fuera_base = inventario(base)
    actuales, fuera_actual = inventario(candidata)
    avisos = []
    for grupo, ahora in actuales.items():
        antes = previos.get(grupo, [])
        if len(ahora) <= max(1, len(antes)):
            continue
        originales, nuevas = separar(antes, ahora)
        exactas, variantes = {}, {}
        for sitio, exacta, variante in originales:
            exactas.setdefault(exacta, sitio)
            variantes.setdefault(variante, sitio)
        for sitio, exacta, variante in nuevas:
            if exacta in exactas:
                tipo, original = "exacta", exactas[exacta]
            elif variante in variantes:
                tipo, original = "renombrada", variantes[variante]
            else:
                tipo, original = "igualdad_invertida", originales[0][0]
            avisos.append(dict(tipo=tipo, original=original, nueva=sitio,
                               antes=len(antes), ahora=len(ahora)))
            exactas.setdefault(exacta, sitio)
            variantes.setdefault(variante, sitio)
    avisos.sort(key=lambda x: (x["nueva"]["ruta"], x["nueva"]["linea"]))
    return dict(estado="revisar" if avisos else "sin_avisos", avisos=avisos[:LIMITE],
                omitidos=max(0, len(avisos) - LIMITE), archivos_base=len(base),
                archivos_candidata=len(candidata), funciones_base=sum(map(len, previos.values())),
                funciones_candidata=sum(map(len, actuales.values())),
                triviales_base=fuera_base, triviales_candidata=fuera_actual)


def verificar(args):
    exigir(len(args) >= 4)
    wp, base, candidata, *argumentos = args
    exigir(re.fullmatch(WP, wp) and re.fullmatch(SHA, base))
    raices, paquete = d.separar_paquete(argumentos)
    d.validar_raices(raices, paquete)
    if candidata == "HEAD":
        candidata = git("rev-parse", "--verify", "HEAD").strip()
    exigir(re.fullmatch(SHA, candidata))
    exigir(git("cat-file", "-t", base).strip() == git("cat-file", "-t", candidata).strip() == "commit")
    git("merge-base", "--is-ancestor", base, candidata)
    anterior, fuera_base = fuentes(base, raices, paquete)
    actual, fuera_actual = fuentes(candidata, raices, paquete)
    for raiz in raices:
        exigir(any(r.startswith(raiz + "/") for r in anterior.keys() | actual.keys()))
    informe = comparar(anterior, actual)
    informe.update(wp=wp, base=base, candidata=candidata, raices=sorted(raices),
                   entradas_excluidas_base=fuera_base, entradas_excluidas_candidata=fuera_actual)
    return informe


def main(args):
    try:
        salida = verificar(args)
    except (ValueError, OSError, SyntaxError, RuntimeError, OverflowError, Warning, subprocess.SubprocessError):
        print("Revisiones, alcance o fuentes no válidos. Consulta el manual 19.", file=sys.stderr)
        return 2
    print(json.dumps(salida))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
