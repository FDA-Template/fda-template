"""Casos de WP-023. Se ejecutan desde la raíz de la FDA, sin crear ficheros."""
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path("scripts").resolve()))
import diagnostico as d  # noqa: E402


REPO = "FDA-Template/fda-template"
WP = "WP-022"
BASE = "cf70bddd206f8297a3051d08545c009ea2ee7adb"
PR = json.loads(Path("evidence/WP-023/pr-90.json").read_text())
CONTRATO = "work-packages/WP-022-demo.md"
RUTA = "evidence/WP-022/"
LOG = RUTA + "verificacion.log"
ACTIVO = "work-packages/ACTIVE"
SHA = "a" * 40


class Foto:
    revision = BASE

    def __init__(self):
        self.archivos = {
            ACTIVO: "# en reposo\n",
            CONTRATO: ("# WP-022 — Demo\n\nestado: in_review\nbase_git: " + SHA +
                       "\n## Verificación\n```bash\nprueba\n```\n"),
            LOG: ("=== COMANDO: prueba ===\n=== FECHA: 2026-12-19T13:41:35Z ===\n"
                  f"=== COMMIT: {PR['head_sha']} ===\n\n=== EXIT: 0 ===\n"),
        }

    def leer(self, ruta):
        return self.archivos[ruta]

    def contiene(self, sha):
        return sha in {SHA, BASE}

    def referencia(self, ruta):
        return 90


class Diagnostico(unittest.TestCase):
    def setUp(self):
        self.foto = Foto()
        self.files = self.foto.archivos

    def informe(self, pr=PR):
        return d.informe(self.foto, WP, REPO, pr)

    def cli(self, *args, entrada="", wp=WP, code=0):
        proc = subprocess.run(
            [sys.executable, "-I", "-B", "scripts/diagnostico.py", wp,
             "--repo", REPO, "--revision", BASE, *args],
            text=True, input=entrada, capture_output=True, timeout=15, check=False)
        self.assertEqual(proc.returncode, code, proc.stderr)
        if code == 2:
            self.assertEqual(proc.stdout, "")
            self.assertNotIn("Traceback", proc.stderr)
            self.assertNotIn("texto-privado", proc.stderr)
            return
        return json.loads(proc.stdout)

    def test_pr90_real_y_modo_estricto(self):
        r = self.cli("--pr", entrada=json.dumps(PR))
        self.assertEqual(r, self.cli("--pr", "--estricto", entrada=json.dumps(PR), code=3))
        self.assertEqual(r["revision"], BASE)
        self.assertEqual(r["estado_wp"], "in_review")
        self.assertEqual(r["base_git"], "b9e11f88996050abb5632910904c675327c7b556")
        self.assertIsNone(r["activo"])
        self.assertEqual(r["intento"], "C1")
        self.assertEqual(r["pr"]["numero"], 90)
        self.assertEqual(r["integracion"], "integrada")
        self.assertEqual(r["aceptacion"], "desconocida")
        self.assertEqual(r["pruebas"]["salidas"], 6)
        self.assertEqual(r["pruebas"]["resultado"], "correctas")
        self.assertEqual(r["pruebas"]["revision"], "49a9a1a97de84b9b4a1a20239c2adf3e55837fa8")
        self.assertIn("pruebas_de_otra_revision", r["avisos"])
        self.assertIn("integrada_sin_cierre", r["avisos"])
        self.assertTrue(r["decisiones"])
        self.assertIn("WP-022-coste-por-fase.md", r["contrato"])

    def test_indicio_git_no_demuestra_fusion(self):
        r = self.cli()
        self.assertEqual(r["referencia_git"], 90)
        self.assertEqual(r["integracion"], "desconocida")
        self.assertIsNone(r["pr"])

    def test_abierta_cerrada_y_ajena(self):
        for state, expected in (("open", "abierta"), ("closed", "cerrada_sin_fusion")):
            r = self.informe(dict(PR, state=state, merged=False, merge_commit_sha=SHA))
            self.assertEqual(r["integracion"], expected)
        r = self.informe(dict(PR, merge_commit_sha="b" * 40))
        self.assertEqual(r["integracion"], "fusion_no_acreditada_en_revision")
        self.assertNotIn("integrada_sin_cierre", r["avisos"])

    def test_aceptacion_separada_y_vinculada(self):
        ruta = RUTA + "aceptacion.json"
        ficha = dict(repo=REPO, wp=WP, pr=90, merge=BASE, decision="aceptada")
        self.files[ruta] = json.dumps(ficha)
        self.assertEqual(self.informe()["aceptacion"], "aceptada")
        self.assertEqual(self.informe(None)["aceptacion"], "desconocida")
        for cambio in (dict(merge=SHA), dict(pr=91), dict(wp="WP-023"), dict(repo="otro/repo")):
            self.files[ruta] = json.dumps(dict(ficha, **cambio))
            r = self.informe()
            self.assertEqual(r["aceptacion"], "desconocida")
            self.assertIn("aceptacion_no_vinculada", r["avisos"])

    def test_sin_pruebas_y_sin_active(self):
        del self.files[LOG], self.files[ACTIVO]
        r = self.informe()
        self.assertEqual(r["pruebas"]["resultado"], "desconocidas")
        self.assertIn("falta_active", r["avisos"])

    def test_activo_ya_integrado_y_estado_done_sin_fusion(self):
        self.files[ACTIVO] = WP
        self.assertIn("activa_integrada", self.informe()["avisos"])
        self.files[CONTRATO] = self.files[CONTRATO].replace("in_review", "done")
        r = self.informe(dict(PR, merged=False, state="open", merge_commit_sha=None))
        self.assertIn("cierre_sin_integracion", r["avisos"])
        self.assertIn("activo_terminal", r["avisos"])

    def test_fallo_truncamiento_y_comando_distinto(self):
        original = self.files[LOG]
        for cambio, estado in ((original.replace("EXIT: 0", "EXIT: 1"), "fallidas"),
                               (original.split("=== EXIT")[0], "incompletas"),
                               (original.replace("prueba", "otra"), "incompletas"),
                               (original + original, "incompletas")):
            self.files[LOG] = cambio
            self.assertEqual(self.informe()["pruebas"]["resultado"], estado)

    def test_ciclo_posterior_sin_prueba_no_hereda_verde(self):
        self.files[RUTA + "verificacion-C1.log"] = self.files[LOG]
        self.files[RUTA + "ciclos.md"] = "| C2 | referencia | H1 | fecha | abierto | pendiente | cuota |"
        r = self.informe()
        self.assertEqual(r["intento"], "C2")
        self.assertEqual(r["pruebas"]["resultado"], "desconocidas")
        self.assertIn("ciclo_abierto", r["avisos"])

    def test_pr_incompatible(self):
        for cambio in (dict(repo="otro/repo"), dict(head="wp/WP-0220-otro"),
                       dict(head_repo_full_name="otro/repo"), dict(base="otra"),
                       dict(merged="true"), dict(number=True), dict(state="open"),
                       dict(head_sha="invalido"), dict(merge_commit_sha=None)):
            with self.subTest(cambio=cambio), self.assertRaises(ValueError):
                self.informe(dict(PR, **cambio))

    def test_contratos_y_estados_ambiguos(self):
        for ruta, valor in [(ACTIVO, "WP-022\nWP-021"), (CONTRATO, self.files[CONTRATO].replace(
                "in_review", "done\nestado: draft")), ("work-packages/WP-022-otra.md", "otro")]:
            with patch.dict(self.files, {ruta: valor}), self.assertRaises(ValueError):
                self.informe()

    def test_entrada_invalida_no_se_refleja(self):
        self.cli(wp="../WP-022", code=2)
        self.cli("--pr", entrada="{texto-privado", code=2)
        self.cli("--pr", entrada='{"number":90,' + json.dumps(PR)[1:], code=2)
        self.cli("--pr", entrada=" " * 65537 + json.dumps(PR), code=2)

    def test_git_rechaza_enlace_sin_leer_su_destino(self):
        foto = d.Git(BASE, WP)
        foto.archivos[ACTIVO] = ("120000", SHA)
        with patch.object(d, "git", side_effect=AssertionError("leyó el enlace")):
            with self.assertRaises(ValueError):
                foto.leer(ACTIVO)

    def test_entrega_conciliada_sin_avisos(self):
        self.files[CONTRATO] = self.files[CONTRATO].replace("in_review", "done")
        self.files[RUTA + "aceptacion.json"] = json.dumps(
            dict(repo=REPO, wp=WP, pr=90, merge=BASE, decision="aceptada"))
        r = self.informe()
        self.assertEqual(r["avisos"], [])
        self.assertEqual(r["decisiones"], [])
        self.assertEqual(r["pruebas"]["resultado"], "correctas")

    def test_contrato_de_otro_wp_y_revision_invalida(self):
        self.files[CONTRATO] = self.files[CONTRATO].replace(WP, "WP-023")
        with self.assertRaises(ValueError):
            self.informe()
        self.cli("--revision", "main", code=2)

    def test_sin_pr_en_git_y_base_desconocida(self):
        self.files[CONTRATO] = self.files[CONTRATO].replace("base_git: " + SHA, "")
        with patch.object(self.foto, "referencia", return_value=None):
            r = self.informe(None)
        self.assertIsNone(r["referencia_git"])
        self.assertIn("base_sin_acreditar", r["avisos"])
        self.assertEqual(r["integracion"], "desconocida")

    def test_marcadores_incoherentes(self):
        self.files[LOG] = self.files[LOG].replace("=== COMMIT:", "=== COMMIT: invalido")
        self.assertEqual(self.informe()["pruebas"]["resultado"], "incompletas")

    def test_c2_con_o_sin_barras_exteriores(self):
        self.files[RUTA + "verificacion-C1.log"] = self.files[LOG]
        fila = "C2 | referencia | H1 | fecha | abierto | pendiente | cuota"
        for inicio, fin in [("", ""), ("| ", ""), ("", " |"), ("| ", " |")]:
            with self.subTest(inicio=inicio, fin=fin):
                self.files[RUTA + "ciclos.md"] = "  " + inicio + fila + fin
                r = self.informe()
                self.assertEqual(r["intento"], "C2")
                self.assertEqual(r["pruebas"]["resultado"], "desconocidas")
                self.assertIn("ciclo_abierto", r["avisos"])

    def test_opciones_repetidas_en_ambos_ordenes(self):
        for opcion, valor in [("--repo", "otro/repo"), ("--revision", "main")]:
            for antes in (True, False):
                normal = ["--repo", REPO, "--revision", BASE]
                extra = [opcion, valor]
                args = extra + normal if antes else normal + extra
                with self.subTest(args=args):
                    proc = subprocess.run(
                        [sys.executable, "-I", "-B", "scripts/diagnostico.py", WP, *args],
                        capture_output=True, timeout=15, check=False)
                    self.assertEqual(proc.returncode, 2)
                    self.assertEqual(proc.stdout, b"")

    def test_c2_truncado_rechaza_el_informe_aunque_c1_sea_correcto(self):
        self.files[RUTA + "verificacion-C1.log"] = self.files[LOG]
        self.assertEqual(self.informe()["pruebas"]["resultado"], "correctas")
        for fila in ("| C2 |", "| C2", "C2 |", "C2", "| C2 | dato |", "C2 | dato | H1 | fecha"):
            self.files[RUTA + "ciclos.md"] = fila
            with self.subTest(fila=fila), self.assertRaises(ValueError):
                self.informe()
