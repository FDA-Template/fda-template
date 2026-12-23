"""Informe reproducible de pasos confirmados en una réplica Git custodiada."""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


OID = r"[0-9a-f]{40}"
PASO = r"[a-z][a-z0-9_]{0,31}"
LIMITE = 128 * 1024


def exigir(condicion):
    if not condicion:
        raise ValueError("evidencia inválida")


def objeto_unico(pares):
    objeto = dict(pares)
    exigir(len(objeto) == len(pares))
    return objeto


def constante_invalida(_):
    raise ValueError("constante inválida")


def documento(datos):
    return json.loads(datos.decode("utf-8"), object_pairs_hook=objeto_unico,
                      parse_constant=constante_invalida)


class Git:
    def __init__(self, ruta):
        repo = Path(ruta).absolute()
        exigir(repo.is_dir() and repo.resolve(strict=True) == repo)
        interno = repo / ".git"
        gitdir = interno if os.path.lexists(interno) else repo
        exigir(gitdir.is_dir() and not gitdir.is_symlink())
        for nombre in ("shallow", "info/grafts", "objects/info/alternates",
                       "objects/info/http-alternates", "commondir"):
            exigir(not os.path.lexists(gitdir / nombre))
        binario = shutil.which("git", path=os.defpath)
        exigir(binario)
        self.orden = [binario, "--no-pager", "--no-replace-objects",
                      "--literal-pathspecs", "--git-dir=" + str(gitdir),
                      "-c", "core.hooksPath=" + os.devnull, "-c", "core.fsmonitor=false"]
        self.entorno = {
            "PATH": os.defpath, "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_ALLOW_PROTOCOL": "",
            "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0",
        }

    def leer(self, *args, limite=LIMITE):
        with subprocess.Popen([*self.orden, *args], env=self.entorno, cwd=os.sep,
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL) as proceso:
            try:
                datos = proceso.stdout.read(limite + 1)
                exigir(len(datos) <= limite and proceso.wait() == 0)
                return datos
            finally:
                if proceso.poll() is None:
                    proceso.kill()

    def punta(self):
        ref = self.leer("symbolic-ref", "--no-recurse", "HEAD").decode("utf-8").removesuffix("\n")
        oid = self.leer("rev-parse", "--verify", "HEAD").decode("ascii").removesuffix("\n")
        return ref, oid

    def tramo(self, inicio, fin):
        """Caminar padres reales conserva los estados que un diff final ocultaría."""
        actual = fin
        revisiones = []
        while len(revisiones) < 100:
            exigir(self.leer("cat-file", "-t", actual) == b"commit\n")
            revisiones.append(actual)
            if actual == inicio:
                return reversed(revisiones)
            fila = self.leer("rev-list", "--parents", "--max-count=1", actual).decode("ascii").split()
            exigir(len(fila) == 2 and fila[0] == actual and re.fullmatch(OID, fila[1]))
            actual = fila[1]
        raise ValueError("tramo fuera de límite")

    def entradas(self, commit, wp):
        filas = self.leer("ls-tree", "-r", "-t", "-z", "--full-tree", commit,
                          "--", "work-packages", "evidence/" + wp, limite=16 * 1024 * 1024)
        inventario = {}
        for fila in filas.split(b"\0"):
            if fila:
                metadata, nombre = fila.split(b"\t", 1)
                modo, tipo, oid = metadata.decode("ascii").split()
                exigir(nombre not in inventario and re.fullmatch(OID, oid))
                inventario[nombre] = (modo, tipo, oid)
        return inventario

    def blob(self, entrada):
        modo, tipo, oid = entrada
        exigir((modo, tipo) == ("100644", "blob") and self.leer("cat-file", "-t", oid) == b"blob\n")
        return self.leer("cat-file", "blob", oid)


def validar_contrato(datos, wp):
    texto = datos.decode("utf-8").replace("\r\n", "\n")
    exigir(texto.startswith("# " + wp + " "))
    cabecera = texto.split("\n## ", 1)[0].split("\n")
    exigir([fila for fila in cabecera if fila.startswith("estado:")] == ["estado: in_progress"])


def validar_diario(diario, wp, pasos_previos, eventos_previos):
    exigir(type(diario) is dict and set(diario) == {"wp", "pasos", "eventos"} and diario["wp"] == wp)
    pasos, eventos = diario["pasos"], diario["eventos"]
    exigir(type(pasos) is list and 1 <= len(pasos) <= 32)
    exigir(all(type(p) is str and re.fullmatch(PASO, p) for p in pasos))
    exigir(len(set(pasos)) == len(pasos))
    exigir(type(eventos) is list and len(eventos) <= 2 * len(pasos))
    if pasos_previos is None:
        exigir(not eventos)
    else:
        exigir(pasos == pasos_previos and eventos[:len(eventos_previos)] == eventos_previos)
    for i, evento in enumerate(eventos):
        paso = pasos[i // 2]
        if i % 2:
            exigir(type(evento) is dict and set(evento) == {"paso", "estado", "sha256"})
            exigir(evento["paso"] == paso and evento["estado"] == "confirmado")
            exigir(type(evento["sha256"]) is str and re.fullmatch(r"[a-f0-9]{64}", evento["sha256"]))
        else:
            exigir(evento == {"paso": paso, "estado": "iniciado"})
    return pasos, eventos


def reanudar(wp, repo, inicio, fin):
    exigir(re.fullmatch(r"WP-[0-9]{3}", wp) and re.fullmatch(OID, inicio) and re.fullmatch(OID, fin))
    git = Git(repo)
    ref, oid = git.punta()
    exigir(oid == fin and ref.startswith("refs/heads/wp/" + wp + "-"))
    nombre = ref.removeprefix("refs/heads/wp/")
    contrato = ("work-packages/" + nombre + ".md").encode()
    patron = re.compile(b"work-packages/" + wp.encode() + rb"-[^/]+\.md")
    carpeta = ("evidence/" + wp + "/").encode()
    original = pasos = None
    eventos = []
    # Un objeto Git inmutable ya comprobado puede reutilizarse en el mismo paso.
    recibos = {}
    for commit in git.tramo(inicio, fin):
        entradas = git.entradas(commit, wp)
        exigir([r for r in entradas if patron.fullmatch(r)] == [contrato])
        entrada = entradas[contrato]
        if original is None:
            validar_contrato(git.blob(entrada), wp)
            original = entrada
        exigir(entrada == original)
        diario = documento(git.blob(entradas[carpeta + b"pasos.json"]))
        pasos, eventos = validar_diario(diario, wp, pasos, eventos)
        for evento in eventos[1::2]:
            paso = evento["paso"]
            recibo = entradas[carpeta + b"recibos/" + paso.encode() + b".json"]
            if recibos.get(paso) != recibo:
                datos = git.blob(recibo)
                exigir(hashlib.sha256(datos).hexdigest() == evento["sha256"])
                exigir(documento(datos) == {"wp": wp, "paso": paso, "resultado": "confirmado"})
                recibos[paso] = recibo
    exigir(git.punta() == (ref, fin))
    if len(eventos) == 2 * len(pasos):
        return "completo", None, 0
    siguiente = pasos[len(eventos) // 2]
    if len(eventos) % 2:
        return "incierto", siguiente, 1
    return "pendiente", siguiente, 0


def main(args):
    try:
        exigir(len(args) == 4)
        estado, paso, codigo = reanudar(*args)
    except (ValueError, KeyError, TypeError, RecursionError, OSError, subprocess.SubprocessError):
        estado, paso, codigo = "invalido", None, 2
    print(json.dumps({"estado": estado, "paso": paso}, separators=(",", ":")))
    return codigo


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
