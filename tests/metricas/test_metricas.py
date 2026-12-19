"""Aceptación de WP-034 con series fijadas antes de la implementación."""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path("scripts").resolve()))
import metricas as m  # noqa: E402

EJEMPLO = Path("docs/manual/ejemplos/metricas.json").read_bytes()
REAL = Path("evidence/WP-034/entregas.json").read_bytes()


class Metricas(unittest.TestCase):
    def setUp(self):
        self.datos = json.loads(EJEMPLO)

    def cli(self, entrada, args=("WP-034",), codigo=0):
        bruto = entrada if isinstance(entrada, bytes) else json.dumps(entrada).encode()
        proc = subprocess.run([sys.executable, "-I", "-B", "scripts/metricas.py", *args],
                              input=bruto, capture_output=True, timeout=15, check=False)
        self.assertNotIn(b"PRIVADO", proc.stderr + proc.stdout)
        self.assertNotIn(b"Traceback", proc.stderr + proc.stdout)
        self.assertEqual(proc.returncode, codigo, proc.stderr)
        if codigo == 2:
            self.assertTrue(proc.stderr)
            self.assertFalse(proc.stdout)
            return
        self.assertFalse(proc.stderr)
        return json.loads(proc.stdout)

    def test_seis_entregas_sin_ahorro_inventado(self):
        p = self.cli(REAL)
        self.assertEqual(p["origen"], "observado")
        self.assertTrue(p["comparables"])
        self.assertIsNone(p["ahorro_atribuible"])
        for grupo, causas, usos, tasa in (("referencia", 2, 5, "100"), ("actual", 1, 4, "80")):
            g = p[grupo]
            self.assertEqual((g["entregas"], g["aceptadas"], g["ciclos"]), (3, 0, 1))
            self.assertEqual((g["causas"], g["recurrentes"], g["wp_con_recurrencia"]), (causas, 0, 0))
            self.assertEqual((g["oportunidades"], g["reutilizadas"], g["reutilizacion_pct"]), (5, usos, tasa))
            for medida in ("minutos", "tokens", "usd"):
                self.assertEqual(g[medida]["con_datos"], 0)
                self.assertIsNone(g[medida]["total"])
                self.assertIsNone(p["diferencias"][medida])

    def test_reaparicion_previa_entre_grupos_y_en_el_mismo_grupo(self):
        self.datos["actual"][1].update(causas=["ERR-002", "ERR-003"], ciclos=1)
        p = self.cli(self.datos)
        self.assertEqual(p["referencia"]["recurrentes"], 1)
        self.assertEqual(p["actual"]["recurrentes"], 3)
        self.assertEqual(p["actual"]["wp_con_recurrencia"], 2)
        self.assertEqual(p["actual"]["recurrencia_pct"], "100")
        self.assertEqual(p["actual"]["por_wp"][0]["recurrentes"], ["ERR-002"])

    def test_revertida_cuenta_consumo_pero_no_entrega_aceptada(self):
        p = self.cli(EJEMPLO)
        self.assertEqual(p["origen"], "sintetico")
        self.assertIsNone(p["ahorro_atribuible"])
        self.assertEqual((p["referencia"]["aceptadas"], p["referencia"]["revertidas"]), (2, 1))
        self.assertEqual(p["referencia"]["usd"]["total"], "10")
        self.assertEqual(p["referencia"]["usd"]["por_aceptada"], "5")
        self.assertEqual(p["diferencias"]["minutos"], {"cambio": "-15", "porcentaje": "-25"})
        self.assertEqual(p["diferencias"]["tokens"], {"cambio": "100", "porcentaje": "10"})
        self.assertEqual(p["diferencias"]["usd"], {"cambio": "0", "porcentaje": "0"})

    def test_cero_y_precision_decimal(self):
        for fila in self.datos["referencia"]:
            fila.update(usd="0", oportunidades={}, minutos=0)
        for fila in self.datos["actual"]:
            fila["usd"] = "0.000000000001"
        p = self.cli(self.datos)
        self.assertIsNone(p["referencia"]["reutilizacion_pct"])
        self.assertEqual(p["diferencias"]["usd"], {"cambio": "0.000000000001", "porcentaje": None})
        self.assertEqual(p["referencia"]["minutos"]["total"], "0")
        self.assertIsNone(p["diferencias"]["minutos"]["porcentaje"])

    def test_cobertura_parcial_independiente_por_medida(self):
        self.datos["actual"][0].update(minutos=None, estado_coste="estimado")
        p = self.cli(self.datos)
        self.assertEqual(p["actual"]["minutos"]["con_datos"], 1)
        self.assertIsNone(p["actual"]["minutos"]["total"])
        self.assertEqual(p["actual"]["usd"]["estimadas"], 1)
        self.assertIsNone(p["diferencias"]["minutos"])
        self.assertIsNone(p["diferencias"]["usd"])
        self.assertEqual(p["diferencias"]["tokens"]["cambio"], "100")

    def test_historial_incompleto_y_oportunidades_desconocidas(self):
        self.datos["referencia"][0].update(causas=None, oportunidades=None)
        p = self.cli(self.datos)
        self.assertIsNone(p["referencia"]["reutilizacion_pct"])
        self.assertIsNone(p["referencia"]["recurrentes"])
        self.assertIsNone(p["actual"]["recurrencia_pct"])
        self.assertEqual(p["actual"]["reutilizacion_pct"], "100")

    def test_sin_aceptacion_o_grupo_no_comparable(self):
        for cambio in ({"riesgo": "bajo"}, {"familia": "otra"}, {"alcance": "lote"},
                       {"estado": "integrado"}):
            datos = copy.deepcopy(self.datos)
            datos["actual"][0].update(cambio)
            p = self.cli(datos)
            self.assertEqual(p["comparables"], "estado" in cambio)
            self.assertTrue(all(v is None for v in p["diferencias"].values()))
        for fila in self.datos["actual"]:
            fila["estado"] = "revertido"
        self.assertIsNone(self.cli(self.datos)["actual"]["minutos"]["por_aceptada"])

    def test_no_confunde_ciclos_con_errores_ni_con_avisos(self):
        p = m.informe(self.datos, "WP-034")
        self.assertEqual(p["referencia"]["ciclos"], 2)
        self.assertEqual(p["referencia"]["causas"], 3)
        self.assertEqual(p["referencia"]["recurrentes"], 1)
        self.assertEqual(p["actual"]["recurrencia_pct"], "50")

    def test_sin_referencia_duplicados_y_orden(self):
        for grupo in ("referencia", "actual"):
            self.cli(dict(self.datos, **{grupo: []}), codigo=2)
            self.cli(dict(self.datos, **{grupo: self.datos[grupo][::-1]}), codigo=2)
        self.cli(dict(self.datos, antecedentes=["ERR-001", "ERR-001"]), codigo=2)
        self.cli(dict(self.datos, referencia=self.datos["actual"]), codigo=2)
        self.cli(dict(self.datos, actual=self.datos["referencia"][:1]), codigo=2)

    def test_rechaza_valores_incompatibles_incluso_si_faltan_otros(self):
        for cambio in ({"usd": "-1", "tokens": None}, {"usd": 0.1}, {"usd": "NaN"},
                       {"usd": None}, {"estado_coste": "no_disponible"}, {"origen": "observado"},
                       {"wp": "WP-903"}, {"minutos": True}, {"tokens": 1.5}, {"tokens": -1},
                       {"ciclos": False}, {"estado": "PRIVADO"}, {"causas": ["ERR-001"] * 2},
                       {"oportunidades": {"OP-001": 1}}, {"causas": ["PRIVADO"]}, {"otro": None}):
            datos = copy.deepcopy(self.datos)
            datos["actual"][0].update(cambio)
            with self.subTest(cambio=cambio), self.assertRaises((ValueError, TypeError)):
                m.informe(datos, "WP-034")

    def test_no_usa_hallazgos_futuros_como_antecedentes(self):
        self.cli(dict(self.datos, antecedentes=["WP-901-H1"]), codigo=2)
        self.datos["referencia"][0]["causas"] = ["WP-902-H1"]
        self.cli(self.datos, codigo=2)
        self.datos["referencia"][0]["causas"] = ["WP-900-H1"]
        self.cli(self.datos, codigo=2)
        self.datos["antecedentes"] = ["WP-900-H1"]
        self.assertEqual(self.cli(self.datos)["referencia"]["recurrentes"], 1)

    def test_entrada_acotada_sin_eco(self):
        for dato in (dict(self.datos, version=True), dict(self.datos, version=1.0), None, [],
                     EJEMPLO.replace(b'"version": 1', b'"version": 1, "version": 1'),
                     EJEMPLO.replace(b'"OP-001": true', b'"OP-001": true, "OP-001": true', 1),
                     b"[" * 1500, EJEMPLO + b" " * 65536, b"PRIVADO", b"\xff"):
            self.cli(dato, codigo=2)
        for args in ((), ("WP-035",), ("WP-034", "WP-034"), ("PRIVADO",)):
            self.cli(EJEMPLO, args=args, codigo=2)


if __name__ == "__main__":
    unittest.main()
