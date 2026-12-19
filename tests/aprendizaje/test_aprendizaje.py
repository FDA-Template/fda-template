"""Comparación binaria y oráculo de REC-01 fijados antes de los pases."""
import json
import subprocess
import sys
import unittest
from copy import deepcopy
from decimal import Decimal
from pathlib import Path


class Aprendizaje(unittest.TestCase):
    def setUp(self):
        self.d = json.loads(Path("evidence/WP-027/ensayo.json").read_text())
        self.p = self.d["pases"]
        self.claves = ["".join(c["esperado"] for c in lote) for lote in self.d["lotes"]]
        for p in self.p:
            p.update(respuesta=self.claves[p["lote"] - 1], ms=1200, usd="0.03")
        self.puntuar()

    def puntuar(self):
        self.d["dictamen"] = {
            p["codigo"]: [i for i, (a, b) in enumerate(zip(
                self.claves[p["lote"] - 1], p["respuesta"]), 1) if a != b]
            for p in self.p}

    def cambiar(self, pase, posicion):
        p = self.p[pase]
        s = p["respuesta"]
        p["respuesta"] = s[:posicion] + ("A" if s[posicion] == "P" else "P") + s[posicion+1:]
        self.puntuar()

    def cli(self, modo="evaluar", *, wp="WP-027", salida=0, bruto=None):
        proc = subprocess.run([sys.executable, "-I", "-B", "scripts/aprendizaje.py", wp, modo],
                              input=json.dumps(self.d) if bruto is None else bruto,
                              capture_output=True, timeout=10, text=True)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertNotIn("texto-privado", proc.stdout + proc.stderr)
        self.assertEqual(proc.returncode, salida, proc.stderr)
        if salida == 2:
            self.assertEqual(proc.stdout, "")
            return
        return json.loads(proc.stdout)

    def test_clave_independiente_del_experimento(self):
        self.assertEqual([len(l) for l in self.d["lotes"]], [6, 6])
        for lote in self.d["lotes"]:
            for caso in lote:
                tipo, techo, fx, margen, ok, fallo, actual, revisiones = caso["datos"].split()
                if "?" in (ok, fallo):
                    esperado = "P"
                else:
                    limites = [] if revisiones == "-" else revisiones.split(",")
                    if tipo == "N":
                        limites.append(actual)
                    else:
                        self.assertEqual(limites[0], actual)
                    gasto = sum(map(Decimal, [ok, fallo, *limites])) + Decimal(margen) * Decimal(fx)
                    esperado = "A" if gasto <= Decimal(techo) * Decimal(fx) else "P"
                self.assertEqual(caso["esperado"], esperado, caso["id"])

    def test_paquete_ciego_por_lista_permitida(self):
        self.d["dictamen"] = None
        self.d["instruccion"] = "texto-privado"
        r = self.cli("cegar")
        self.assertEqual(list(r), sorted(p["codigo"] for p in self.p))
        for p in self.p:
            self.assertEqual(r[p["codigo"]], {"clave": self.claves[p["lote"]-1],
                                              "respuesta": p["respuesta"]})
        self.cli(salida=2)

    def test_empate_y_deteccion_recuperada(self):
        self.assertEqual(self.cli()["decision"], "conservar_base")
        self.cambiar(0, 1)
        r = self.cli()
        self.assertEqual(r["decision"], "proponer_pr")
        self.assertEqual(r["ganados"], ["C02"])
        self.assertEqual(r["base"]["omisiones"], 1)
        self.assertEqual(r["nueva"]["detecciones"], 6)
        self.assertEqual(r["base"]["ms"], 2400)
        self.assertEqual(Decimal(r["nueva"]["usd"]), Decimal("0.06"))

    def test_deterioro_local_gana_sobre_mejora_global(self):
        self.cambiar(0, 1)
        self.cambiar(3, 0)
        self.cambiar(1, 0)
        r = self.cli()
        self.assertEqual(r["decision"], "retirar")
        self.assertEqual(r["perdidos"], ["C01"])
        self.assertEqual(r["ganados"], ["C02", "C07"])
        self.assertEqual(r["nueva"]["falsas_alarmas"], 1)
        self.assertEqual(r["nueva"]["omisiones"], 0)

    def test_falsa_alarma_resuelta_no_basta(self):
        self.cambiar(0, 0)
        self.assertEqual(self.cli()["decision"], "conservar_base")

    def test_tiempo_y_coste_sin_redondear(self):
        self.p[2]["ms"] = 1199
        self.assertEqual(self.cli()["decision"], "proponer_pr")
        self.p[2]["usd"] = "0.030000000001"
        self.assertEqual(self.cli()["decision"], "retirar")
        self.p[2].update(ms=1200, usd="0.029999999999")
        self.assertEqual(self.cli()["decision"], "proponer_pr")
        self.p[1]["ms"] = 1201
        self.assertEqual(self.cli()["decision"], "retirar")

    def test_ausencia_no_es_cero_ni_permite_adopcion(self):
        self.cambiar(0, 1)
        self.p[0]["usd"] = None
        self.p[1]["ms"] = None
        r = self.cli()
        self.assertEqual(r["decision"], "datos_insuficientes")
        self.assertIsNone(r["base"]["usd"])
        self.assertIsNone(r["nueva"]["ms"])
        self.cambiar(2, 0)
        self.assertEqual(self.cli()["decision"], "retirar")

    def test_dictamen_incompatible_incompleto_o_duplicado(self):
        self.cambiar(0, 1)
        codigo = self.p[0]["codigo"]
        for errores in ([], [1], [2, 2], [2.0], [True], [7], None):
            self.d["dictamen"][codigo] = errores
            self.cli(salida=2)
        del self.d["dictamen"][codigo]
        self.cli(salida=2)
        self.puntuar()
        self.d["dictamen"]["99999999"] = []
        self.cli(salida=2)

    def test_mismos_pases_y_condiciones(self):
        for campo, valor in [("variante", "base"), ("modelo", "otro"), ("esfuerzo", "high"),
                             ("lote", True), ("lote", 2), ("limite", 7), ("limite", 6.0),
                             ("codigo", self.p[0]["codigo"]), ("codigo", "texto-privado"),
                             ("respuesta", "P"), ("respuesta", "AAAXAA"), ("usd", "-1"),
                             ("ms", False), ("ms", -1), ("otro", "texto-privado")]:
            d = deepcopy(self.d)
            d["pases"][1][campo] = valor
            with self.subTest(campo=campo, valor=valor):
                self.cli("cegar", bruto=json.dumps(d), salida=2)
        self.p.reverse()
        self.cli("cegar", salida=2)
        self.p.pop()
        self.cli("cegar", salida=2)

    def test_oraculo_invalido(self):
        for campo, valor in [("id", "C01"), ("esperado", "X"), ("datos", "")]:
            d = deepcopy(self.d)
            d["lotes"][1][0][campo] = valor
            self.cli("cegar", bruto=json.dumps(d), salida=2)
        self.d["lotes"][0].pop()
        self.cli("cegar", salida=2)

    def test_cli_estricta(self):
        self.cli(wp="WP-028", salida=2)
        self.cli("texto-privado", salida=2)
        self.cli(bruto=" " * 2000001, salida=2)
        self.cli(bruto='{"wp":"WP-027",' + json.dumps(self.d)[1:], salida=2)
        self.cli(bruto=json.dumps(dict(self.d, version=True)), salida=2)
        self.cli(bruto=json.dumps(dict(self.d, nota="texto-privado")), salida=2)

    def test_piloto_conserva_las_respuestas_y_el_paquete_entregado(self):
        original = Path("evidence/WP-027/ensayo.json").read_text()
        paquete = json.loads(Path("evidence/WP-027/paquete-ciego.json").read_text())
        self.assertEqual(self.cli("cegar", bruto=original), paquete)
        resultado = self.cli(bruto=original)
        self.assertEqual(resultado["decision"], "datos_insuficientes")
        self.assertEqual(resultado["ganados"], [])
        self.assertEqual(resultado["perdidos"], [])
        for variante in ("base", "nueva"):
            self.assertEqual(resultado[variante], dict(detecciones=6, omisiones=0,
                             falsas_alarmas=0, aciertos=12, ms=None, usd=None))

    def test_puntuacion_parcial_no_oculta_deterioro_de_coste(self):
        self.p[0]["ms"] = None
        self.p[2]["usd"] = "0.04"
        self.assertEqual(self.cli()["decision"], "retirar")
        self.p[2]["usd"] = "0.02"
        self.assertEqual(self.cli()["decision"], "datos_insuficientes")

    def test_dictamen_exige_indices_enteros_incluso_en_posicion_uno(self):
        self.cambiar(3, 0)
        self.d["dictamen"][self.p[3]["codigo"]] = [True]
        self.cli(salida=2)

    def test_sin_controles_no_hay_comparacion(self):
        for caso in self.d["lotes"][0]:
            caso["esperado"] = "P"
        self.cli("cegar", salida=2)

    def test_c1_cegar_rechaza_dictamen_de_tipo_invalido(self):
        self.d["dictamen"] = False
        self.cli("cegar", salida=2)

    def test_c1_cegar_rechaza_codigo_ajeno_sin_reflejarlo(self):
        self.d["dictamen"] = {"texto-privado": []}
        self.cli("cegar", salida=2)

    def test_c1_cegar_rechaza_dictamen_discrepante_y_acepta_el_corregido(self):
        self.cambiar(0, 0)
        correcto = self.cli("cegar")
        self.d["dictamen"][self.p[0]["codigo"]] = []
        self.cli("cegar", salida=2)
        self.d["dictamen"] = None
        self.assertEqual(self.cli("cegar"), correcto)
        self.puntuar()
        self.assertEqual(self.cli("cegar"), correcto)
