"""Contrasta una candidata Git local con el expediente fijado por coordinación."""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import types


FABRICA = "FDA-Template/fda-template"
PERFIL = {
    "revision": "998770f3a3554d9e9869c898d2e78cba9c2bc6d7",
    "verificador": "scripts/ciclo_supervisado.py",
    "sha256": "686719cb3b6e40c11005cf6673e234d30d67fb21e65f6d28a5c5d5223f18bd34",
    "roles": {"plan": "gpt-6.2-astra", "autor": "gpt-6.2-astra",
              "qa": "gpt-6.2-astra", "revision": "gpt-6.3-astra", "coordinacion": "Codex"},
    "contextos_separados": True, "revision_solo_lectura": True, "seguridad": True,
    "correcciones": 2, "producto_autorizado": False, "publicacion": False,
    "autofusion": False, "entrada": "docs/PROCESO-FDA.md",
}
AUXILIARES = {
    "ciclo_supervisado": PERFIL["sha256"],
    "scope_rules": "a17ff7c1915861a737dd8b5b1dad45972f436c1b449fb8f77d5c32374f18526d",
    "check_scope": "3eac49b8182e489ef3c0aed4c9a9c3790ecfa80a59768b06b70f8ad50addb5ed",
}
CAMPOS_MANIFIESTO = {
    "version", "proyecto", "wp", "rama", "base", "base_contrato", "candidata",
    "contrato", "contrato_sha256", "perfil_sha256", "lock_sha256", "qa_sha256",
    "revision_sha256", "pruebas_sha256", "contexto_plan", "contexto_autor",
}
PROTEGIDOS = (
    "work-packages/ACTIVE", "fda.lock.json", ".github", ".claude", ".codex",
    ".agents", "CODEOWNERS", "docs/CODEOWNERS", "CLAUDE.md", "AGENTS.md",
    ".githooks", "docs/PROCESO-FDA.md", "specs/adr", "specs/decisions",
    "work-packages/_TEMPLATE.md",
)
REGULAR = {"100644", "100755"}
ARBOL_VACIO = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
LIMITE = 128 * 1024
LIMITE_GIT = 16 * 1024 * 1024


def exigir(condicion):
    if not condicion:
        raise ValueError("expediente inválido")


def huella(datos):
    return hashlib.sha256(datos).hexdigest()


def cargar_auxiliares(scripts):
    """Carga los mismos bytes que se han cotejado, sin consultar cachés de Python."""
    modulos = {}
    for nombre, esperada in AUXILIARES.items():
        ruta = scripts / (nombre + ".py")
        fd = os.open(ruta, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        with os.fdopen(fd, "rb") as archivo:
            estado = os.fstat(fd)
            exigir(stat.S_ISREG(estado.st_mode) and estado.st_nlink == 1)
            datos = archivo.read(LIMITE + 1)
        exigir(len(datos) <= LIMITE and huella(datos) == esperada)
        modulo = types.ModuleType(nombre)
        modulo.__file__ = str(ruta)
        sys.modules[nombre] = modulo
        exec(compile(datos, str(ruta), "exec"), modulo.__dict__)
        modulos[nombre] = modulo
    return modulos


def decodificar(datos, lector):
    return json.loads(datos.decode("utf-8"), object_pairs_hook=lector.objeto_unico,
                      parse_constant=lector.constante_invalida)


def verificar_perfil(perfil):
    # La representación JSON distingue true, 1 y 1.0 incluso en objetos anidados.
    exigir(json.dumps(perfil, sort_keys=True, allow_nan=False)
           == json.dumps(PERFIL, sort_keys=True))


def expediente(custodia, ancla, lector):
    def leer(nombre):
        return lector.leer_archivo(str(custodia / nombre))[0]

    exigir(lector.coincide(lector.HUELLA, ancla))
    raw = leer("manifiesto.json")
    exigir(huella(raw) == ancla)
    m = decodificar(raw, lector)
    lector.campos(m, CAMPOS_MANIFIESTO)
    exigir(type(m["version"]) is int and m["version"] == 1)
    exigir(lector.coincide(lector.WP, m["wp"]))
    exigir(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*/[a-zA-Z0-9][a-zA-Z0-9_.-]*", m["proyecto"]))
    exigir(re.fullmatch(r"wp/" + m["wp"] + r"-[a-zA-Z0-9][a-zA-Z0-9._-]*", m["rama"]))
    for clave in ("base", "base_contrato", "candidata"):
        exigir(re.fullmatch(r"[0-9a-f]{40}", m[clave]))
    for clave in ("contrato", "perfil", "pruebas", "qa", "revision"):
        exigir(lector.coincide(lector.HUELLA, m[clave + "_sha256"]))
    exigir(lector.coincide(lector.HUELLA, m["lock_sha256"])
           or (m["lock_sha256"] is None and m["proyecto"] == FABRICA))

    recibos = {}
    for nombre in ("perfil.json", "pruebas.txt", "qa.json", "revision.json"):
        clave = nombre.split(".")[0]
        datos = leer(nombre)
        exigir(datos and huella(datos) == m[clave + "_sha256"])
        if nombre.endswith(".json"):
            recibos[clave] = decodificar(datos, lector)
    verificar_perfil(recibos["perfil"])

    comunes = {"wp", "candidata", "rol", "modelo", "contexto", "resultado"}
    qa, revision = recibos["qa"], recibos["revision"]
    lector.campos(qa, comunes | {"pruebas_sha256", "total", "correctas"})
    lector.campos(revision, comunes | {"qa_sha256", "seguridad", "solo_lectura"})
    exigir(qa["pruebas_sha256"] == m["pruebas_sha256"] and revision["qa_sha256"] == m["qa_sha256"])
    exigir(type(qa["total"]) is int and type(qa["correctas"]) is int)
    exigir(1 <= qa["total"] == qa["correctas"] <= 10000)
    exigir(revision["seguridad"] is True and revision["solo_lectura"] is True)
    contextos = [m["contexto_plan"], m["contexto_autor"]]
    for rol in ("qa", "revision"):
        r = recibos[rol]
        exigir(r["wp"] == m["wp"] and r["candidata"] == m["candidata"])
        exigir(r["rol"] == rol and r["modelo"] == PERFIL["roles"][rol] and r["resultado"] == "conforme")
        contextos.append(r["contexto"])
    exigir(all(re.fullmatch(r"[!-~]{1,160}", c) for c in contextos) and len(set(contextos)) == 4)
    return m


class ObjetosGit:
    def __init__(self, repo):
        # Exigir una copia independiente. Nunca descubrir el repo padre por accidente.
        interno = repo / ".git"
        self.gitdir = interno if os.path.lexists(interno) else repo
        exigir(self.gitdir.is_dir() and not self.gitdir.is_symlink())
        for nombre in ("info/grafts", "objects/info/alternates", "objects/info/http-alternates", "commondir"):
            exigir(not os.path.lexists(self.gitdir / nombre))
        self.binario = shutil.which("git", path=os.defpath)
        exigir(self.binario)
        self.entorno = {
            "PATH": os.defpath, "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_ALLOW_PROTOCOL": "",
            "GIT_NO_LAZY_FETCH": "1", "GIT_NO_REPLACE_OBJECTS": "1",
            "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0",
            "GIT_LITERAL_PATHSPECS": "1", "GIT_ATTR_NOSYSTEM": "1",
        }

    def leer(self, *args, limite=LIMITE_GIT):
        orden = [self.binario, "--git-dir=" + str(self.gitdir), "-c",
                 "core.hooksPath=" + os.devnull, "-c", "core.fsmonitor=false", *args]
        with subprocess.Popen(orden, cwd=os.sep, env=self.entorno, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as proceso:
            try:
                datos = proceso.stdout.read(limite + 1)
                exigir(len(datos) <= limite and proceso.wait() == 0)
                return datos
            finally:
                if proceso.poll() is None:
                    proceso.kill()

    def blob(self, entrada):
        modo, oid = entrada
        exigir(modo in REGULAR and self.leer("cat-file", "-t", oid) == b"blob\n")
        return self.leer("cat-file", "blob", oid, limite=LIMITE)


def inventario(git, commit, scope):
    entradas = scope.parse_ls_tree_z(git.leer("ls-tree", "-r", "-t", "-z", "--full-tree", commit))
    arbol = {ruta: (modo, oid) for modo, tipo, oid, ruta in entradas}
    exigir(len(arbol) == len(entradas))
    return arbol


def contrato(git, arbol, m):
    canonico = re.compile(r"work-packages/" + m["wp"] + r"-[^/]+\.md")
    rutas = [ruta for ruta in arbol if canonico.fullmatch(ruta)]
    exigir(rutas == [m["contrato"]])
    datos = git.blob(arbol[rutas[0]])
    exigir(huella(datos) == m["contrato_sha256"])
    return datos


def verificar_lock(git, arbol, m, lector):
    entrada = arbol.get("fda.lock.json")
    if m["lock_sha256"] is None:
        exigir(entrada is None and m["proyecto"] == FABRICA)
        return
    exigir(entrada is not None)
    datos = git.blob(entrada)
    exigir(huella(datos) == m["lock_sha256"])
    lock = decodificar(datos, lector)
    exigir(lock["project"] == m["proyecto"] and lock["repository"] == "https://github.com/" + FABRICA)
    exigir(lock["revision"] == PERFIL["revision"])
    verificar_perfil(lock["perfil_local"])


def verificar_diff(git, inicio, fin, arboles, reglas, scope, permitidos, prohibidos):
    anterior, final = arboles[inicio], arboles[fin]

    def juzgar(nombre, entrada):
        exigir(entrada[0] in REGULAR)
        exigir(reglas.evaluate(nombre, permitidos, prohibidos).ok)
        exigir(all(nombre != p and not nombre.startswith(p + "/") for p in PROTEGIDOS))

    # Inventariar ambos extremos conserva las bajas y altas de cada renombre,
    # también cuando Git no detecta suficiente similitud para etiquetarlo.
    cambio_efectivo = False
    for ruta in anterior.keys() | final.keys():
        antes, despues = anterior.get(ruta), final.get(ruta)
        if antes == despues:
            continue
        if despues is not None and despues[0] in REGULAR:
            # Un archivo nuevo solo puede nacer 100644. Uno existente conserva su modo.
            modo_previo = antes[0] if antes and antes[0] in REGULAR else "100644"
            exigir(despues[0] == modo_previo)
        for entrada in (antes, despues):
            if entrada is None:
                continue
            if entrada[0] == "040000":
                exigir(entrada[1] != ARBOL_VACIO)
                continue
            juzgar(ruta, entrada)
            cambio_efectivo = True
    exigir(cambio_efectivo)

    # DEC-002 incluye el origen de una copia aunque el original siga intacto.
    cambios = scope.parse_name_status_z(git.leer(
        "diff-tree", "--no-commit-id", "-r", "-z", "--name-status", "-M", "-C",
        "--find-copies-harder", "--no-ext-diff", "--no-textconv", "--ignore-submodules=none",
        inicio, fin, "--",
    ))
    exigir(cambios)
    for estado, origen, destino in cambios:
        if estado in ("R", "C"):
            juzgar(origen, anterior[origen])
            exigir(anterior[origen][0] == final[destino][0])



def comprobar(repo, custodia, ancla):
    scripts = Path(__file__).resolve().parent
    fabrica = scripts.parent
    rutas = [repo, custodia, fabrica]
    for ruta in rutas:
        exigir(ruta.is_dir() and ruta.resolve(strict=True) == ruta)
        exigir(all(otra == ruta or otra not in ruta.parents for otra in rutas))
    exigir(len(set(rutas)) == 3)
    modulos = cargar_auxiliares(scripts)
    lector, reglas, scope = (modulos[n] for n in ("ciclo_supervisado", "scope_rules", "check_scope"))
    m = expediente(custodia, ancla, lector)
    git = ObjetosGit(repo)
    ref = "refs/heads/" + m["rama"]
    base, instalada, candidata = (m[k] for k in ("base", "base_contrato", "candidata"))
    exigir(instalada != candidata)
    git.leer("check-ref-format", ref)
    exigir(git.leer("symbolic-ref", "--no-recurse", "HEAD") == (ref + "\n").encode())
    for nombre in ("HEAD", ref):
        exigir(git.leer("rev-parse", "--verify", nombre) == (candidata + "\n").encode())
    arboles = {}
    for commit in dict.fromkeys((base, instalada, candidata)):
        exigir(git.leer("cat-file", "-t", commit) == b"commit\n")
        arboles[commit] = inventario(git, commit, scope)
        verificar_lock(git, arboles[commit], m, lector)
    git.leer("merge-base", "--is-ancestor", base, instalada)
    git.leer("merge-base", "--is-ancestor", instalada, candidata)
    original = contrato(git, arboles[instalada], m)
    exigir(contrato(git, arboles[candidata], m) == original)
    permitidos, prohibidos = reglas.parse_contract(original.decode("utf-8"))
    for inicio in dict.fromkeys((base, instalada)):
        verificar_diff(git, inicio, candidata, arboles, reglas, scope, permitidos, prohibidos)


def main(argv):
    if len(argv) != 3:
        print("USO")
        return 2
    try:
        # Conservar '..' para que la comparación física detecte componentes anómalos.
        comprobar(Path(argv[0]).absolute(), Path(argv[1]).absolute(), argv[2])
    except Exception:
        print("DENEGADO")
        return 1
    print("CONFORME")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
