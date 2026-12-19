"""Aceptación de la revisión de reutilización. No ejecutar las fuentes analizadas."""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path("scripts").resolve()))
import reutilizacion as r  # noqa: E402

RAIZ = "tests/descubrimiento/ejemplo"
MEDIA = RAIZ + "/calculos.py:4"
OTRA = RAIZ + "/calculos.py:10"
BASE = ("version", "wp", "tarea", "requisitos")


class Reutilizacion(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(Path("docs/manual/ejemplos/reutilizacion-media.json").read_text())
        self.fuentes, _ = r.d.recoger([RAIZ])
        self.ficha = self.plan["evaluaciones"][MEDIA]

    def cli(self, plan, args=("WP-030", "revisar", RAIZ), codigo=0):
        datos = plan if isinstance(plan, bytes) else json.dumps(plan).encode()
        proc = subprocess.run([sys.executable, "-I", "-B", "scripts/reutilizacion.py", *args],
                              input=datos, capture_output=True, timeout=15, check=False)
        self.assertEqual(proc.returncode, codigo, proc.stderr)
        self.assertNotIn(b"PRIVADO", proc.stderr + proc.stdout)
        self.assertNotIn(b"Traceback", proc.stderr)
        if codigo == 2:
            self.assertFalse(proc.stdout)
            self.assertTrue(proc.stderr)
        else:
            self.assertFalse(proc.stderr)
            return json.loads(proc.stdout)

    def preparar(self):
        base = {k: self.plan[k] for k in BASE}
        return r.comprobar(base, "WP-030", "preparar", [RAIZ], self.fuentes)

    def revisar(self):
        return r.comprobar(self.plan, "WP-030", "revisar", [RAIZ], self.fuentes)

    def test_preparar_y_ampliar_media(self):
        base = {k: self.plan[k] for k in BASE}
        original = self.cli(base, ("WP-030", "preparar", RAIZ))
        self.assertEqual(original["huella"], self.plan["huella"])
        self.assertEqual(set(original["candidatas"]), {MEDIA, OTRA})
        self.assertEqual(original["candidatas"][MEDIA]["pruebas"], [self.ficha["prueba"]])
        resultado = self.cli(self.plan)
        self.assertEqual((resultado["estado"], resultado["opcion"]), ("coherente", "ampliar"))
        self.assertEqual(resultado["comparacion"][MEDIA]["diferencias"], ["redondeo"])
        self.assertEqual(resultado["pendientes"], [])

    def test_reutilizar_fda_real(self):
        datos = json.loads(Path("docs/manual/ejemplos/reutilizacion-fda.json").read_text())
        salida = self.cli(datos, ("WP-030", "revisar", "scripts", "tests/regresiones"))
        self.assertEqual(salida["opcion"], "reutilizar")
        self.assertEqual(salida["comparacion"]["scripts/regresiones.py:54"]["diferencias"], [])

    def test_no_reutilizar_si_cambia_vacio_o_redondeo(self):
        self.plan.update(opcion="reutilizar", preservar=None)
        self.ficha["observado"]["vacios"] = "devolver_cero"
        salida = self.cli(self.plan, codigo=1)
        self.assertEqual(set(salida["comparacion"][MEDIA]["diferencias"]), {"vacios", "redondeo"})
        self.assertIn("contrato_distinto", salida["pendientes"])

    def test_ampliar_exige_cambio_y_proteger_usos(self):
        self.plan["preservar"] = None
        self.assertIn("falta_compatibilidad", self.revisar()["pendientes"])
        self.ficha["observado"] = self.plan["requisitos"]
        self.assertIn("ampliacion_innecesaria", self.revisar()["pendientes"])

    def test_extraer_con_dos_consumidores_distintos(self):
        self.plan.update(opcion="extraer", consumidores=["informe", "resumen"])
        self.assertEqual(self.revisar()["estado"], "coherente")
        for consumidores in (["informe"], ["Informe", "informe"], ["resumen", "resumen"]):
            self.plan["consumidores"] = consumidores
            self.assertIn("faltan_consumidores", self.revisar()["pendientes"])
        self.plan.update(consumidores=["informe", "resumen"], preservar=None)
        self.assertIn("falta_compatibilidad", self.revisar()["pendientes"])

    def test_crear_con_contraste_y_descarte_razonado(self):
        self.plan.update(opcion="crear", elegida=None, preservar=None,
                         contraste="Se revisaron las fórmulas disponibles y los distintos requisitos.")
        self.assertIn("alternativa_aplicable", self.revisar()["pendientes"])
        self.ficha.update(relacion="incompatible", motivo="No debe cambiar el contrato público.")
        self.assertEqual(self.revisar()["estado"], "coherente")
        self.ficha["observado"] = self.plan["requisitos"]
        self.assertIn("descarte_incoherente", self.revisar()["pendientes"])

    def test_busqueda_vacia_no_justifica_crear(self):
        self.plan.update(tarea="exportar citas", evaluaciones={}, opcion="crear",
                         elegida=None, preservar=None)
        self.plan["huella"] = self.preparar()["huella"]
        self.assertIn("falta_contraste", self.revisar()["pendientes"])
        self.plan["contraste"] = "Revisadas las otras rutas y los términos alternativos sin coincidencias."
        self.assertEqual(self.revisar()["estado"], "coherente")

    def test_prueba_ajena_ausente_y_criterio_desconocido(self):
        self.ficha["prueba"] = "tests/otro.py:4"
        self.cli(self.plan, codigo=2)
        self.ficha.update(prueba=None)
        self.ficha["observado"]["vacios"] = None
        salida = self.revisar()
        self.assertEqual(salida["comparacion"][MEDIA]["desconocidos"], ["vacios"])
        self.assertTrue({"falta_prueba_base", "contrato_incompleto"} <= set(salida["pendientes"]))

    def test_no_ignorar_candidata_ni_elegir_homonimo_ajeno(self):
        self.plan["elegida"] = OTRA
        self.assertIn("seleccion_invalida", self.revisar()["pendientes"])
        self.plan["elegida"] = MEDIA
        del self.plan["evaluaciones"][OTRA]
        self.assertIn("faltan_evaluaciones", self.revisar()["pendientes"])

    def test_cambios_en_alcance_consulta_contrato_y_fuentes(self):
        for ruta in self.fuentes:
            fuentes = dict(self.fuentes)
            fuentes[ruta] += "\n# cambio"
            res = r.comprobar(self.plan, "WP-030", "revisar", [RAIZ], fuentes)
            self.assertIn("actualizar_busqueda", res["pendientes"])
        self.assertIn("actualizar_busqueda", r.comprobar(
            self.plan, "WP-030", "revisar", ["tests"], self.fuentes)["pendientes"])
        self.plan["tarea"] = "Calcular promedio"
        self.assertIn("actualizar_busqueda", self.revisar()["pendientes"])
        self.plan["tarea"] = "Calcular la media"
        self.plan["requisitos"]["vacios"] = "cero"
        self.assertIn("actualizar_busqueda", self.revisar()["pendientes"])

    def test_truncamiento_y_ambiguedad_impiden_cerrar(self):
        for codigo in ("def media(x): pass\n"*2, "def media(x): pass\n"*6,
                       "def media(x): pass\n" + "media(1)\n"*11):
            self.fuentes = {"src/base.py": codigo}
            self.plan["huella"] = self.preparar()["huella"]
            self.plan.update(evaluaciones={}, opcion="crear", elegida=None, preservar=None)
            self.assertIn("busqueda_incompleta", self.revisar()["pendientes"])

    def test_razon_alternativa_y_prueba_prevista(self):
        for clave in ("motivo", "alternativa", "prueba_prevista"):
            plan = dict(self.plan, **{clave: None})
            self.assertEqual(self.cli(plan, codigo=1)["estado"], "pendiente")

    def test_control_valido_y_solo_clave_repetida(self):
        datos = json.dumps(self.plan).encode()
        self.cli(datos)
        self.cli(b'{"version":1,' + datos[1:], codigo=2)

    def test_campos_y_opcionales_sin_eco(self):
        for cambio in ({"version": True}, {"extra": "PRIVADO"}, {"wp": "WP-031"},
                       {"opcion": "PRIVADO"}, {"preservar": []}, {"consumidores": "x"},
                       {"contraste": 0}, {"elegida": "../PRIVADO"}, {"huella": "x"},
                       {"tarea": "x"*2001}, {"motivo": "   "}):
            self.cli(dict(self.plan, **cambio), codigo=2)
        for entrada in (b"[]", b"\xff", b"["*3000, json.dumps(self.plan).encode()+b" "*65536):
            self.cli(entrada, codigo=2)
        self.cli(dict(self.plan, motivo="PRIVADO"))

    def test_identidad_y_directorios(self):
        for args in ((), ("WP-030", "revisar", RAIZ, RAIZ), ("WP-030", "revisar", ".."),
                     ("WP-030", "revisar", "WP-030", RAIZ), ("WP-030", "PRIVADO", RAIZ),
                     ("WP-030", "preparar", RAIZ)):
            self.cli(self.plan, args, codigo=2)

    def test_fuentes_no_se_ejecutan(self):
        self.fuentes = {"src/base.py": 'raise RuntimeError("PRIVADO")\ndef media(x): pass'}
        with patch("builtins.exec", side_effect=AssertionError), \
             patch("importlib.import_module", side_effect=AssertionError):
            salida = self.preparar()
        self.assertIn("src/base.py:2", salida["candidatas"])
        self.assertNotIn("PRIVADO", str(salida))

    def test_referencia_inventada_y_descarte_sin_razon(self):
        self.cli(dict(self.plan, elegida="src/fuera.py:9"), codigo=2)
        self.plan["evaluaciones"][OTRA]["motivo"] = None
        self.assertIn("falta_motivo_candidata", self.revisar()["pendientes"])
        self.plan["evaluaciones"][OTRA]["observado"] = self.plan["requisitos"]
        self.cli(self.plan, codigo=2)

    def test_cambio_de_wp_o_nueva_candidata_invalida_el_plan(self):
        plan = dict(self.plan, wp="WP-990")
        salida = self.cli(plan, ("WP-990", "revisar", RAIZ), codigo=1)
        self.assertIn("actualizar_busqueda", salida["pendientes"])
        self.fuentes["src/nueva.py"] = "def promedio(datos): pass"
        self.assertIn("actualizar_busqueda", self.revisar()["pendientes"])

    def test_no_esconder_la_opcion_compatible_tras_una_ampliacion(self):
        self.fuentes["src/nueva.py"] = "def promedio(datos): pass"
        self.fuentes["src/test_nueva.py"] = "from nueva import promedio\npromedio([1, 2])"
        self.plan["huella"] = self.preparar()["huella"]
        self.plan["evaluaciones"]["src/nueva.py:1"] = dict(
            self.ficha, observado=self.plan["requisitos"], prueba="src/test_nueva.py:2")
        self.assertIn("ampliacion_innecesaria", self.revisar()["pendientes"])

    def test_consumidores_no_se_duplican_cambiando_separadores(self):
        self.plan.update(opcion="extraer", consumidores=["informe_diario", "Informe-diario"])
        self.assertIn("faltan_consumidores", self.revisar()["pendientes"])
