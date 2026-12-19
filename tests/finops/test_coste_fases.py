"""Aceptación de WP-022 desde la CLI. Solo datos sintéticos."""
import json
import subprocess
import sys
import unittest
from decimal import Decimal
from pathlib import Path


class CosteFases(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path("docs/manual/ejemplos/coste-fases.json").read_text())
        self.first = self.data["eventos"][0]

    def cli(self, *args, raw=None, code=0):
        proc = subprocess.run(
            [sys.executable, "-I", "-B", "scripts/coste_fases.py", "WP-900", *args],
            input=json.dumps(self.data) if raw is None else raw,
            text=True, capture_output=True, timeout=15, check=False,
        )
        self.assertEqual(proc.returncode, code, proc.stderr)
        if code == 2:
            self.assertEqual(proc.stdout, "")
            self.assertNotIn("Traceback", proc.stderr)
            self.assertNotIn("texto-privado", proc.stderr)
            return
        return json.loads(proc.stdout)

    def test_historial_acumulado_y_grupos(self):
        r = self.cli()
        self.assertEqual(Decimal(r["total"]["usd_total"]), Decimal(".40"))
        self.assertEqual(Decimal(r["total"]["eur_total"]), Decimal(".32"))
        self.assertEqual(r["total"]["tokens_conocidos"], 77000)
        self.assertEqual([Decimal(x["usd_conocido"]) for x in r["pasos"]],
                         list(map(Decimal, [".02", ".10", ".20", ".25", ".30", ".40"])))
        self.assertEqual(r["pasos"][2]["resultado"], "fallo")
        self.assertEqual(r["pasos"][3]["ciclo"], 1)
        for group, key, amount in (("fase", "implementacion", ".15"),
                                   ("capa", "interfaz", ".30"), ("modelo", "experto", ".18")):
            item = r["por_" + group][key]
            self.assertEqual(Decimal(item["usd_total"]), Decimal(amount))
            self.assertEqual(item["fallos"], 1 if group != "modelo" else 0)

    def test_perfiles_cambian_prevision_sin_tocar_historia(self):
        r = self.cli("--perfil", "ahorro")
        self.assertEqual(r["perfil"], "ahorro")
        self.assertEqual(set(r["simulaciones_usd"]), {"ahorro", "equilibrado", "intensivo"})
        self.assertEqual(Decimal(r["simulaciones_usd"]["equilibrado"]), Decimal(".2192"))
        self.assertLess(Decimal(r["simulaciones_usd"]["ahorro"]), Decimal(".2192"))
        self.assertGreater(Decimal(r["simulaciones_usd"]["intensivo"]), Decimal(".2192"))
        self.data["perfiles"]["ahorro"]["plan"] = "experto"
        self.data["perfil"] = "ahorro"
        alt = self.cli()
        self.assertEqual(alt["plan"]["plan"]["modelo"], "experto")
        for fase in ["revision_plan", "revision_final"]:
            self.assertTrue(alt["plan"][fase]["solo_lectura"])
        self.assertEqual(alt["total"], r["total"])
        self.assertNotEqual(alt["simulaciones_usd"]["ahorro"], r["simulaciones_usd"]["ahorro"])

    def test_importe_ausente_no_se_sustituye_por_estimacion(self):
        self.first["usd"] = None
        r = self.cli(code=3)
        self.assertEqual(r["estado"], "incompleto")
        self.assertIsNone(r["total"]["usd_total"])
        self.assertIsNone(r["pasos"][-1]["usd_total"])
        self.assertEqual(Decimal(r["total"]["usd_conocido"]), Decimal(".38"))
        self.assertIsNotNone(r["simulaciones_usd"]["ahorro"])
        self.assertIsNone(r["por_fase"]["plan"]["eur_total"])

    def test_sin_eventos_no_es_gratis(self):
        self.data["eventos"] = []
        r = self.cli(code=3)
        self.assertIsNone(r["total"]["usd_total"])
        self.assertIsNone(r["simulaciones_usd"]["equilibrado"])

    def test_sin_tipo_de_cambio(self):
        self.data["usd_por_eur"] = None
        r = self.cli(code=3)
        self.assertIsNone(r["total"]["eur_total"])
        self.assertEqual(Decimal(r["total"]["usd_total"]), Decimal(".40"))

    def test_sin_tokens_o_precio_no_inventa_simulacion(self):
        self.data["tarifas"].pop("experto")
        r = self.cli()
        self.assertIsNone(r["simulaciones_usd"]["equilibrado"])
        self.assertIsNotNone(r["simulaciones_usd"]["ahorro"])
        self.first["tokens"] = None
        r = self.cli()
        self.assertIsNone(r["simulaciones_usd"]["ahorro"])
        self.assertEqual(r["total"]["sin_tokens"], 1)

    def test_reserva_limite_exacto_y_exceso_incluso_si_falta_coste(self):
        self.data["presupuesto_eur"] = "0.42"
        self.assertEqual(self.cli()["estado"], "dentro")
        self.data["presupuesto_eur"] = "0.41999999"
        self.assertEqual(self.cli(code=3)["estado"], "exceso")
        self.first["usd"] = None
        self.data["presupuesto_eur"] = "0.20"
        self.assertEqual(self.cli(code=3)["estado"], "exceso")

    def test_identidad_y_perfil(self):
        self.cli("--perfil", "inexistente", code=2)
        self.data["wp"] = "WP-901"
        self.cli(code=2)
        self.data["wp"] = "WP-900"
        del self.data["perfiles"]["ahorro"]["qa"]
        self.cli(code=2)

    def test_duplicados_y_esquema_cerrado(self):
        self.data["eventos"].append(self.first)
        self.cli(code=2)
        self.data["eventos"].pop()
        self.first["prompt"] = "texto-privado"
        self.cli(code=2)
        self.cli(raw='{"wp":"WP-900",' + json.dumps(self.data)[1:], code=2)
        self.cli(raw="{texto-privado", code=2)
        self.cli(raw="NaN", code=2)

    def test_valores_invalidos(self):
        for obj, key, value in [
            (self.data, "usd_por_eur", "0"), (self.data, "reserva_eur", "-1"),
            (self.first, "usd", "1e25"), (self.first, "usd", False),
            (self.first, "fase", "otra"), (self.first, "ciclo", 3),
            (self.first["tokens"], "entrada", True), (self.first["tokens"], "cache", 10001),
            (self.first["tokens"], "salida", -1), (self.first["tokens"], "razonamiento", 1001),
            (self.data["tarifas"], "medio", ["2", "-1", "3"]),
        ]:
            with self.subTest(key=key, value=value):
                original = obj[key]
                obj[key] = value
                self.cli(code=2)
                obj[key] = original

    def test_contexto_largo_no_se_cotiza_como_corto(self):
        self.first["tokens"]["entrada"] = 272001
        self.assertIsNone(self.cli()["simulaciones_usd"]["equilibrado"])

    def test_clave_wp_repetida_como_unica_diferencia(self):
        valido = json.dumps(self.data)
        self.assertEqual(self.cli(raw=valido)["wp"], "WP-900")
        clave = '"wp": "WP-900"'
        self.assertEqual(valido.count(clave), 1)
        repetido = valido.replace(clave, clave + ", " + clave, 1)
        self.assertEqual(json.loads(repetido), self.data)
        self.cli(raw=repetido, code=2)
