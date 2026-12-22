"""Diagnóstico de un WP en objetos Git locales. Manual 11."""
import argparse
import json
import os
import re
import subprocess
import sys

SHA = r"[a-f0-9]{40}"
WP = r"WP-[0-9]{3}"
ACTIVE = "work-packages/ACTIVE"


def exigir(condicion):
    if not condicion:
        raise ValueError("Dato ausente, ambiguo o no válido")


def objeto(pares):
    resultado = dict(pares)
    exigir(len(pares) == len(resultado))
    return resultado


def leer_json(texto):
    dato = json.loads(texto, object_pairs_hook=objeto)
    exigir(isinstance(dato, dict))
    return dato


def git(*args):
    """Solo mandatos de lectura sobre un clon completo y de confianza."""
    entorno = dict(PATH=os.environ["PATH"], LC_ALL="C", GIT_CONFIG_NOSYSTEM="1",
                   GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="",
                   GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")
    return subprocess.run(
        ["git", "--no-replace-objects", "--no-pager", "--literal-pathspecs", *args],
        env=entorno, check=True, capture_output=True, timeout=15, stdin=subprocess.DEVNULL,
    ).stdout.decode("utf-8")


class Git:
    def __init__(self, revision, wp):
        exigir(re.fullmatch(WP, wp))
        if revision is None:
            revision = git("rev-parse", "--verify", "HEAD").strip()
        exigir(re.fullmatch(SHA, revision) and git("cat-file", "-t", revision) == "commit\n")
        self.revision = revision
        self.archivos = {}
        filas = git("ls-tree", "-z", revision, "--", "work-packages/", f"evidence/{wp}/")
        for fila in filas.split("\0"):
            if fila:
                metadatos, ruta = fila.split("\t", 1)
                modo, _, oid = metadatos.split()
                self.archivos[ruta] = (modo, oid)

    def leer(self, ruta):
        modo, oid = self.archivos[ruta]
        exigir(modo in {"100644", "100755"})
        exigir(int(git("cat-file", "-s", oid)) <= 2_000_000)
        return git("cat-file", "blob", oid)

    def contiene(self, sha):
        exigir(re.fullmatch(SHA, sha))
        try:
            if git("cat-file", "-t", sha) != "commit\n":
                return False
            return git("merge-base", self.revision, sha).strip() == sha
        except subprocess.CalledProcessError:
            return False  # Objeto ausente o sin ancestro común. No acredita integración.

    def referencia(self, ruta):
        titulo = git("log", "-1", "--no-show-signature", "--format=%s", "--diff-filter=A",
                     self.revision, "--", ruta).strip()
        referencia = re.search(r"\(#([1-9][0-9]{0,9})\)$", titulo)
        return int(referencia[1]) if referencia else None


def contrato(foto, wp):
    rutas = [r for r in foto.archivos if re.fullmatch(fr"work-packages/{wp}(?:-[^/]+)?\.md", r)]
    exigir(len(rutas) == 1)
    texto = foto.leer(rutas[0])
    exigir(re.match(fr"^# {wp}(?:[ \t]|$)", texto))
    cabecera = texto.split("\n## ", 1)[0]
    estados = re.findall(r"^estado:[ \t]*(.*)$", cabecera, re.M)
    bases = re.findall(r"^base_git:[ \t]*(.*)$", cabecera, re.M)
    exigir(len(estados) == 1 and len(bases) <= 1)
    estado = estados[0].strip()
    exigir(estado in ("draft", "ready", "in_progress", "in_review", "done", "blocked"))
    base = bases[0].strip() if bases else None
    exigir(base is None or re.fullmatch(SHA, base))
    return rutas[0], estado, base, texto


def comandos(texto):
    seccion = re.split(r"^## Verificación[^\n]*\n", texto, flags=re.M)
    if len(seccion) != 2:
        return []
    bloques = re.findall(r"^```bash\n(.*?)^```[ \t]*$", seccion[1].split("\n## ", 1)[0], re.M | re.S)
    if len(bloques) != 1:
        return []
    return [s for s in bloques[0].splitlines() if s.strip() and not s.lstrip().startswith("#")]


def pruebas(foto, carpeta, texto, avisar):
    registros = {}
    for ruta in foto.archivos:
        m = re.fullmatch(carpeta + r"verificacion(?:-C([1-9][0-9]*))?\.log", ruta)
        if m:
            registros[int(m[1] or "0")] = ruta
    ciclos = {}
    historial = carpeta + "ciclos.md"
    if historial in foto.archivos:
        for fila in foto.leer(historial).splitlines():
            interior = fila.strip().removeprefix("|").removesuffix("|").strip()
            # Una fila truncada puede perder todas sus barras al normalizarla.
            if re.match(r"C[0-9]", interior) and ("|" in fila or re.fullmatch(r"C[0-9]+", interior)):
                columnas = [x.strip() for x in interior.split("|")]
                exigir(len(columnas) >= 5 and re.fullmatch(r"C[1-9][0-9]*", columnas[0]))
                n = int(columnas[0][1:])
                exigir(n not in ciclos and columnas[4] in ("abierto", "cerrado"))
                ciclos[n] = columnas[4]
    ultimo = max([*registros, *ciclos], default=None)
    if "abierto" in ciclos.values():
        avisar("ciclo_abierto", "Revisar el ciclo abierto y su dictamen antes de continuar.")
    ruta = registros.get(ultimo)
    datos = dict(ruta=ruta, revision=None, salidas=0, resultado="desconocidas")
    if ruta:
        lineas = foto.leer(ruta).splitlines()
        marcas = [s for s in lineas if s.startswith(("=== COMANDO:", "=== COMMIT:", "=== EXIT:"))]
        esperados = comandos(texto)
        datos["salidas"] = sum(bool(re.fullmatch(r"=== EXIT: [0-9]+ ===", s)) for s in marcas)
        revisiones = {s[12:-4] for s in marcas if re.fullmatch(fr"=== COMMIT: {SHA} ===", s)}
        if len(revisiones) == 1:
            datos["revision"] = revisiones.pop()
        datos["resultado"] = "incompletas"
        if esperados and datos["revision"] and len(marcas) == 3 * len(esperados):
            for i, cmd in enumerate(esperados):
                orden, commit, salida = marcas[i*3:i*3+3]
                if (orden != f"=== COMANDO: {cmd} ===" or
                        commit != f"=== COMMIT: {datos['revision']} ===" or
                        not re.fullmatch(r"=== EXIT: [0-9]+ ===", salida)):
                    break
            else:
                ok = all(s == "=== EXIT: 0 ===" for s in marcas[2::3])
                datos["resultado"] = "correctas" if ok else "fallidas"
    if datos["resultado"] != "correctas":
        avisar("revisar_pruebas", "Comprobar el último intento y sus pruebas contra el contrato.")
    return None if ultimo is None else f"C{ultimo}", datos


def integrar(foto, pr, repo, wp, *, base_esperada=None, rama_final=None, base_sha=None):
    ampliado = any(valor is not None for valor in (base_esperada, rama_final, base_sha))
    exigir(rama_final in (None, "main") or base_esperada is not None)
    for rama in (base_esperada, rama_final):
        if rama is not None:
            exigir(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,254}", rama))
            git("check-ref-format", f"refs/heads/{rama}")
    base_esperada = base_esperada or "main"
    rama_final = rama_final or "main"
    exigir(isinstance(pr, dict) and set(pr) == {
        "repo", "head_repo_full_name", "number", "base", "head", "head_sha",
        "state", "merged", "merge_commit_sha"})
    exigir(pr["repo"] == pr["head_repo_full_name"] == repo and pr["base"] == base_esperada)
    exigir(type(pr["number"]) is int and 0 < pr["number"] <= 10**10)
    exigir(re.fullmatch(fr"wp/{wp}-[a-z0-9][a-z0-9-]*", pr["head"]))
    exigir(re.fullmatch(SHA, pr["head_sha"]) and type(pr["merged"]) is bool)
    exigir(pr["state"] in ("open", "closed"))
    merge = pr["merge_commit_sha"]
    exigir(merge is None or re.fullmatch(SHA, merge))
    estado = "abierta" if pr["state"] == "open" else "cerrada_sin_fusion"
    presente = None
    if base_sha is not None:
        exigir(pr["merged"] and pr["state"] == "closed" and merge and re.fullmatch(SHA, base_sha))
        exigir(git("cat-file", "-t", merge) == "commit\n")
        exigir(git("cat-file", "-t", base_sha) == "commit\n")
        exigir(git("rev-parse", "--verify", merge + "^1").strip() == base_sha)
    if pr["merged"]:
        exigir(pr["state"] == "closed" and merge)
        presente = foto.contiene(merge)
        estado = "integrada" if presente else "fusion_no_acreditada_en_revision"
    detalle = dict(numero=pr["number"], head=pr["head_sha"], merge=merge if pr["merged"] else None,
                   url=f"https://github.com/{repo}/pull/{pr['number']}")
    if ampliado:
        detalle.update(base_esperada=base_esperada, rama_final=rama_final,
                       fusion_en_base=pr["merged"], presente_en_final=presente)
    return detalle, estado


def informe(foto, wp, repo, pr, **opciones_pr):
    exigir(pr is not None or not opciones_pr)
    exigir(re.fullmatch(WP, wp) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9][\w.-]*", repo))
    ruta, estado, base, texto = contrato(foto, wp)
    carpeta = f"evidence/{wp}/"
    avisos = {}

    def avisar(codigo, decision):
        avisos[codigo] = decision

    if not base or not foto.contiene(base):
        avisar("base_sin_acreditar", "Localizar la revisión de origen y comprobar su relación con Git.")
    activo = None
    if ACTIVE in foto.archivos:
        ids = [s.strip() for s in foto.leer(ACTIVE).splitlines()
               if s.strip() and not s.lstrip().startswith("#")]
        exigir(not ids or (len(ids) == 1 and re.fullmatch(WP, ids[0])))
        activo = ids[0] if ids else None
    else:
        avisar("falta_active", "Confirmar el mecanismo de activación del destino.")
    if activo == wp and estado in ("done", "blocked"):
        avisar("activo_terminal", "Contrastar ACTIVE con el cierre o bloqueo registrado.")

    intento, evidencia = pruebas(foto, carpeta, texto, avisar)
    referencia = foto.referencia(ruta)
    detalle, integracion = None, "desconocida"
    if pr is not None:
        detalle, integracion = integrar(foto, pr, repo, wp, **opciones_pr)
        if referencia and referencia != detalle["numero"]:
            avisar("pr_distinta_del_alta", "Contrastar la PR del alta del contrato y la de entrega.")
        if evidencia["revision"] and evidencia["revision"] != detalle["head"]:
            avisar("pruebas_de_otra_revision", "Revisar el diff entre la versión probada y la cabecera de PR.")
    if integracion == "integrada":
        if estado != "done":
            avisar("integrada_sin_cierre", "Contrastar la fusión con el estado del WP antes de decidir el cierre.")
        if activo == wp:
            avisar("activa_integrada", "Confirmar con el operador si queda trabajo activo tras la fusión.")
    else:
        avisar("integracion_pendiente", "Verificar la PR de entrega y su presencia en la revisión consultada.")
        if estado == "done":
            avisar("cierre_sin_integracion", "Comprobar la evidencia de integración del WP cerrado.")

    aceptacion = "desconocida"
    ficha = carpeta + "aceptacion.json"
    if ficha in foto.archivos:
        dato = leer_json(foto.leer(ficha))
        exigir(set(dato) == {"repo", "wp", "pr", "merge", "decision"})
        exigir(type(dato["pr"]) is int and dato["decision"] in ("aceptada", "rechazada", "pendiente"))
        if (integracion == "integrada" and dato["wp"] == wp and dato["repo"] == repo
                and dato["pr"] == detalle["numero"] and dato["merge"] == detalle["merge"]):
            aceptacion = dato["decision"]
        else:
            avisar("aceptacion_no_vinculada", "Comprobar a qué entrega pertenece la ficha de aceptación.")
    if aceptacion != "aceptada":
        avisar("aceptacion_pendiente", "Consultar la decisión de uso del responsable para esta versión.")
    return dict(repo=repo, revision=foto.revision, wp=wp, contrato=ruta, estado_wp=estado,
                base_git=base, activo=activo, intento=intento, pruebas=evidencia,
                referencia_git=referencia, pr=detalle, integracion=integracion,
                aceptacion=aceptacion, ficha=ficha if ficha in foto.archivos else None,
                avisos=list(avisos), decisiones=list(avisos.values()))


class ParserDiagnostico(argparse.ArgumentParser):
    def _get_option_tuples(self, option_string):
        # argparse ya ha resuelto las coincidencias exactas, también con «=».
        abreviables = {"--help", "--repo", "--revision", "--pr", "--estricto"}
        return [opcion for opcion in super()._get_option_tuples(option_string)
                if opcion[1] in abreviables]


def main():
    parser = ParserDiagnostico(description="Diagnóstico local de un WP en una revisión de Git")
    parser.add_argument("wp")
    parser.add_argument("--repo", action="append", required=True, help="propietario/repositorio")
    parser.add_argument("--revision", action="append", default=[], help="SHA completo, por defecto HEAD local")
    parser.add_argument("--pr", action="store_true", help="recibir metadatos de PR por stdin")
    parser.add_argument("--base-esperada", action="append", metavar="RAMA", help="destino esperado de la PR")
    parser.add_argument("--rama-final", action="append", metavar="RAMA", help="rama representada por la revisión")
    parser.add_argument("--base-sha", action="append", metavar="SHA", help="primer padre esperado de la fusión")
    parser.add_argument("--estricto", action="store_true", help="devolver 3 si hay avisos")
    args = parser.parse_args()
    if len(args.repo) != 1 or len(args.revision) > 1:
        parser.error("Indique una sola vez el repositorio y la revisión.")
    opciones_pr = {}
    for nombre in ("base_esperada", "rama_final", "base_sha"):
        valores = getattr(args, nombre)
        if valores:
            if len(valores) != 1 or not args.pr:
                parser.error("Las opciones de base y rama final requieren --pr y se indican una sola vez.")
            opciones_pr[nombre] = valores[0]
    revision = args.revision[0] if args.revision else None
    try:
        pr = None
        if args.pr:
            entrada = sys.stdin.buffer.read(65537)
            exigir(len(entrada) <= 65536)
            pr = leer_json(entrada.decode("utf-8"))
        resultado = informe(Git(revision, args.wp), args.wp, args.repo[0], pr, **opciones_pr)
    except (ValueError, TypeError, RecursionError, OSError, subprocess.SubprocessError):
        print("No se pudo diagnosticar. Revise el clon, WP, revisión y formato de datos.", file=sys.stderr)
        return 2
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 3 if args.estricto and resultado["avisos"] else 0


if __name__ == "__main__":
    sys.exit(main())
