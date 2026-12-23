"""WP-044. Objetos Git y expediente sintéticos, verificador WP-039 real."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


RAIZ = Path.cwd()
CLI = RAIZ / "scripts/via_documental.py"
DISTRIBUCION = "956783deedb7b94871c7b9b54b167038c4f153de"
FUENTES = {
    "cumplimiento": "ec0f4a623cc02e24c89b00d5b59fee94c0e7f7bf1a0c28e58fcfeb40062ad6ba",
    "ciclo_supervisado": "686719cb3b6e40c11005cf6673e234d30d67fb21e65f6d28a5c5d5223f18bd34",
    "scope_rules": "a17ff7c1915861a737dd8b5b1dad45972f436c1b449fb8f77d5c32374f18526d",
    "check_scope": "3eac49b8182e489ef3c0aed4c9a9c3790ecfa80a59768b06b70f8ad50addb5ed",
}
WP = "WP-900"
RAMA = "wp/WP-900-guia"
CONTRATO = "work-packages/WP-900-guia.md"
NOTA = "docs/notas/guia.txt"
ORIGINAL = b"Linea primera\r\nLinea segunda\r\n"
FORMATO = ORIGINAL.replace(b"\r\n", b"\n")
TEXTO = (b"# WP-900 Guia\n\nestado: in_progress\n\n## Archivos permitidos\n"
         b"- work-packages/WP-900-guia.md\n- evidence/WP-900/instancia.md\n"
         b"- docs/notas/**\n- scripts/muestra.py\n- docs/PROCESO-FDA.md\n"
         b"\n## Archivos prohibidos\n- reservado/**\n")
PERFIL = {
    "revision": "998770f3a3554d9e9869c898d2e78cba9c2bc6d7",
    "verificador": "scripts/ciclo_supervisado.py",
    "sha256": FUENTES["ciclo_supervisado"],
    "roles": {"plan": "gpt-6.2-astra", "autor": "gpt-6.2-astra", "qa": "gpt-6.2-astra",
              "revision": "gpt-6.3-astra", "coordinacion": "Codex"},
    "contextos_separados": True, "revision_solo_lectura": True, "seguridad": True,
    "correcciones": 2, "producto_autorizado": False, "publicacion": False,
    "autofusion": False, "entrada": "docs/PROCESO-FDA.md",
}


def huella(datos):
    return hashlib.sha256(datos).hexdigest()


def serializar(objeto):
    return (json.dumps(objeto, ensure_ascii=False) + "\n").encode()


def escribir(raiz, ruta, contenido):
    archivo = raiz / ruta
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_bytes(contenido)
    return huella(contenido)


def git(raiz, env, *args):
    return subprocess.run(
        ["git", "-c", "core.hooksPath=" + os.devnull, "-c", "core.fsmonitor=false", *args],
        cwd=raiz, env=env, stdin=subprocess.DEVNULL, capture_output=True,
        check=True, timeout=15,
    ).stdout


class Expediente:
    def __init__(self, base, env, ruta, original, final, apertura, variante, instancia, breve):
        self.repo = base / "replica"
        self.custodia = base / "custodia"
        self.repo.mkdir(parents=True)
        self.custodia.mkdir()
        self.env = env
        git(self.repo, env, "init", "--quiet", "-b", RAMA)
        git(self.repo, env, "config", "user.name", "Ensayo")
        git(self.repo, env, "config", "user.email", "ensayo@example.invalid")
        git(self.repo, env, "config", "core.autocrlf", "false")
        git(self.repo, env, "config", "core.filemode", "true")
        escribir(self.repo, ruta, original)
        self.base = self.commit("mandato")
        escribir(self.repo, CONTRATO, TEXTO)
        if instancia:
            escribir(self.repo, "evidence/WP-900/instancia.md", b"# Mandato de ensayo\n")
        if apertura:
            apertura(self.repo)
        self.instalada = self.commit("contrato")
        self.permiso = {"wp": WP, "base": self.base, "base_contrato": self.instalada,
                        "rama": RAMA, "via_breve": breve}
        self.permiso_sha = self.permiso_fijado(self.permiso)
        escribir(self.repo, ruta, final)
        if variante:
            variante(self.repo)
        self.oid = self.commit("candidata")
        # Este recibo certifica una observación reproducible de ese OID. El contenido
        # de QA/revisión representa únicamente los participantes ficticios del ensayo.
        objeto = git(self.repo, env, "show", self.oid + ":" + CONTRATO)
        if objeto != TEXTO:
            raise AssertionError("El contrato no coincide con los bytes aprobados")
        prueba = f"OK contrato en {self.oid}, sha256={huella(objeto)}\n".encode()
        self.pruebas_sha = escribir(self.custodia, "pruebas.txt", prueba)
        perfil_sha = escribir(self.custodia, "perfil.json", serializar(PERFIL))
        comunes = {"wp": WP, "candidata": self.oid, "resultado": "conforme"}
        qa = dict(comunes, rol="qa", modelo="gpt-6.2-astra", contexto="/ensayo/qa",
                  pruebas_sha256=self.pruebas_sha, total=1, correctas=1)
        qa_sha = escribir(self.custodia, "qa.json", serializar(qa))
        self.revision = dict(comunes, rol="revision", modelo="gpt-6.3-astra",
                             contexto="/ensayo/revision", seguridad=True,
                             solo_lectura=True, qa_sha256=qa_sha)
        self.manifiesto = {
            "version": 1, "proyecto": "FDA-Template/fda-template", "wp": WP, "rama": RAMA,
            "base": self.base, "base_contrato": self.instalada, "candidata": self.oid,
            "contrato": CONTRATO, "contrato_sha256": huella(TEXTO), "lock_sha256": None,
            "contexto_plan": "/ensayo/plan", "contexto_autor": "/ensayo/autor",
            "perfil_sha256": perfil_sha, "qa_sha256": qa_sha, "pruebas_sha256": self.pruebas_sha,
        }
        self.sellar_revision(self.revision)

    def commit(self, nombre):
        git(self.repo, self.env, "add", "-A")
        git(self.repo, self.env, "commit", "--quiet", "--allow-empty", "-m", nombre)
        return git(self.repo, self.env, "rev-parse", "HEAD").decode("ascii").strip()

    def permiso_fijado(self, objeto):
        return escribir(self.custodia, "permiso.json", serializar(objeto))

    def sellar_revision(self, revision):
        r = escribir(self.custodia, "revision.json", serializar(revision))
        self.ancla = escribir(self.custodia, "manifiesto.json",
                              serializar(dict(self.manifiesto, revision_sha256=r)))


class ViaDocumental(unittest.TestCase):
    def setUp(self):
        self.assertTrue(CLI.is_file(), "Falta scripts/via_documental.py")
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name).resolve()
        plantillas = self.raiz / "plantillas"
        plantillas.mkdir()
        self.env = {"PATH": os.defpath, "HOME": str(self.raiz), "LC_ALL": "C",
                    "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
                    "GIT_ALLOW_PROTOCOL": "", "GIT_TERMINAL_PROMPT": "0",
                    "GIT_TEMPLATE_DIR": str(plantillas), "GIT_OPTIONAL_LOCKS": "0",
                    "GIT_NO_REPLACE_OBJECTS": "1", "GIT_NO_LAZY_FETCH": "1"}
        self.fda = self.raiz / "fda"
        self.control = self.fda / "scripts/cumplimiento.py"
        for nombre, esperada in FUENTES.items():
            ruta = "scripts/" + nombre + ".py"
            fuente = git(RAIZ, self.env, "cat-file", "blob", DISTRIBUCION + ":" + ruta)
            self.assertEqual(huella(fuente), esperada, ruta)
            escribir(self.fda, ruta, fuente)
        self.numero = 0

    def crear(self, ruta=NOTA, original=ORIGINAL, final=FORMATO, apertura=None,
              variante=None, instancia=False, breve=True):
        self.numero += 1
        return Expediente(self.raiz / str(self.numero), self.env, ruta, original, final,
                          apertura, variante, instancia, breve)

    def argumentos(self, exp):
        return [WP, exp.oid, exp.repo, self.fda, exp.custodia, exp.ancla, exp.permiso_sha]

    def invocar(self, programa, args):
        return subprocess.run([sys.executable, "-IB", str(programa), *map(str, args)],
                              cwd=self.raiz, env=self.env, stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=30)

    def wp039(self, exp, conforme):
        control = self.invocar(self.control, [exp.repo, exp.custodia, exp.ancla])
        esperado = (0, b"CONFORME\n", b"") if conforme else (1, b"DENEGADO\n", b"")
        self.assertEqual((control.returncode, control.stdout, control.stderr), esperado)

    def via(self, args, esperada):
        resultado = self.invocar(CLI, args)
        self.assertEqual(resultado.stderr, b"")
        self.assertEqual(resultado.returncode, {"breve": 0, "completa": 1, "detenida": 2}[esperada],
                         resultado.stdout)
        self.assertEqual(json.loads(resultado.stdout.decode("utf-8"), object_pairs_hook=list),
                         [("via", esperada)])

    def test_formato_y_checkout_ajeno(self):
        for instancia in (False, True):
            with self.subTest(instancia=instancia):
                exp = self.crear(instancia=instancia)
                self.assertEqual(git(exp.repo, self.env, "show", exp.instalada + ":" + NOTA), ORIGINAL)
                self.assertEqual(git(exp.repo, self.env, "show", exp.oid + ":" + NOTA), FORMATO)
                self.wp039(exp, True)
                self.via(self.argumentos(exp), "breve")
                escribir(exp.repo, NOTA, b"Otro significado en el checkout.\n")
                escribir(exp.repo, "scripts/cumplimiento.py", b"# Ejemplo inerte sin verificador.\n")
                antes = {p.relative_to(exp.repo): p.read_bytes() for p in exp.repo.rglob("*") if p.is_file()}
                self.via(self.argumentos(exp), "breve")
                despues = {p.relative_to(exp.repo): p.read_bytes() for p in exp.repo.rglob("*") if p.is_file()}
                self.assertEqual(despues, antes)

    def test_nfc_y_frontera_exacta(self):
        for original, final in [("Cafe\u0301\n".encode(), "Café\n".encode()),
                                (b"a" * (16384 - 2) + b"\r\n", b"a" * (16384 - 2) + b"\n")]:
            with self.subTest(tamano=len(original)):
                exp = self.crear(original=original, final=final)
                self.wp039(exp, True)
                self.via(self.argumentos(exp), "breve")

    def test_un_parrafo_y_checkout_que_parece_solo_formato(self):
        exp = self.crear(final=b"Linea primera\nParrafo distinto\n")
        self.wp039(exp, True)
        escribir(exp.repo, NOTA, FORMATO)
        self.via(self.argumentos(exp), "completa")

    def test_diffs_conformes_que_exigen_via_completa(self):
        def renombrar(repo):
            (repo / NOTA).rename(repo / "docs/notas/otra.txt")

        casos = [
            ("otro archivo ademas", dict(variante=lambda r: escribir(r, "docs/notas/dos.txt", b"Anexo\n"))),
            ("alta sola", dict(final=ORIGINAL, variante=lambda r: escribir(r, "docs/notas/alta.txt", b"Alta\n"))),
            ("baja sola", dict(variante=lambda r: (r / NOTA).unlink())),
            ("renombre", dict(final=ORIGINAL, variante=renombrar)),
            ("codigo", dict(ruta="scripts/muestra.py")),
            ("otra extension", dict(ruta="docs/notas/guia.md")),
            ("nombre no ASCII", dict(ruta="docs/notas/año.txt")),
            ("cambio anterior", dict(apertura=lambda r: escribir(r, "docs/notas/antecedente.txt", b"Apertura\n"))),
        ]
        for etiqueta, opciones in casos:
            with self.subTest(variante=etiqueta):
                exp = self.crear(**opciones)
                self.wp039(exp, True)
                self.via(self.argumentos(exp), "completa")

    def test_textos_no_elegibles_aunque_normalicen_igual(self):
        casos = [b"a\tb\r\n", b"a\x00b\r\n", b"a\rb\r\n", b"a\x7fb\r\n",
                 "a\u0085b\r\n".encode(), b"\xff\r\n", b"a" * 16383 + b"\r\n"]
        for i, original in enumerate(casos):
            with self.subTest(variante=i):
                exp = self.crear(original=original, final=original.replace(b"\r\n", b"\n"))
                self.wp039(exp, True)
                self.via(self.argumentos(exp), "completa")

    def test_wp039_deniega_cambio_protegido_modo_y_enlace(self):
        def poner_enlace(repo):
            p = repo / NOTA
            p.unlink()
            p.symlink_to("otro.txt")

        casos = [("gobierno", lambda r: escribir(r, "docs/PROCESO-FDA.md", b"Gobierno\n")),
                 ("modo", lambda r: (r / NOTA).chmod(0o755)),
                 ("enlace", poner_enlace)]
        for etiqueta, accion in casos:
            with self.subTest(variante=etiqueta):
                exp = self.crear(variante=accion)
                self.wp039(exp, False)
                self.via(self.argumentos(exp), "detenida")

    def test_permiso_y_eleccion_expresa(self):
        exp = self.crear(breve=False)
        self.wp039(exp, True)
        self.via(self.argumentos(exp), "completa")
        exp = self.crear()
        args = self.argumentos(exp)
        self.wp039(exp, True)
        self.via(args, "breve")
        for campos in [{"wp": "WP-901"}, {"base": exp.instalada}, {"base_contrato": exp.base},
                       {"rama": "wp/WP-900-otra"}, {"via_breve": 1}, {"extra": True}]:
            with self.subTest(campos=campos):
                digest = exp.permiso_fijado(dict(exp.permiso, **campos))
                self.via([*args[:-1], digest], "detenida")
        permiso = serializar(exp.permiso)
        for contenido in [permiso.replace(b'{"wp":', b'{"wp":"WP-900","wp":'),
                          permiso.replace(b'"via_breve": true', b'"via_breve":false,"via_breve":true'),
                          b" " * (128 * 1024) + permiso, b"\xff", b"{}"]:
            with self.subTest(tamano=len(contenido)):
                digest = escribir(exp.custodia, "permiso.json", contenido)
                self.via([*args[:-1], digest], "detenida")
        exp.permiso_fijado(exp.permiso)
        self.via([*args[:-1], "0" * 64], "detenida")
        ruta = exp.custodia / "permiso.json"
        destino = self.raiz / "permiso-original.json"
        ruta.rename(destino)
        self.via(args, "detenida")
        ruta.symlink_to(destino)
        self.via(args, "detenida")
        ruta.unlink()
        os.link(destino, ruta)
        self.via(args, "detenida")

    def test_uso_ancla_rama_y_oid(self):
        exp = self.crear()
        args = self.argumentos(exp)
        self.wp039(exp, True)
        for entrada in [[], args[:-1], [*args, "extra"], ["WP-901", *args[1:]],
                        [WP, exp.instalada, *args[2:]], [WP, exp.oid[:10], *args[2:]],
                        [WP, "HEAD", *args[2:]], [*args[:5], "0" * 64, args[6]],
                        [*args[:5], exp.ancla.upper(), args[6]],
                        [*args[:6], exp.permiso_sha.upper()]]:
            with self.subTest(entrada=entrada):
                self.via(entrada, "detenida")
        git(exp.repo, self.env, "branch", "-m", "wp/WP-900-otra")
        self.wp039(exp, False)
        self.via(args, "detenida")
        git(exp.repo, self.env, "checkout", "--detach", "--quiet", exp.oid)
        self.via(args, "detenida")

    def test_sin_revision_independiente_o_con_oid_anterior(self):
        exp = self.crear()
        self.wp039(exp, True)
        for cambios in [{"contexto": "/ensayo/qa"}, {"candidata": exp.instalada},
                        {"solo_lectura": False}]:
            with self.subTest(cambios=cambios):
                exp.sellar_revision(dict(exp.revision, **cambios))
                self.wp039(exp, False)
                self.via(self.argumentos(exp), "detenida")

    def test_fuentes_externas_exactas(self):
        exp = self.crear()
        args = self.argumentos(exp)
        self.wp039(exp, True)
        self.via(args, "breve")
        for modulo in FUENTES:
            with self.subTest(modulo=modulo):
                archivo = self.fda / ("scripts/" + modulo + ".py")
                original = archivo.read_bytes()
                archivo.write_bytes(original + b"\n")
                self.via(args, "detenida")
                archivo.write_bytes(original)
        self.control.unlink()
        self.via(args, "detenida")

    def test_enlaces_del_entregable(self):
        capitulo = "27-via-documental.md"
        manual = RAIZ / "docs/manual"
        self.assertTrue((manual / capitulo).read_text(encoding="utf-8").strip())
        filas = (manual / "MANUAL.md").read_text(encoding="utf-8").splitlines()
        self.assertEqual(sum(f.startswith("|") and f"]({capitulo})" in f for f in filas), 1)
        for ruta in ("work-packages/WP-044-via-documental.md", "evidence/WP-044/instancia.md"):
            self.assertIn("docs/manual/" + capitulo, (RAIZ / ruta).read_text(encoding="utf-8"))
