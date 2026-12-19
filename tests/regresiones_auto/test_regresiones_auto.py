"""Contrato de WP-032, históricos reales y variaciones solo en memoria."""
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path("scripts").resolve()))
import regresiones_auto as auto  # noqa: E402

EJEMPLO = Path("docs/manual/ejemplos/regresiones-auto.json").read_bytes()
CAMBIO = json.loads(EJEMPLO)
DUP = "scripts/duplicaciones.py"
DESC = "scripts/descubrir.py"
DIA = "scripts/diagnostico.py"


class Automaticas(unittest.TestCase):
    def cli(self, datos=EJEMPLO, modo="plan", codigo=0, wp="WP-032"):
        bruto = datos if isinstance(datos, bytes) else json.dumps(datos).encode()
        proc = subprocess.run([sys.executable, "-I", "-B", "scripts/regresiones_auto.py", wp, modo],
                              input=bruto, capture_output=True, timeout=30, check=False)
        self.assertNotIn(b"PRIVADO", proc.stdout + proc.stderr)
        self.assertNotIn(b"Traceback", proc.stdout + proc.stderr)
        self.assertEqual(proc.returncode, codigo, proc.stderr)
        if codigo == 2:
            self.assertEqual(proc.stdout, b"")
            return
        return json.loads(proc.stdout)

    def plan(self, *rutas, riesgo="bajo"):
        return auto.informe(dict(CAMBIO, cambios=list(rutas), riesgo=riesgo), "plan")

    def test_incorporacion_desde_dos_ciclos_reales(self):
        plan = self.plan(DESC)
        self.assertEqual(len(plan["altas"]), 3)
        self.assertEqual({c["id"] for c in plan["casos"]}, {c["id"] for c in plan["altas"]})
        self.assertEqual(sorted(c["variantes_fallidas"] for c in plan["altas"]), [2, 2, 4])
        for alta in plan["altas"]:
            self.assertRegex(alta["antes"], "^[a-f0-9]{40}$")
            self.assertRegex(alta["despues"], "^[a-f0-9]{40}$")
            self.assertNotEqual(alta["antes"], alta["despues"])
            self.assertIn(alta["fuente"], ("WP-029/C1", "WP-031/C1"))

    def test_cambio_posterior_solo_detector(self):
        plan = self.cli()
        real = self.cli(modo="ejecutar")
        self.assertEqual((plan["estado"], real["estado"]), ("plan", "correcta"))
        self.assertEqual(len(plan["casos"]), 1)
        caso, = real["casos"]
        self.assertEqual(caso["fuente"], "WP-031/C1")
        self.assertEqual(caso["prueba"], "test_c1_arbol_valido_pero_modulo_no_compilable")
        self.assertEqual(caso["estado"], "correcta")
        self.assertEqual(caso["id"], plan["casos"][0]["id"])
        self.assertEqual(len(plan["excluidas"]), 52)
        self.assertEqual(len(plan["interfaz_aparte"]), 5)

    def test_plan_nunca_carga_ni_ejecuta(self):
        with patch.object(auto.r, "cargar_clase") as cargar, patch.object(auto.r, "ejecutar") as ejecutar:
            p = self.plan(DIA, riesgo="alto")
            self.assertEqual(len(p["casos"]), 53)
            self.assertTrue(all(c["estado"] == "prevista" for c in p["casos"]))
            cargar.assert_not_called()
            ejecutar.assert_not_called()

    def test_riesgo_union_y_motivos(self):
        planes = [self.plan(DIA, riesgo=n) for n in ("bajo", "medio", "alto")]
        ids = [{c["id"] for c in p["casos"]} for p in planes]
        self.assertEqual(list(map(len, ids)), [8, 20, 53])
        self.assertTrue(ids[0] < ids[1] < ids[2])
        for plan, elegidas in zip(planes, ids):
            self.assertTrue(all(c["motivo"] for c in plan["casos"] + plan["excluidas"]))
            self.assertEqual(len(elegidas | {c["id"] for c in plan["excluidas"]}), 53)
        self.assertEqual(self.plan(DUP, DESC)["casos"], self.plan(DESC)["casos"])
        self.assertEqual(self.plan(DUP, DIA), self.plan(DIA, DUP))

    def test_sin_cobertura_no_aprueba_ni_carga_una_ruta(self):
        for modo in ("plan", "ejecutar"):
            for rutas in (["scripts/PRIVADO.py"], [DUP, "scripts/PRIVADO.py"], ["scripts/casos_interfaz.py"]):
                with self.subTest(modo=modo, rutas=rutas):
                    p = self.cli(dict(CAMBIO, cambios=rutas), modo, 1)
                    self.assertTrue(p["sin_cobertura"])
                    self.assertEqual(p["estado"], "incompleta_o_fallida")
                    self.assertEqual(len(p["casos"]), len(rutas) - 1)

    def test_mismo_catalogo_bajo_y_medio(self):
        for n, esperado in (("bajo", 4), ("medio", 12)):
            p = self.plan("scripts/coste_fases.py", riesgo=n)
            self.assertEqual(len(p["casos"]), esperado)
            self.assertTrue(all(c["id"].startswith("COS-") for c in p["casos"]))

    def test_resultados_no_correctos_visibles(self):
        for estado in ("omitida", "fallo", "error"):
            with patch.object(auto.r, "ejecutar_prueba", return_value=estado):
                p = auto.informe(CAMBIO, "ejecutar")
                self.assertEqual(p["estado"], "incompleta_o_fallida")
                self.assertEqual(p["casos"][0]["estado"], estado)
                self.assertEqual(p["pendientes"], [p["casos"][0]["id"]])

    def test_ausencia_y_adulteracion_de_fuente(self):
        original = Path.read_bytes
        for nombre in ("ciclos.md", "regresion-previa-C1.log", "verificacion-C1.log", "test_duplicaciones.py"):
            def alterar(path):
                return original(path) + b"PRIVADO" if path.name == nombre else original(path)

            with patch.object(Path, "read_bytes", alterar), self.assertRaises(ValueError):
                self.plan(DUP)
        with patch.object(Path, "read_bytes", side_effect=FileNotFoundError), self.assertRaises(OSError):
            self.plan(DUP)

    def test_no_basta_un_nombre_o_una_evidencia_parcial(self):
        original = auto.r.metodos

        def inventario(area, *args, **kwargs):
            metodos = original(area, *args, **kwargs)
            return metodos | {"test_c1_inventado"} if area == "duplicaciones" else metodos

        with patch.object(auto.r, "metodos", inventario), self.assertRaises(ValueError):
            self.plan(DUP)
        with patch.object(auto, "leer_fijado", return_value="=== EXIT: 0 ==="), self.assertRaises(ValueError):
            self.plan(DUP)

    def test_identidad_formato_tamano_y_claves(self):
        for entrada in (dict(CAMBIO, wp="WP-033"), dict(CAMBIO, version=True), dict(CAMBIO, version=1.0),
                        dict(CAMBIO, riesgo="otro"), dict(CAMBIO, modulo="PRIVADO"), b"[" * 1500,
                        EJEMPLO.replace(b'"version": 1', b'"version": 1, "version": 1'),
                        b"\xff", EJEMPLO + b" " * 65536, [], None):
            self.cli(entrada, codigo=2)
        self.cli(wp="PRIVADO", codigo=2)
        self.cli(modo="PRIVADO", codigo=2)

    def test_rutas_ambiguas_o_no_validas(self):
        for rutas in ([], [DUP, DUP], [DUP, DUP.upper()], ["./" + DUP], ["scripts//a.py"],
                      ["../PRIVADO.py"], ["/PRIVADO"], [1], DUP, ["a\\b.py"], ["a\nb.py"],
                      ["scripts/a.py"] * 101):
            self.cli(dict(CAMBIO, cambios=rutas), codigo=2)


if __name__ == "__main__":
    unittest.main()
