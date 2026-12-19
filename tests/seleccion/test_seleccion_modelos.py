"""Aceptación de WP-026. Todo recibo es ficticio."""
import json
import subprocess
import sys
import unittest
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path("scripts").resolve()))
import seleccion_modelos as sm  # noqa: E402

EJEMPLO = Path("docs/manual/ejemplos/seleccion-modelos.json")
FASES = ["analisis", "plan", "revision_plan", "implementacion", "qa", "revision_final", "cierre"]


class Seleccion(unittest.TestCase):
    def setUp(self):
        self.d = json.loads(EJEMPLO.read_text())
        self.plan = self.d["plan"]

    def cli(self, *args, entrada=None, salida=0, wp="WP-900"):
        p = subprocess.run([sys.executable, "-I", "-B", "scripts/seleccion_modelos.py", wp, *args],
                           input=json.dumps(self.d) if entrada is None else entrada,
                           text=True, capture_output=True, timeout=10)
        self.assertNotIn("Traceback", p.stderr)
        self.assertNotIn("texto-privado", p.stdout + p.stderr)
        self.assertEqual(p.returncode, salida, p.stderr)
        if salida == 2:
            self.assertEqual(p.stdout, "")
            return
        dato = json.loads(p.stdout)
        self.assertIs(dato["simulado"], True)
        self.assertEqual(dato["estado"], "completo" if salida == 0 else "detenido")
        return dato

    def test_perfiles_reversibles_y_peticion_efectiva(self):
        original = deepcopy(self.d)
        resultados = []
        for perfil, usd in [("equilibrado", "0.15"), ("ahorro", "0.13"),
                            ("intensivo", "0.20"), ("equilibrado", "0.15")]:
            with patch.object(sm, "invocar", wraps=sm.invocar) as proveedor:
                r = sm.ensayar(self.d, "WP-900", perfil)
            peticiones = [c.args[0] for c in proveedor.call_args_list]
            self.assertEqual([p["fase"] for p in peticiones], FASES)
            self.assertEqual([p["modelo"] for p in peticiones],
                             [original["plan"]["perfiles"][perfil][f] for f in FASES])
            for p, paso in zip(peticiones, r["pasos"], strict=True):
                permiso = "edicion_simulada" if p["fase"] == "implementacion" else "lectura"
                self.assertEqual(p["permiso"], permiso)
                self.assertEqual(p["limite_usd"], "0.04")
                self.assertEqual(paso["observado"]["modelo"], p["modelo"])
                self.assertEqual(paso["observado"]["permiso"], permiso)
            self.assertEqual(Decimal(r["total"]["usd_total"]), Decimal(usd))
            resultados.append(r)
        self.assertEqual(resultados[0], resultados[-1])
        self.assertEqual(self.d, original)
        self.assertEqual(self.cli(), resultados[0])

    def test_perfil_personalizado_conserva_permisos(self):
        self.plan["perfiles"]["nuevo"] = dict(self.plan["perfiles"]["ahorro"], qa="medio")
        r = self.cli("--perfil", "nuevo")
        self.assertEqual(r["pasos"][4]["modelo"], "medio")
        self.assertEqual(r["pasos"][4]["permiso"], "lectura")

    def test_revision_no_admite_rebaja_ni_parcial(self):
        for fase in ("revision_plan", "revision_final"):
            d = deepcopy(self.d)
            d["plan"]["perfiles"]["ahorro"][fase] = "medio"
            with patch.object(sm, "invocar") as llamar:
                r = sm.ensayar(d, "WP-900", "ahorro")
                llamar.assert_not_called()
            self.assertEqual(r["motivo"], "revisor_incompatible")

    def test_saldo_exacto_y_unidad_minima_antes_del_ultimo_envio(self):
        self.plan["presupuesto_eur"] = "0.164"
        self.assertEqual(len(self.cli()["pasos"]), 7)
        self.plan["presupuesto_eur"] = "0.163999999999"
        with patch.object(sm, "invocar", wraps=sm.invocar) as llamar:
            r = sm.ensayar(self.d, "WP-900", None)
        self.assertEqual(llamar.call_count, 6)
        self.assertEqual(r["motivo"], "saldo_insuficiente")
        self.assertFalse(r["pasos"][-1]["enviada"])
        self.assertEqual(r["pasos"][-1]["fase"], "cierre")
        self.assertEqual(Decimal(r["total"]["usd_total"]), Decimal("0.14"))

    def test_reserva_sin_duplicar_revision_y_correccion_protegida(self):
        r = self.cli()
        self.assertEqual([Decimal(p["protegido_usd"]) for p in r["pasos"]],
                         list(map(Decimal, ["0.105", "0.105", "0.065", "0.065", "0.065", "0.025", "0.025"])))
        self.plan["presupuesto_eur"] = "0.115999999999"
        with patch.object(sm, "invocar") as llamar:
            r = sm.ensayar(self.d, "WP-900", None)
            llamar.assert_not_called()
        self.assertEqual(r["motivo"], "saldo_insuficiente")
        self.plan["presupuesto_eur"] = "0.116"
        self.assertEqual(self.cli(salida=1)["pasos"][-1]["fase"], "plan")

    def test_limite_futuro_variable_y_saldo_real(self):
        self.d["limites_usd"]["revision_final"] = "0.08"
        r = self.cli()
        self.assertEqual(Decimal(r["pasos"][0]["protegido_usd"]), Decimal("0.145"))
        self.assertEqual(Decimal(r["pasos"][3]["saldo_antes_usd"]), Decimal("0.19"))
        self.assertEqual(Decimal(r["pasos"][5]["protegido_usd"]), Decimal("0.025"))

    def test_proveedor_ausente_o_inactivo_sin_sustitucion(self):
        for ausente in (True, False):
            d = deepcopy(self.d)
            if ausente:
                del d["proveedores"]["medio"]
            else:
                d["proveedores"]["medio"]["disponible"] = False
            with patch.object(sm, "invocar", wraps=sm.invocar) as llamar:
                r = sm.ensayar(d, "WP-900", None)
                self.assertEqual(llamar.call_count, 3)
            self.assertFalse(r["pasos"][-1]["enviada"])
            self.assertEqual(r["motivo"], "proveedor_no_disponible")

    def test_sin_cambio_o_tarifa(self):
        self.plan["usd_por_eur"] = None
        self.assertEqual(self.cli(salida=1)["motivo"], "sin_cambio")
        self.plan["usd_por_eur"] = "1.25"
        del self.plan["tarifas"]["base"]
        self.assertFalse(self.cli(salida=1)["pasos"][0]["enviada"])

    def test_recibo_y_desglose(self):
        r = self.cli()
        self.assertEqual(r["total"]["tokens_conocidos"], 56000)
        self.assertEqual(Decimal(r["total"]["eur_total"]), Decimal("0.12"))
        for campo, clave, coste in [("fase", "qa", "0.02"), ("capa", "negocio", "0.08"),
                                    ("modelo", "experto", "0.08")]:
            self.assertEqual(Decimal(r["por_" + campo][clave]["usd_total"]), Decimal(coste))

    def test_fallo_facturado_exceso_y_desajuste(self):
        for campo, valor, motivo, total in [("resultado", "fallo", "fallo_proveedor", "0.08"),
                                             ("usd", "0.041", "limite_superado", "0.101"),
                                             ("usd", "0.021", "descuadre", "0.081")]:
            d = deepcopy(self.d)
            d["proveedores"]["medio"][campo] = valor
            r = self.cli(entrada=json.dumps(d), salida=1)
            self.assertEqual(len(r["pasos"]), 4)
            self.assertEqual(r["motivo"], motivo)
            self.assertEqual(Decimal(r["total"]["usd_total"]), Decimal(total))

    def test_coste_y_tokens_ausentes_no_se_estiman(self):
        for campo in ("usd", "tokens"):
            d = deepcopy(self.d)
            d["proveedores"]["medio"][campo] = None
            r = self.cli(entrada=json.dumps(d), salida=1)
            self.assertEqual(len(r["pasos"]), 4)
            self.assertEqual(r["motivo"], "recibo_incompleto")
            if campo == "usd":
                self.assertIsNone(r["total"]["usd_total"])
                self.assertEqual(Decimal(r["total"]["usd_conocido"]), Decimal("0.06"))
            else:
                self.assertEqual(r["total"]["sin_tokens"], 1)

    def test_modelo_o_permiso_observado_incorrecto(self):
        original = sm.invocar
        for cambio in ({"modelo": "medio"}, {"permiso": "edicion_simulada"}):
            def desviar(*args):
                return dict(original(*args), **cambio)
            with patch.object(sm, "invocar", side_effect=desviar) as llamar:
                r = sm.ensayar(self.d, "WP-900", None)
                self.assertEqual(llamar.call_count, 1)
            self.assertEqual(r["motivo"], "respuesta_incompatible")
            self.assertEqual(Decimal(r["total"]["usd_total"]), Decimal("0.01"))

    def test_entrada_cerrada_y_wp(self):
        self.cli(wp="WP-901", salida=2)
        self.cli("--perfil", "texto-privado", salida=2)
        self.cli("--perfil", "ahorro", "--perfil=equilibrado", salida=2)
        self.cli(entrada='{"revisor":"experto",' + json.dumps(self.d)[1:], salida=2)
        self.cli(entrada=" " * 2000001, salida=2)
        self.cli(entrada='{"texto-privado":NaN}', salida=2)
        for ruta, valor in [(("permiso",), "texto-privado"), (("plan", "eventos"), [{}]),
                            (("proveedores", "base", "disponible"), 1),
                            (("proveedores", "medio", "usd"), "-0.01"),
                            (("plan", "presupuesto_eur"), True),
                            (("limites_usd", "plan"), "0"), (("plan", "usd_por_eur"), "0"),
                            (("capas", "qa"), "sin_desglose")]:
            d = deepcopy(self.d)
            destino = d
            for k in ruta[:-1]:
                destino = destino[k]
            destino[ruta[-1]] = valor
            with self.subTest(ruta=ruta):
                self.cli(entrada=json.dumps(d), salida=2)

    def test_proveedor_no_confirma_edicion_para_revision(self):
        peticion = dict(modelo="experto", fase="revision_plan", permiso="edicion_simulada",
                        limite_usd="0.04")
        recibo = sm.invocar(peticion, self.d["proveedores"])
        self.assertEqual(recibo["permiso"], "lectura")
        self.assertEqual(sm.contrastar(peticion, recibo, self.plan["tarifas"]["experto"]),
                         "respuesta_incompatible")

    def test_coste_faltante_y_contexto_no_cotizable(self):
        self.d["proveedores"]["base"]["tokens"]["entrada"] = 272001
        r = self.cli(salida=1)
        self.assertEqual(r["motivo"], "recibo_incompleto")
        self.assertEqual(len(r["pasos"]), 1)
        self.assertEqual(Decimal(r["total"]["usd_total"]), Decimal("0.01"))
        self.d["proveedores"]["base"]["usd"] = None
        r = self.cli(salida=1)
        self.assertIsNone(r["pasos"][0]["acumulado_usd"])
        self.assertIsNone(r["total"]["usd_total"])

    def test_tope_cero_no_envia_y_no_inventa_consumo(self):
        self.plan["presupuesto_eur"] = "0"
        self.plan["reserva_eur"] = "0"
        r = self.cli(salida=1)
        self.assertEqual(r["motivo"], "saldo_insuficiente")
        self.assertEqual(r["total"]["llamadas"], 0)
        self.assertIsNone(r["total"]["usd_total"])

    def test_tarifa_con_cache_y_razonamiento_incluidos(self):
        self.d["proveedores"]["base"]["tokens"]["cache"] = 2000
        self.d["proveedores"]["base"]["usd"] = "0.0082"
        r = self.cli()
        self.assertEqual(Decimal(r["total"]["usd_total"]), Decimal("0.1446"))
        self.assertEqual(r["total"]["tokens_conocidos"], 56000)
