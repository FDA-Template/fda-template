"""Clasificación de formato tras el dictamen independiente de WP-039."""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import unicodedata


CONTROL = "ec0f4a623cc02e24c89b00d5b59fee94c0e7f7bf1a0c28e58fcfeb40062ad6ba"
OID = r"[0-9a-f]{40}"
HUELLA = r"[0-9a-f]{64}"
DOCUMENTO = 128 * 1024
NOTA = 16 * 1024


def exigir(condicion):
    if not condicion:
        raise ValueError("control no acreditado")


def objeto_unico(pares):
    objeto = dict(pares)
    exigir(len(objeto) == len(pares))
    return objeto


def constante_invalida(_):
    raise ValueError("constante inválida")


def leer_fijado(ruta, huella):
    exigir(re.fullmatch(HUELLA, huella) and ruta.parent.resolve(strict=True) == ruta.parent)
    fd = os.open(ruta, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as archivo:
        estado = os.fstat(fd)
        exigir(stat.S_ISREG(estado.st_mode) and estado.st_nlink == 1)
        datos = archivo.read(DOCUMENTO + 1)
    exigir(len(datos) <= DOCUMENTO and hashlib.sha256(datos).hexdigest() == huella)
    return datos


def json_fijado(ruta, huella):
    return json.loads(leer_fijado(ruta, huella).decode("utf-8"), object_pairs_hook=objeto_unico,
                      parse_constant=constante_invalida)


def control_externo(fda, repo, custodia, ancla):
    ruta = fda / "scripts" / "cumplimiento.py"
    codigo = leer_fijado(ruta, CONTROL)
    # Ejecutar los mismos bytes cotejados con el __file__ de la distribución.
    # WP-039 abre, verifica y carga sus tres auxiliares por sus huellas internas.
    arranque = ("import sys\n"
                "sys.argv = sys.argv[1:]\n"
                "__file__ = sys.argv[0]\n"
                "exec(compile(sys.stdin.buffer.read(), __file__, 'exec'))\n")
    resultado = subprocess.run(
        [sys.executable, "-IBS", "-c", arranque, str(ruta), str(repo), str(custodia), ancla],
        input=codigo, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, cwd=os.sep,
        env={"PATH": os.defpath, "LC_ALL": "C"}, timeout=120, check=False,
    )
    exigir(resultado.returncode == 0 and resultado.stdout == b"CONFORME\n")


class Objetos:
    def __init__(self, repo):
        interno = repo / ".git"
        gitdir = interno if os.path.lexists(interno) else repo
        exigir(gitdir.is_dir() and not gitdir.is_symlink())
        for nombre in ("shallow", "commondir", "info/grafts",
                       "objects/info/alternates", "objects/info/http-alternates"):
            exigir(not os.path.lexists(gitdir / nombre))
        git = shutil.which("git", path=os.defpath)
        exigir(git)
        self.orden = [git, "--no-pager", "--no-replace-objects", "--literal-pathspecs",
                      "--git-dir=" + str(gitdir), "-c", "core.fsmonitor=false",
                      "-c", "core.hooksPath=" + os.devnull]
        self.entorno = {
            "PATH": os.defpath, "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_ALLOW_PROTOCOL": "", "GIT_NO_LAZY_FETCH": "1",
            "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0", "GIT_ATTR_NOSYSTEM": "1",
        }

    def leer(self, *args, limite=16 * 1024 * 1024):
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

    def cambios(self, anterior, posterior):
        datos = self.leer("diff-tree", "--no-commit-id", "--raw", "--no-abbrev", "--no-renames",
                          "--no-textconv", "--no-ext-diff", "--ignore-submodules=none",
                          "-r", "-z", anterior, posterior, "--")
        campos = datos.split(b"\0")
        exigir(campos.pop() == b"" and len(campos) % 2 == 0)
        cambios = {}
        for cabecera, ruta in zip(campos[::2], campos[1::2]):
            exigir(ruta and ruta not in cambios)
            forma = rb":([0-7]{6}) ([0-7]{6}) ([0-9a-f]{40}) ([0-9a-f]{40}) ([A-Z])"
            detalle = re.fullmatch(forma, cabecera)
            exigir(detalle)
            cambios[ruta] = detalle.groups()
        return cambios

    def texto(self, oid):
        exigir(self.leer("cat-file", "-t", oid, limite=32) == b"blob\n")
        tamano = int(self.leer("cat-file", "-s", oid, limite=32))
        if not 0 < tamano <= NOTA:
            return None
        datos = self.leer("cat-file", "blob", oid, limite=NOTA)
        exigir(len(datos) == tamano)
        try:
            texto = datos.decode("utf-8").replace("\r\n", "\n")
        except UnicodeDecodeError:
            return None
        # Los espacios Unicode se conservan literalmente durante la comparación.
        if any(c != "\n" and not c.isprintable() and unicodedata.category(c) != "Zs"
               for c in texto):
            return None
        return unicodedata.normalize("NFC", texto)


def formato_breve(git, m):
    apertura = git.cambios(m["base"], m["base_contrato"])
    contrato = m["contrato"].encode("utf-8")
    instancia = ("evidence/" + m["wp"] + "/instancia.md").encode()
    if contrato not in apertura or apertura.keys() - {contrato, instancia}:
        return False
    if any((antes, despues, clase) != (b"000000", b"100644", b"A")
           for antes, despues, _, _, clase in apertura.values()):
        return False

    modificaciones = git.cambios(m["base_contrato"], m["candidata"])
    if len(modificaciones) != 1:
        return False
    (ruta, (antes, despues, original, final, clase)), = modificaciones.items()
    if not re.fullmatch(rb"docs/notas/[A-Za-z0-9][A-Za-z0-9_.-]*\.txt", ruta):
        return False
    if (antes, despues, clase) != (b"100644", b"100644", b"M") or original == final:
        return False
    texto = git.texto(original.decode("ascii"))
    return texto is not None and texto == git.texto(final.decode("ascii"))


def clasificar(wp, oid, replica, distribucion, expediente, ancla, permiso_sha):
    exigir(re.fullmatch(r"WP-[0-9]{3}", wp) and re.fullmatch(OID, oid))
    repo, fda, custodia = (Path(arg).absolute() for arg in (replica, distribucion, expediente))
    raices = (repo, fda, custodia)
    exigir(len(set(raices)) == 3)
    for raiz in raices:
        exigir(raiz.is_dir() and raiz.resolve(strict=True) == raiz)
        exigir(all(otra not in raiz.parents for otra in raices))

    m = json_fijado(custodia / "manifiesto.json", ancla)
    p = json_fijado(custodia / "permiso.json", permiso_sha)
    exigir(type(m) is dict and m["wp"] == wp and m["candidata"] == oid)
    exigir(type(p) is dict and set(p) == {"wp", "base", "base_contrato", "rama", "via_breve"})
    exigir(type(p["via_breve"]) is bool)
    exigir(all(p[k] == m[k] for k in ("wp", "base", "base_contrato", "rama")))
    git = Objetos(repo)
    control_externo(fda, repo, custodia, ancla)
    if p["via_breve"] and formato_breve(git, m):
        return "breve", 0
    return "completa", 1


def main(args):
    try:
        exigir(len(args) == 7)
        via, codigo = clasificar(*args)
    # En Python 3.11, Path.resolve puede dar RuntimeError ante un ciclo de enlaces.
    except (ValueError, KeyError, TypeError, RuntimeError, OSError, subprocess.SubprocessError):
        via, codigo = "detenida", 2
    print(json.dumps({"via": via}, separators=(",", ":")))
    return codigo


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
