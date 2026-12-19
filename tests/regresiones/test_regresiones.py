"""Aceptación de WP-025. Los casos alterados se crean solo en memoria."""
import json
import subprocess
import sys
import unittest
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path("scripts").resolve()))
import regresiones as r  # noqa: E402


RAIZ = Path("tests/regresiones")
SHA = "a" * 40


class Biblioteca(unittest.TestCase):
    def setUp(self):
        self.ensayo = json.loads((RAIZ / "ensayo.json").read_text())
        self.ui = ["ejecutar", "--areas", "interfaz", "--riesgo", "alto", "--origen", "ensayo"]

    def cli(self, *args, entrada="", salida=0, wp="WP-025"):
        proc = subprocess.run(
            [sys.executable, "-I", "-B", "scripts/regresiones.py", wp, *args],
            text=True, input=entrada, capture_output=True, timeout=30, check=False)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertNotIn("texto-privado", proc.stdout + proc.stderr)
        self.assertEqual(proc.returncode, salida, proc.stderr)
        if salida == 2:
            self.assertEqual(proc.stdout, "")
            return
        return json.loads(proc.stdout)

    def plan(self, riesgo, *areas):
        return self.cli("plan", "--areas", *areas, "--riesgo", riesgo)

    def test_inventario_completo_sin_ejecucion(self):
        p = self.plan("alto", "todas")
        self.assertEqual(p["estado"], "plan")
        self.assertEqual(len({x["id"] for x in p["casos"]}), 55)
        self.assertEqual(len(p["casos"]), 55)
        self.assertTrue(all(x["estado"] == "prevista" for x in p["casos"]))
        for area, n in {"costes": 12, "diagnostico": 19, "consumo": 19, "interfaz": 5}.items():
            casos = [x for x in p["casos"] if x["area"] == area]
            self.assertEqual(len(casos), n)
            self.assertTrue(all(x["fuente"] for x in casos))
        self.assertEqual(p, self.plan("alto", "todas"))

    def test_riesgo_amplia_sin_perder_regresiones(self):
        planes = [self.plan(n, "diagnostico") for n in ("bajo", "medio", "alto")]
        ids = [{x["id"] for x in p["casos"]} for p in planes]
        self.assertTrue(ids[0] < ids[1] < ids[2])
        self.assertEqual((len(ids[1]), len(ids[2])), (19, 50))
        esencial = self.plan("bajo", "todas")["casos"]
        metodos = {x["prueba"] for x in esencial}
        self.assertIn("test_clave_wp_repetida_como_unica_diferencia", metodos)
        self.assertIn("test_c2_truncado_rechaza_el_informe_aunque_c1_sea_correcto", metodos)
        self.assertIn("test_opciones_repetidas_en_ambos_ordenes", metodos)
        self.assertEqual(sum(m.startswith("test_c1_") for m in metodos), 6)

    def test_union_y_orden_estable(self):
        a = self.plan("medio", "consumo", "costes")
        self.assertEqual(a, self.plan("medio", "costes", "consumo"))
        self.assertEqual(len(a["casos"]), 31)
        self.assertEqual(len({x["id"] for x in a["casos"]}), 31)

    def test_catalogo_rechaza_duplicados_y_referencias_rotas(self):
        lista = json.loads((RAIZ / "catalogo.json").read_text())
        r.validar_catalogo(lista)
        for campo, valor in (("id", lista[1]["id"]), ("prueba", "test_ausente"),
                              ("prueba", lista[1]["prueba"]), ("area", "../otro")):
            with self.subTest(campo=campo, valor=valor), self.assertRaises(ValueError):
                r.validar_catalogo([dict(lista[0], **{campo: valor}), *lista[1:]])
        with self.assertRaises(ValueError):
            r.validar_catalogo(lista[1:])

    def test_ejecuta_las_pruebas_de_costes_seleccionadas(self):
        p = self.plan("bajo", "costes")
        informe = self.cli("ejecutar", "--areas", "costes", "--riesgo", "bajo")
        self.assertEqual(informe["estado"], "correcta")
        self.assertGreater(len(informe["casos"]), 0)
        self.assertEqual([x["id"] for x in p["casos"]], [x["id"] for x in informe["casos"]])
        self.assertTrue(all(x["estado"] == "correcta" for x in informe["casos"]))

    def test_fallo_error_omision_y_exito(self):
        class Doble(unittest.TestCase):
            def runTest(self):
                self.fail("texto-privado")

            def error(self):
                raise RuntimeError("texto-privado")

            def omitir(self):
                raise unittest.SkipTest("caso simulado")

            def bien(self):
                self.assertEqual(1, 1)

        for metodo, esperado in (("runTest", "fallo"), ("error", "error"),
                                  ("omitir", "omitida"), ("bien", "correcta")):
            with self.subTest(metodo=metodo):
                self.assertEqual(r.ejecutar_prueba(Doble(metodo)), esperado)

    def test_ensayo_y_cinco_regresiones_aisladas(self):
        control = self.cli(*self.ui, entrada=json.dumps(self.ensayo))
        self.assertEqual(control["estado"], "ensayo_correcto")
        self.assertEqual(control["resumen"]["correctas"], 5)
        for caso, paso, clave, valor in (
            ("UI-01", -1, "vista", "anterior"),
            ("UI-02", 2, "vista", "error"),
            ("UI-03", 1, "seleccion", "B"),
            ("UI-04", -1, "guardados", 1),
            ("UI-05", 2, "datos_visibles", True),
        ):
            with self.subTest(caso=caso):
                traza = deepcopy(self.ensayo)
                traza["casos"][caso][paso][clave] = valor
                salida = self.cli(*self.ui, entrada=json.dumps(traza), salida=1)
                self.assertEqual([x["id"] for x in salida["casos"] if x["estado"] == "fallo"], [caso])
                self.assertEqual(salida["resumen"]["correctas"], 4)

    def test_caso_omitido_paso_ausente_o_desordenado(self):
        for defecto in ("caso", "paso", "orden"):
            traza = deepcopy(self.ensayo)
            if defecto == "caso":
                del traza["casos"]["UI-01"]
            elif defecto == "paso":
                traza["casos"]["UI-02"].pop()
            else:
                traza["casos"]["UI-05"].reverse()
            with self.subTest(defecto=defecto):
                resultado = self.cli(*self.ui, entrada=json.dumps(traza), salida=1)
                self.assertEqual(resultado["estado"], "incompleta_o_fallida")
                self.assertEqual(resultado["resumen"]["correctas"], 4)

    def test_observacion_requiere_revision_y_wp_correctos(self):
        args = [*self.ui[:-1], "observada", "--revision", SHA]
        traza = dict(self.ensayo, origen="observada", revision=SHA)
        informe = self.cli(*args, entrada=json.dumps(traza))
        self.assertEqual(informe["origen"], "observada")
        self.assertEqual(informe["revision"], SHA)
        for cambio in ({"revision": "b" * 40}, {"wp": "WP-024"}, {"origen": "ensayo"}):
            self.cli(*args, entrada=json.dumps(dict(traza, **cambio)), salida=2)
        self.cli(*args[:-2], entrada=json.dumps(traza), salida=2)
        self.cli(*args, entrada=json.dumps(self.ensayo), salida=2)

    def test_rechaza_ambiguedad_y_entrada_invalida(self):
        normal = json.dumps(self.ensayo)
        self.cli(*self.ui, entrada=normal, wp="../WP-025", salida=2)
        self.cli(*self.ui, "--riesgo", "bajo", entrada=normal, salida=2)
        self.cli(*self.ui, entrada='{"wp":"WP-025",' + normal[1:], salida=2)
        self.cli(*self.ui, entrada=" " * 65537 + normal, salida=2)
        self.cli(*self.ui, entrada=json.dumps(dict(self.ensayo, extra="texto-privado")), salida=2)
        self.cli("plan", "--areas", "texto-privado", "--riesgo", "alto", salida=2)
        for campo, valor in (("confirmar", 1), ("guardados", False), ("vista", "texto-privado")):
            traza = deepcopy(self.ensayo)
            traza["casos"]["UI-01"][1][campo] = valor
            self.cli(*self.ui, entrada=json.dumps(traza), salida=2)

    def test_sin_trazas_o_selecciones_ambiguas(self):
        for args in (["plan", "--areas", "todas", "costes", "--riesgo", "alto"],
                     ["plan", "--areas", "consumo", "consumo", "--riesgo", "medio"],
                     ["ejecutar", "--areas", "interfaz", "--riesgo", "alto"],
                     ["plan", "--areas", "interfaz", "--riesgo", "alto", "--origen", "ensayo"],
                     [*self.ui, "--revision", SHA]):
            with self.subTest(args=args):
                self.cli(*args, entrada=json.dumps(self.ensayo), salida=2)
        self.cli(*self.ui, entrada="", salida=2)

    def test_plan_interfaz_detalla_pasos_y_cubre_permisos_desde_riesgo_bajo(self):
        p = self.plan("bajo", "interfaz")
        self.assertEqual(p["areas"], ["interfaz"])
        self.assertEqual(p["resumen"]["previstas"], 5)
        for caso in p["casos"]:
            self.assertTrue(caso["preparacion"])
            self.assertEqual(caso["pasos"], self.ensayo["casos"][caso["id"]])

    def test_caso_omitido_no_permite_un_resultado_global_correcto(self):
        from unittest.mock import patch
        args = type("Args", (), dict(areas=["costes"], riesgo="bajo", modo="ejecutar",
                                     origen=None, revision=None, wp="WP-025"))
        with patch.object(r, "ejecutar_prueba", return_value="omitida"):
            salida = r.informe(args)
        self.assertEqual(salida["estado"], "incompleta_o_fallida")
        self.assertEqual(salida["resumen"]["omitidas"], salida["resumen"]["seleccionadas"])
        self.assertEqual(salida["resumen"]["correctas"], 0)

    def test_c1_plan_no_carga_ni_ejecuta_pruebas(self):
        from argparse import Namespace
        from unittest.mock import patch
        args = Namespace(areas=["todas"], riesgo="alto", modo="plan",
                         origen=None, revision=None, wp="WP-025")
        with (patch.object(r, "ejecutar") as ejecutar,
              patch.object(r, "cargar_clase") as cargar,
              patch.object(r, "ejecutar_prueba") as probar,
              patch.object(r.ui, "comprobar") as comparar):
            salida = r.informe(args)
        self.assertEqual(salida["resumen"]["previstas"], 55)
        ejecutar.assert_not_called()
        cargar.assert_not_called()
        probar.assert_not_called()
        comparar.assert_not_called()
