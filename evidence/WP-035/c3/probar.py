import json
import os
import subprocess
import sys
import tempfile
from functools import cache
from pathlib import Path


RAICES = ("paquete_demo", "src/a", "src/b")
PAQUETE = RAICES[0]


def probar(repo, lector):
    env = {
        "PATH": os.environ.get("PATH", os.defpath),
        "HOME": str(repo), "TMPDIR": str(repo), "LC_ALL": "C",
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_AUTHOR_NAME": "QA", "GIT_COMMITTER_NAME": "QA",
        "GIT_AUTHOR_EMAIL": "qa@example.invalid", "GIT_COMMITTER_EMAIL": "qa@example.invalid",
        "GIT_AUTHOR_DATE": "2001-01-01T00:00:00Z", "GIT_COMMITTER_DATE": "2001-01-01T00:00:00Z",
    }
    casos = []

    def git(*args, entrada=b""):
        p = subprocess.run(["git", *args], cwd=repo, env=env, input=entrada,
                           capture_output=True, check=True, timeout=30)
        return p.stdout.strip()

    git("init", "--template=", "-q")
    fuente = git("hash-object", "-w", "--stdin", entrada=b"def sumar(x):\n    return x + 1\n")
    dato = git("hash-object", "-w", "--stdin", entrada=b"dato\n")

    def archivo(nombre, oid=dato):
        return b"100644 blob " + oid + b"\t" + nombre + b"\0"

    def directorio(nombre, oid):
        return b"040000 tree " + oid + b"\t" + nombre + b"\0"

    def arbol(*entradas):
        return git("mktree", "-z", entrada=b"".join(entradas))

    @cache
    def commit(oid, padre=None):
        padres = () if padre is None else ("-p", padre)
        return git("commit-tree", oid, *padres, entrada=b"Prueba C3\n")

    vacio = arbol()
    inicial = commit(vacio)

    def caso(ident, anterior, actual, codigo, raices=RAICES, control=None, cotejar=False, **datos):
        base = commit(anterior, inicial)
        candidata = commit(actual, base)
        args = [sys.executable, "-IB", lector, "WP-035", base, candidata, *raices, "--paquete", PAQUETE]
        esperado = {"codigo": codigo, "stdout": "informe" if codigo == 0 else "vacio"}
        informe = None
        try:
            p = subprocess.run(args, cwd=repo, env=env, input=b"", capture_output=True, timeout=60)
            obtenido = {"codigo": p.returncode, "stdout": "vacio" if not p.stdout else "otro"}
            if p.stdout:
                try:
                    obj = json.loads(p.stdout)
                except (ValueError, RecursionError):
                    obj = None
                if isinstance(obj, dict):
                    obtenido["stdout"] = "informe"
                    informe = {k: v for k, v in obj.items() if k not in ("base", "candidata")}
            if b"Traceback (most recent call last)" in p.stderr:
                obtenido["traza"] = True
        except subprocess.TimeoutExpired:
            obtenido = {"codigo": "plazo"}
        if cotejar:
            esperado["equivalente"] = True
            obtenido["equivalente"] = control is not None and informe == control
        ok = esperado == obtenido
        casos.append(dict(id=ident, esperado=esperado, obtenido=obtenido, ok=ok, **datos))
        return informe if ok else None

    def extremos(ident, normal, variante, codigo, **opciones):
        caso(ident + "-solo-base", variante, normal, codigo, **opciones)
        caso(ident + "-solo-candidata", normal, variante, codigo, **opciones)

    py = archivo(b"modulo.py", fuente)
    simple = arbol(py)
    lote = arbol(*(archivo(f"f{i:04}.txt".encode()) for i in range(1664)))
    comunes = (py, directorio(b"datos", lote))
    con_extra = arbol(*comunes, archivo(b"extra.txt"))
    src = directorio(b"src", arbol(directorio(b"a", con_extra), directorio(b"b", con_extra)))

    def limite(*extras):
        return arbol(directorio(b"paquete_demo", arbol(*comunes, *extras)), src, archivo(b"ajeno"))

    justo = limite()
    exceso = limite(directorio(b"vacio", vacio))
    caso("f1-5000", justo, justo, 0, archivos=4997, directorios=3)
    extremos("f1-5001-vacio", justo, exceso, 2, archivos=4997, directorios=4)

    hoja = arbol(archivo(b"dato.txt"))
    r0 = arbol(py, *(directorio(f"d{i:04}".encode(), hoja) for i in range(2500)))
    paquete = directorio(b"paquete_demo", simple)
    extremos("f1-r0-5001", arbol(paquete), arbol(directorio(b"paquete_demo", r0)), 2,
             raices=(PAQUETE,), archivos=2501, directorios=2500)

    a = directorio(b"a", simple)
    b = directorio(b"b", simple)
    vecino = archivo(b"otro")
    vecino_bytes = archivo(b"otro\xff")
    interior = arbol(a, b, vecino)
    literal = directorio(b"src", interior)
    normal = arbol(paquete, literal, vecino)

    def bajo_src(*entradas):
        return arbol(paquete, directorio(b"src", arbol(*entradas)), vecino)

    control = caso("f2-control", normal, normal, 0)
    for nivel, variante in (("superior", arbol(paquete, literal, vecino_bytes)),
                            ("interior", bajo_src(a, b, vecino_bytes))):
        extremos("f2-byte-" + nivel, normal, variante, 0, control=control, cotejar=True)

    # La s larga comparte casefold con «s» y Git la ordena después del nombre literal.
    alias = directorio("ſrc".encode("utf-8"), interior)
    extremos("f2-ancestro-con-alias", normal, arbol(paquete, literal, alias, vecino), 2)
    extremos("f2-ancestro-solo-alias", normal, arbol(paquete, alias, vecino), 2)
    extremos("f2-raiz-con-alias", normal, bajo_src(a, b, vecino, directorio(b"A", simple)), 2)
    extremos("f2-raiz-ausente", normal, bajo_src(b, vecino), 0)

    destino = git("hash-object", "-w", "--stdin", entrada=b"paquete_demo")
    enlace = b"120000 blob " + destino + b"\tsrc\0"
    extremos("f2-ancestro-enlazado", normal, arbol(paquete, enlace, vecino), 2)
    return casos


def main():
    if len(sys.argv) != 1:
        return 2
    try:
        lector = (Path.cwd() / "scripts" / "duplicaciones.py").resolve(strict=True)
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as temporal:
            casos = probar(Path(temporal).resolve(), lector)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
        return 2
    print(json.dumps({"casos": casos}, ensure_ascii=True))
    return int(any(not caso["ok"] for caso in casos))


if __name__ == "__main__":
    sys.exit(main())