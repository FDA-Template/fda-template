"""Aceptación de consultas preventivas, con tareas ficticias."""
import copy
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path("scripts").resolve()))
import memoria_errores as memoria  # noqa: E402


class Memoria(unittest.TestCase):
    def setUp(self):
        self.consulta = json.loads(Path("docs/manual/ejemplos/consulta-memoria.json").read_text())
        self.base = json.loads(Path("memoria/errores.json").read_text())

    def cli(self, entrada, *args, codigo=0):
        proceso = subprocess.run(
            [sys.executable, "-I", "-B", "scripts/memoria_errores.py", "WP-028", *args],
            input=entrada, capture_output=True, timeout=10, check=False)
        self.assertEqual(proceso.returncode, codigo, proceso.stderr)
        self.assertNotIn(b"PRIVADO", proceso.stderr + proceso.stdout)
        self.assertNotIn(b"Traceback", proceso.stderr)
        if codigo:
            self.assertFalse(proceso.stdout)
            self.assertTrue(proceso.stderr)
        else:
            self.assertFalse(proceso.stderr)
            return json.loads(proceso.stdout)

    def buscar(self, tarea):
        return memoria.consultar(dict(self.consulta, tarea=tarea), "WP-028", self.base)

    def test_ejemplo_real_y_clave_duplicada_como_unica_diferencia(self):
        datos = json.dumps(self.consulta).encode()
        salida = self.cli(datos)
        self.assertEqual(salida["wp"], "WP-028")
        self.assertEqual([x["id"] for x in salida["avisos"]], ["ERR-001"])
        self.assertNotIn("alterar otros campos", str(salida))
        self.cli(b'{"version":1,' + datos[1:], codigo=2)

    def test_recuperacion_de_cada_caso_y_trazabilidad(self):
        tareas = ["comprobar claves repetidas", "Leer ciclos de corrección",
                  "procesar opciones de CLI", "importar JSONL",
                  "aceptar tarifa desconocida", "preparar plan de pruebas",
                  "generar un paquete ciego"]
        self.assertGreaterEqual(len({x["origen"] for x in self.base["errores"]}), 5)
        for i, tarea in enumerate(tareas, 1):
            with self.subTest(tarea=tarea):
                aviso = self.buscar(tarea)["avisos"][0]
                self.assertEqual(aviso["id"], f"ERR-{i:03}")
                self.assertTrue(aviso["motivos"])
                for campo in ("error", "causa", "prevencion", "riesgo"):
                    self.assertTrue(aviso[campo].strip())
                self.assertEqual(aviso["fuente"], f'evidence/{aviso["origen"]}/ciclos.md')
                self.assertIn(aviso["hallazgo"], Path(aviso["fuente"]).read_text())
                ruta, metodo = aviso["prueba"].split("::")
                self.assertIn("def " + metodo + "(", Path(ruta).read_text())

    def test_acentos_forma_descompuesta_y_puntuacion(self):
        for tarea in ("CICLOS DE CORRECCION", "Ciclos-de-correccio\u0301n"):
            self.assertEqual(self.buscar(tarea), self.buscar("ciclos de corrección"))

    def test_sin_coincidencias_ni_subcadenas(self):
        for tarea in ("calcular una media", "prejsonl temporal", "tarifa siempre desconocida"):
            salida = self.buscar(tarea)
            self.assertEqual((salida["estado"], salida["avisos"], salida["omitidos"]),
                             ("sin_coincidencias", [], 0))

    def test_orden_relevancia_riesgo_id_limite_y_estabilidad(self):
        for i, caso in enumerate(self.base["errores"]):
            caso["senales"] = ["validar"]
            caso["riesgo"] = "medio" if i != 3 else "alto"
        self.base["errores"][2]["senales"].append("wp")
        resultado = self.buscar("validar WP")
        self.assertEqual([x["id"] for x in resultado["avisos"]],
                         ["ERR-003", "ERR-004", "ERR-001"])
        self.assertEqual(resultado["omitidos"], len(self.base["errores"]) - 3)
        self.base["errores"].reverse()
        self.assertEqual(resultado, self.buscar("validar WP WP"))

    def test_retirar_conserva_historial_sin_recomendar(self):
        self.base["errores"][0]["estado"] = "retirado"
        self.assertEqual(self.buscar("claves repetidas")["estado"], "sin_coincidencias")

    def test_no_refleja_texto_ni_toma_opciones_extra(self):
        datos = json.dumps(dict(self.consulta, tarea="PRIVADO claves duplicadas")).encode()
        self.cli(datos)
        self.cli(datos, "--ruta=PRIVADO", codigo=2)
        self.cli(datos, "WP-028", codigo=2)

    def test_consulta_cerrada_y_acotada(self):
        for cambio in ({"wp": "WP-029"}, {"version": True}, {"version": 1.0},
                       {"ruta": "PRIVADO"}, {"tarea": ["PRIVADO"]}, {"tarea": "   "},
                       {"tarea": "!"}, {"tarea": "x"*2001}, {"tarea": "\ud800"}):
            self.cli(json.dumps(dict(self.consulta, **cambio)).encode(), codigo=2)
        for entrada in (b"\xff", b"[]", b"["*3000, b'{"a":', json.dumps(self.consulta).encode()+b" "*16384):
            self.cli(entrada, codigo=2)
        with self.assertRaises(ValueError):
            memoria.consultar(dict(self.consulta, wp="WP-28"), "WP-28", self.base)

    def test_registro_integro_aunque_no_coincida(self):
        for campo, valor in (("id", "ERR-001"), ("id", "otro"), ("estado", "borrado"),
                             ("origen", "../WP-022"), ("hallazgo", "H99"), ("riesgo", True),
                             ("prevencion", " "), ("senales", ["a", "Á"]), ("senales", []),
                             ("senales", "texto"), ("causa", "a"*501), ("extra", 3),
                             ("prueba", "../../otro::test_x"), ("prueba", "test_inexistente")):
            with self.subTest(campo=campo, valor=valor):
                base = copy.deepcopy(self.base)
                base["errores"][-1][campo] = valor
                with self.assertRaises(ValueError):
                    memoria.consultar(self.consulta, "WP-028", base)

    def test_origen_y_prueba_deben_corresponder(self):
        self.base["errores"][0]["prueba"] = self.base["errores"][-1]["prueba"]
        with self.assertRaises(ValueError):
            self.buscar("claves repetidas")

    def test_registro_ausente_vacio_o_danado(self):
        for base in ({}, {"version": True, "errores": []}, dict(self.base, errores=[]),
                     dict(self.base, errores=self.base["errores"]*200)):
            with self.assertRaises(ValueError):
                memoria.consultar(self.consulta, "WP-028", base)
        for datos in (b'{"id":1,"id":2}', b'{}' + b' '*200000):
            with self.assertRaises(ValueError):
                memoria.leer(io.BytesIO(datos), 200000)
        with patch.object(memoria, "cargar", side_effect=OSError("PRIVADO")), \
             patch.object(sys, "stderr", new_callable=io.StringIO) as error, \
             patch.object(sys, "stdout", new_callable=io.StringIO) as salida, \
             patch.object(sys, "stdin") as entrada:
            entrada.buffer = io.BytesIO(json.dumps(self.consulta).encode())
            self.assertEqual(memoria.main(["WP-028"]), 2)
            self.assertEqual(salida.getvalue(), "")
            self.assertNotIn("PRIVADO", error.getvalue())
