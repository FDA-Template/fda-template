"""Aceptación de WP-024 a través de stdin y stdout, sin proveedores."""
import hashlib
import json
import subprocess
import sys
import unittest
from decimal import Decimal
from pathlib import Path


def lineas(*filas):
    return "".join(json.dumps(f) + "\n" for f in filas)


class Captura(unittest.TestCase):
    def setUp(self):
        self.control = json.loads(Path("docs/manual/ejemplos/control-uso.json").read_text())
        self.inicio = [{"type": "thread.started", "thread_id": "privado-123"},
                       {"type": "turn.started"},
                       {"type": "item.completed", "item": {"text": "privado-123"}}]
        self.uso = dict(input_tokens=10000, cached_input_tokens=2000,
                        output_tokens=1000, reasoning_output_tokens=200)
        self.fin = {"type": "turn.completed", "usage": self.uso}
        self.codex = ["codex", "--id", "plan-1", "--fase", "plan", "--capa", "negocio",
                      "--version-cli", "0.167.0", "--modelo", "base"]
        self.claude = ["claude", "--id", "revision-1", "--fase", "revision_final",
                       "--capa", "negocio", "--version-cli", "2.1.272", "--nueva", "--ciclo", "1"]
        self.result = dict(
            type="result", subtype="error_max_budget_usd", is_error=True, num_turns=3,
            total_cost_usd=0.25, result="privado-123", session_id="privado-claude",
            duration_ms=935, usage={"input_tokens": 999999},
            modelUsage={"uno": dict(inputTokens=10, outputTokens=5, cacheReadInputTokens=50,
                                    cacheCreationInputTokens=20, costUSD=0.20),
                        "dos": dict(inputTokens=7, outputTokens=8, cacheReadInputTokens=0,
                                    cacheCreationInputTokens=0, costUSD=0.05)})

    def cli(self, args, data, code=0):
        proc = subprocess.run(
            [sys.executable, "-I", "-B", "scripts/captura_uso.py", "WP-900", *args],
            input=data, text=True, capture_output=True, timeout=15, check=False)
        self.assertNotIn("privado", proc.stdout + proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertEqual(proc.returncode, code, proc.stderr)
        if code == 2:
            self.assertEqual(proc.stdout, "")
            return
        return json.loads(proc.stdout)

    def plan(self):
        return self.cli(self.codex, lineas(*self.inicio, self.fin))

    def revision(self):
        return self.cli(self.claude, json.dumps(self.result))

    def resumen(self, *filas, code=0, estricto=False):
        args = ["resumen", "--estricto"] if estricto else ["resumen"]
        return self.cli(args, lineas(self.control, *filas), code)

    def test_codex_saneado_y_estimacion_sin_doble_conteo(self):
        p = self.plan()
        self.assertEqual(p["sesion_sha256"], hashlib.sha256(b"privado-123").hexdigest())
        self.assertEqual(p["modelos"]["base"]["razonamiento"], 200)
        self.assertIsNone(p["usd"])
        r = self.resumen(p)
        self.assertEqual(r["total"]["tokens_conocidos"], 11000)
        self.assertEqual(Decimal(r["por_modelo"]["base"]["usd_estimado"]), Decimal(".0112"))
        self.assertIsNone(r["total"]["usd_total"])
        self.assertIsNone(r["minutos_humanos"])
        self.assertIsNone(r["usd_por_entrega_aceptada"])
        self.assertEqual(r["faltan"], ["revision-1"])

    def test_claude_error_subagentes_y_conciliacion(self):
        c = self.revision()
        self.assertEqual(c["resultado"], "fallo")
        self.assertEqual(c["turnos"], 3)
        self.assertEqual(c["ciclo"], 1)
        self.assertEqual(c["duracion_ms"], 935)
        self.control.update(ids=["revision-1"], usd_referencia="0.25", usd_por_eur="1.25",
                            aceptada=True, minutos_humanos=6)
        r = self.resumen(c, estricto=True)
        self.assertEqual(r["total"]["llamadas"], 1)
        self.assertEqual(r["total"]["fallos"], 1)
        self.assertEqual(r["total"]["tokens_conocidos"], 100)
        self.assertEqual(Decimal(r["total"]["usd_total"]), Decimal(".25"))
        self.assertEqual(Decimal(r["total"]["eur_total"]), Decimal(".20"))
        self.assertEqual(r["conciliacion"], "coincide")
        self.assertEqual(Decimal(r["usd_por_entrega_aceptada"]), Decimal(".25"))
        self.assertEqual(r["minutos_humanos"], 6)

    def test_mezcla_y_acumulados(self):
        r = self.resumen(self.plan(), self.revision(), estricto=True, code=3)
        self.assertEqual(r["total"]["llamadas"], 2)
        self.assertEqual(r["por_capa"]["negocio"]["tokens_conocidos"], 11100)
        self.assertEqual(r["por_fase"]["plan"]["tokens_conocidos"], 11000)
        self.assertEqual(Decimal(r["por_modelo"]["uno"]["usd_total"]), Decimal(".20"))
        self.assertEqual(Decimal(r["pasos"][-1]["usd_conocido"]), Decimal(".25"))
        self.assertEqual(r["total"]["sin_importe"], 1)
        self.assertIsNone(r["total"]["usd_total"])

    def test_codex_fallo_y_flujo_sin_final(self):
        f = self.cli(self.codex, lineas(*self.inicio, {"type": "turn.failed", "usage": self.uso}))
        self.assertEqual(f["resultado"], "fallo")
        self.assertEqual(self.resumen(f)["total"]["tokens_conocidos"], 11000)
        for data in ("", lineas(*self.inicio), lineas(*self.inicio, {"type": "turn.failed"})):
            p = self.cli(self.codex, data)
            self.assertNotEqual(p["resultado"], "ok")
            self.assertEqual(self.resumen(p)["total"]["sin_tokens"], 1)
        self.cli(self.codex, lineas(*self.inicio) + '{"type":"privado', 2)
        self.cli(self.codex, lineas(*self.inicio, self.fin, self.fin), 2)

    def test_falta_cache_y_coste_no_atribuible(self):
        del self.result["modelUsage"]["uno"]["cacheReadInputTokens"]
        r = self.resumen(self.revision(), estricto=True, code=3)
        self.assertEqual(r["total"]["sin_tokens"], 1)
        self.assertEqual(Decimal(r["total"]["usd_conocido"]), Decimal(".25"))
        del self.result["modelUsage"]
        r = self.resumen(self.revision())
        self.assertEqual(Decimal(r["por_modelo"]["sin_desglose"]["usd_total"]), Decimal(".25"))
        self.assertEqual(r["total"]["sin_tokens"], 1)

    def test_fuente_divergente_y_modelos_no_cuadran(self):
        self.control.update(ids=["revision-1"], usd_referencia="0.26")
        r = self.resumen(self.revision(), estricto=True, code=3)
        self.assertEqual(r["conciliacion"], "difiere")
        self.assertIsNone(r["usd_por_entrega_aceptada"])
        self.result["modelUsage"]["uno"]["costUSD"] = .50
        r = self.resumen(self.revision(), estricto=True, code=3)
        self.assertIn("descuadre_modelos", r["avisos"])
        self.assertEqual(Decimal(r["total"]["usd_total"]), Decimal(".25"))

    def test_duplicados_y_wp_ajeno(self):
        p = self.plan()
        self.resumen(p, p, code=2)
        self.resumen(dict(p, wp="WP-901"), code=2)
        self.resumen(dict(p, id="no-inventariado"), code=2)
        self.resumen(dict(p, texto="privado"), code=2)
        self.resumen(p, dict(p, id="revision-1"), code=2)
        self.control["ids"] = ["plan-1", "plan-1"]
        self.resumen(p, code=2)

    def test_validacion_de_la_entrada(self):
        for k, v in (("input_tokens", True), ("cached_input_tokens", 10001),
                     ("output_tokens", -1), ("reasoning_output_tokens", 1001)):
            with self.subTest(k=k):
                self.cli(self.codex, lineas(*self.inicio, dict(self.fin, usage=dict(self.uso, **{k: v}))), 2)
        self.cli(self.claude, json.dumps(dict(self.result, total_cost_usd=-1)), 2)
        self.cli(self.claude, '{"type":"result",' + json.dumps(self.result)[1:], 2)
        self.cli(self.claude, json.dumps(dict(self.result, total_cost_usd=float("nan"))), 2)
        self.cli(self.claude + ["--fase", "plan"], json.dumps(self.result), 2)
        self.cli([x for x in self.claude if x != "--nueva"], json.dumps(self.result), 2)

    def test_tarifa_ausente_y_contexto_largo(self):
        self.uso["input_tokens"] = 272001
        self.assertIsNone(self.resumen(self.plan())["total"]["usd_estimado"])
        self.uso["input_tokens"] = 10000
        self.control["tarifas"] = {}
        self.assertIsNone(self.resumen(self.plan())["total"]["usd_estimado"])

    def test_extracto_historico_real(self):
        original = Path("evidence/WP-018/cost-f1.json").read_bytes()
        self.assertEqual(hashlib.sha256(original).hexdigest(),
                         "038cbf09095c0a7df4a5d8412a66672ce9192cfd34480271ba62b948246e181b")
        p = subprocess.run([sys.executable, "-I", "-B", "tests/finops/reproducir_f1.py", "WP-018"],
                           input=original, capture_output=True, timeout=15, check=True)
        r = json.loads(p.stdout)
        self.assertEqual(r["conciliacion"], "coincide")
        self.assertEqual(r["total"]["llamadas"], 2)
        self.assertEqual(r["total"]["fallos"], 1)
        self.assertEqual(r["total"]["sin_tokens"], 1)
        self.assertEqual(Decimal(r["total"]["usd_total"]), Decimal("5.6754402"))
        self.assertEqual(Decimal(r["por_modelo"]["claude-sonnet-5"]["usd_total"]), Decimal("5.6693732"))
        self.assertIsNone(r["usd_por_entrega_aceptada"])

    def test_cruce_y_modelo_observado(self):
        self.fin["model"] = "otro"
        data = lineas(*self.inicio, self.fin)
        self.cli(self.codex, data, 2)
        p = self.cli(self.codex[:-2], data)
        r = self.resumen(p, self.revision())
        cruce = {(x["fase"], x["capa"], x["modelo"]): x for x in r["por_fase_capa_modelo"]}
        self.assertEqual(cruce["plan", "negocio", "otro"]["tokens_conocidos"], 11000)
        self.assertEqual(cruce["revision_final", "negocio", "dos"]["tokens_conocidos"], 15)

    def test_precio_no_identificado_no_equivale_a_cero(self):
        self.result["modelUsage"]["uno"]["costBasis"] = "unknown"
        self.control.update(ids=["revision-1"], usd_referencia="0.25")
        registro = self.revision()
        self.assertEqual(Decimal(registro["usd"]), Decimal(".25"))
        informe = self.resumen(registro, estricto=True, code=3)
        self.assertIn("precio_desconocido", informe["avisos"])
        self.assertIsNone(informe["usd_wp"])

    def test_invocacion_ausente_impide_total_del_wp(self):
        self.control.update(usd_referencia="0.25", aceptada=True)
        r = self.resumen(self.revision(), estricto=True, code=3)
        self.assertIsNone(r["usd_wp"])
        self.assertEqual(r["conciliacion"], "incompleta")
        self.assertIsNone(r["usd_por_entrega_aceptada"])

    def test_c1_unicode_en_jsonl(self):
        self.inicio[-1]["item"]["text"] = "privado\u2028dato\u2029otra\u0085linea"
        for separador in ("\n", "\r\n"):
            for final in ("", separador):
                datos = separador.join(json.dumps(x, ensure_ascii=False)
                                       for x in [*self.inicio, self.fin]) + final
                p = self.cli(self.codex, datos)
                self.assertEqual(p["modelos"]["base"]["entrada"], 10000)
                self.assertEqual(p["resultado"], "ok")

    def test_c1_metadatos_claude_incompletos(self):
        self.control.update(ids=["revision-1"], usd_referencia="0.25", usd_por_eur="1.25",
                            aceptada=True, minutos_humanos=6)
        for campo in ("num_turns", "duration_ms"):
            with self.subTest(campo=campo):
                dato = {k: v for k, v in self.result.items() if k != campo}
                fila = self.cli(self.claude, json.dumps(dato))
                r = self.resumen(fila, estricto=True, code=3)
                self.assertIn("metadatos_claude_incompletos", r["avisos"])
                self.assertEqual(Decimal(r["usd_wp"]), Decimal("0.25"))
                self.assertIsNone(r["usd_por_entrega_aceptada"])

    def test_c1_precio_desconocido_negativo(self):
        self.result["modelUsage"]["uno"].update(costBasis="unknown", costUSD=-1)
        self.cli(self.claude, json.dumps(self.result), 2)

    def test_c1_sesion_no_es_modelo_claude(self):
        self.result["modelUsage"][self.result["session_id"]] = self.result["modelUsage"].pop("uno")
        self.cli(self.claude, json.dumps(self.result), 2)

    def test_c1_hilo_no_es_modelo_codex(self):
        self.fin["model"] = self.inicio[0]["thread_id"]
        self.cli(self.codex[:-2], lineas(*self.inicio, self.fin), 2)

    def test_c1_sesion_no_es_etiqueta(self):
        self.result["session_id"] = "revision-1"
        self.cli(self.claude, json.dumps(self.result), 2)
        self.inicio[0]["thread_id"] = "negocio"
        self.cli(self.codex, lineas(*self.inicio, self.fin), 2)
