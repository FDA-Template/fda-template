"""Aceptación de WP-036 sobre el historial completo de la FDA, desde su raíz."""
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest


RAIZ = Path.cwd().resolve()
CLI = RAIZ / "scripts" / "diagnostico.py"
HISTORICAS = RAIZ / "tests" / "diagnostico" / "test_diagnostico.py"
BASE = "5518b5b31f1631c53d73f91d07293b5a52bc92f1"
M90 = "cf70bddd206f8297a3051d08545c009ea2ee7adb"
REPO = "FDA-Template/fda-template"
WP = "WP-022"
INTERMEDIA = "wp/WP-900-muestra"
OP_BASE = "--base-esperada"
OP_FINAL = "--rama-final"
OP_SHA = "--base-sha"
ENTORNO = dict(PATH=os.environ["PATH"], LC_ALL="C", GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="", GIT_NO_LAZY_FETCH="1",
               GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0")


def ejecutar(args, entrada=b""):
    return subprocess.run(args, cwd=RAIZ, env=ENTORNO, input=entrada,
                          capture_output=True, timeout=30, check=False)


def git(*args):
    p = ejecutar(["git", "--no-replace-objects", "--no-pager", *args])
    p.check_returncode()
    return p.stdout.decode("utf-8").strip()


def codificar(pr):
    return json.dumps(pr).encode("utf-8")


class Bases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pr = json.loads(git("show", BASE + ":evidence/WP-023/pr-90.json"))
        cls.padre = git("rev-parse", M90 + "^1")
        cls.arbol = git("rev-parse", M90 + "^{tree}")
        cls.anterior = git("rev-parse", BASE + "^1")

    def cli(self, *opciones, pr=None, entrada=None, revision=M90, con_pr=True, codigo=0):
        args = [sys.executable, "-IB", str(CLI), WP, "--repo", REPO]
        if revision is not None:
            args.extend(["--revision", revision])
        if con_pr:
            args.append("--pr")
        p = ejecutar([*args, *opciones], entrada if entrada is not None else
                     codificar(self.pr if pr is None else pr))
        self.assertEqual(p.returncode, codigo, p.stderr.decode(errors="replace"))
        if codigo == 2:
            self.assertEqual(p.stdout, b"")
            return None
        return json.loads(p.stdout)

    def detalle(self, r, estado, base, final, fusion, presente):
        self.assertEqual(r["integracion"], estado)
        d = r["pr"]
        self.assertEqual((d["base_esperada"], d["rama_final"]), (base, final))
        self.assertIs(d["fusion_en_base"], fusion)
        self.assertIs(d["presente_en_final"], presente)

    def test_interfaz_historica_y_main_explicita(self):
        antiguo = git("show", BASE + ":scripts/diagnostico.py")
        p = ejecutar([sys.executable, "-IB", "-c", antiguo, WP, "--repo", REPO,
                      "--revision", M90, "--pr"], codificar(self.pr))
        p.check_returncode()
        esperado = json.loads(p.stdout)
        self.assertEqual(self.cli(), esperado)
        for opciones in [(OP_BASE, "main"), (OP_FINAL, "main"), (OP_SHA, self.padre)]:
            with self.subTest(opciones=opciones):
                r = self.cli(*opciones)
                self.detalle(r, "integrada", "main", "main", True, True)
                self.assertEqual(r["aceptacion"], "desconocida")
        self.assertEqual(self.cli(revision=None)["revision"], git("rev-parse", "HEAD"))

    def test_api_y_aceptacion_historicas(self):
        p = ejecutar([sys.executable, "-IB", str(HISTORICAS),
                      "Diagnostico.test_aceptacion_separada_y_vinculada",
                      "Diagnostico.test_abierta_cerrada_y_ajena"])
        self.assertEqual(p.returncode, 0, p.stderr.decode(errors="replace"))

    def test_master_y_autoridad(self):
        pr = dict(self.pr, base="master")
        opciones = (OP_BASE, "master", OP_FINAL, "master")
        self.detalle(self.cli(*opciones, pr=pr), "integrada", "master", "master", True, True)
        self.cli(OP_FINAL, "master", pr=pr, codigo=2)
        self.cli(OP_FINAL, "master", codigo=2)
        self.cli(pr=pr, codigo=2)
        self.cli(*opciones, codigo=2)

    def test_promocion_entre_instantaneas_reales(self):
        pr = dict(self.pr, base=INTERMEDIA, merge_commit_sha=BASE)
        opciones = (OP_BASE, INTERMEDIA, OP_SHA, self.anterior)
        antes = self.cli(*opciones, pr=pr, revision=self.anterior)
        self.detalle(antes, "fusion_no_acreditada_en_revision", INTERMEDIA, "main", True, False)
        self.assertEqual(antes["aceptacion"], "desconocida")
        despues = self.cli(*opciones, pr=pr, revision=BASE)
        self.detalle(despues, "integrada", INTERMEDIA, "main", True, True)
        ancestro = self.cli(OP_BASE, INTERMEDIA, pr=dict(pr, merge_commit_sha=M90), revision=BASE)
        self.detalle(ancestro, "integrada", INTERMEDIA, "main", True, True)

    def test_squash_titulo_y_primer_padre(self):
        self.assertEqual(git("show", "-s", "--format=%P", M90).split(), [self.padre])
        opciones = (OP_BASE, "main", OP_SHA, self.padre)
        r = self.cli(*opciones, pr=dict(self.pr, head_sha=BASE))
        self.detalle(r, "integrada", "main", "main", True, True)
        self.assertEqual(r["pr"]["head"], BASE)
        self.assertIn("pruebas_de_otra_revision", r["avisos"])
        for sha in (M90, self.arbol, "0" * 40, self.padre.upper(), self.padre[:12]):
            with self.subTest(sha=sha):
                self.cli(OP_BASE, "main", OP_SHA, sha, codigo=2)
        self.cli(*opciones, pr=dict(self.pr, merge_commit_sha=self.arbol), codigo=2)
        sin_pr = self.cli(con_pr=False)
        self.assertEqual(sin_pr["referencia_git"], 90)
        self.assertEqual(sin_pr["integracion"], "desconocida")
        otro = self.cli(OP_BASE, "main", pr=dict(self.pr, merge_commit_sha=BASE))
        self.detalle(otro, "fusion_no_acreditada_en_revision", "main", "main", True, False)

    def test_sin_fusion_y_modo_estricto(self):
        for state, estado in (("open", "abierta"), ("closed", "cerrada_sin_fusion")):
            pr = dict(self.pr, state=state, merged=False)
            with self.subTest(state=state):
                r = self.cli(OP_BASE, "main", pr=pr)
                self.detalle(r, estado, "main", "main", False, None)
                self.assertIsNone(r["pr"]["merge"])
                self.assertTrue(r["avisos"])
                self.assertEqual(r, self.cli(OP_BASE, "main", "--estricto", pr=pr, codigo=3))
                self.cli(OP_BASE, "main", OP_SHA, self.padre, pr=pr, codigo=2)
                self.cli(OP_BASE, "main", pr=dict(pr, merge_commit_sha="corto"), codigo=2)
        abierta = dict(self.pr, state="open", merged=False, merge_commit_sha="0" * 40)
        self.detalle(self.cli(OP_BASE, "main", pr=abierta), "abierta", "main", "main", False, None)

    def test_opciones_repetidas_abreviadas_y_sin_pr(self):
        opciones = [(OP_BASE, "main"), (OP_FINAL, "main"), (OP_SHA, self.padre)]
        for opcion, valor in opciones:
            with self.subTest(opcion=opcion):
                self.cli(opcion, valor, opcion, valor, codigo=2)
                self.cli(opcion[:-1], valor, codigo=2)
                self.cli(opcion, valor, con_pr=False, codigo=2)
        for opcion, valor in [("--repo", REPO), ("--revision", M90)]:
            with self.subTest(opcion=opcion):
                self.cli(opcion, valor, codigo=2)

    def test_sintaxis_de_ramas_en_ambas_opciones(self):
        for rama in ("A.b_c-0/d", "a" * 255):
            with self.subTest(rama=rama):
                r = self.cli(OP_BASE, rama, OP_FINAL, rama, pr=dict(self.pr, base=rama))
                self.detalle(r, "integrada", rama, rama, True, True)
        for rama in ("", "-main", "_main", "a" * 256, "más", "a..b", "a/.b", "a.lock",
                     "a//b", "a/", "a b", "a@{b", "a\n"):
            with self.subTest(rama=rama, opcion=OP_FINAL):
                self.cli(OP_BASE, "main", OP_FINAL, rama, codigo=2)
            with self.subTest(rama=rama, opcion=OP_BASE):
                self.cli(OP_BASE, rama, pr=dict(self.pr, base=rama), codigo=2)

    def test_metadatos_una_diferencia(self):
        cambios = dict(repo=["otro/repo"], head_repo_full_name=["otro/repo"], base=["master"],
                       head=["wp/WP-023-demo", "wp/WP-022-", "wp/WP-022--a", "wp/WP-022-A"],
                       state=["open", "merged"], merged=[1], number=[True, 0, 10**10 + 1],
                       head_sha=[self.pr["head_sha"].upper(), "1234"],
                       merge_commit_sha=[None, M90.upper()], base_esperada=["main"])
        for clave, valores in cambios.items():
            for valor in valores:
                with self.subTest(clave=clave, valor=valor):
                    self.cli(OP_BASE, "main", pr={**self.pr, clave: valor}, codigo=2)
        for clave in self.pr:
            with self.subTest(ausente=clave):
                self.cli(OP_BASE, "main", pr={k: v for k, v in self.pr.items() if k != clave},
                         codigo=2)
        for numero in (1, 10**10):
            with self.subTest(numero=numero):
                r = self.cli(OP_BASE, "main", pr=dict(self.pr, number=numero))
                self.assertEqual(r["pr"]["numero"], numero)

    def test_bytes_utf8_y_claves_duplicadas(self):
        datos = codificar(self.pr)
        limite = datos.ljust(65536)
        r = self.cli(OP_BASE, "main", entrada=limite)
        self.detalle(r, "integrada", "main", "main", True, True)
        for entrada in (limite + b" ", b'{"number":90,' + datos[1:],
                        datos.replace(b"coste", b"cost\xff")):
            with self.subTest(longitud=len(entrada)):
                self.cli(OP_BASE, "main", entrada=entrada, codigo=2)


if __name__ == "__main__":
    unittest.main()
