"""Aceptación de WP-031. Git solo en lectura y casos sintéticos en memoria."""
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path("scripts").resolve()))
sys.path.insert(0, str(Path("tests/duplicaciones").resolve()))
import duplicaciones as dup  # noqa: E402
import medir  # noqa: E402


ANTES = "ce68a6ad95a55029e0ac751e8a68abd5c8f9d0f0"
DESPUES = "43ef163ec12059ad4a7f3e2768281e20b6e30b96"
BASE = "def media(xs):\n    return sum(xs) / len(xs)"
OTRA = "def valor(datos):\n    return sum(datos) / len(datos)"
INICIO = {"src/a.py": BASE}


class Duplicaciones(unittest.TestCase):
    def cli(self, *args, codigo=0):
        proc = subprocess.run([sys.executable, "-I", "-B", "scripts/duplicaciones.py", *args],
                              capture_output=True, timeout=30, check=False)
        self.assertEqual(proc.returncode, codigo, proc.stderr)
        self.assertNotIn(b"PRIVADO", proc.stdout + proc.stderr)
        self.assertNotIn(b"Traceback", proc.stderr)
        if codigo:
            self.assertFalse(proc.stdout)
            self.assertTrue(proc.stderr)
        else:
            self.assertFalse(proc.stderr)
            return json.loads(proc.stdout)

    def test_historial_real_y_avisos_sin_veto(self):
        r = self.cli("WP-031", ANTES, DESPUES, "scripts")
        self.assertEqual((r["wp"], r["base"], r["candidata"]), ("WP-031", ANTES, DESPUES))
        self.assertEqual(r["estado"], "revisar")
        self.assertTrue(any(x["tipo"] == "igualdad_invertida" and
                            x["original"]["ruta"] == "scripts/diagnostico.py" and
                            x["nueva"]["ruta"] == "scripts/regresiones.py" and
                            x["nueva"]["funcion"] == "objeto" for x in r["avisos"]))
        self.assertGreater(r["archivos_candidata"], r["archivos_base"])

    def test_exacta_en_archivo_nuevo_anterior_alfabeticamente(self):
        r = dup.comparar(INICIO, {**INICIO, "src/aa/0.py": "\n\n"+BASE})
        self.assertEqual(len(r["avisos"]), 1)
        copia = r["avisos"][0]
        self.assertEqual(copia["tipo"], "exacta")
        self.assertEqual(copia["original"]["ruta"], "src/a.py")
        self.assertEqual(copia["nueva"]["linea"], 3)
        self.assertEqual((copia["antes"], copia["ahora"]), (1, 2))

    def test_cambio_interno_y_renombrado(self):
        anterior = {"src/a.py": BASE + "\n" + OTRA.replace("sum", "min")}
        r = dup.comparar(anterior, {"src/a.py": BASE + "\n" + OTRA})
        aviso, = r["avisos"]
        self.assertEqual((aviso["tipo"], aviso["nueva"]["funcion"]), ("renombrada", "valor"))

    def test_dos_altas_y_metodos_asincronos(self):
        a = "class A:\n    async def listar(self, n):\n        datos = await self.leer(n)\n        return sorted(datos)"
        b = a.replace("class A", "class B").replace("listar", "cargar").replace("datos", "filas")
        r = dup.comparar({}, {"src/a.py": a, "src/b.py": b})
        aviso, = r["avisos"]
        self.assertEqual(aviso["tipo"], "renombrada")
        self.assertEqual(aviso["original"]["funcion"], "A.listar")
        self.assertEqual(aviso["nueva"]["funcion"], "B.cargar")

    def test_traslado_borrado_y_herencia(self):
        duplicadas = {**INICIO, "src/b.py": OTRA}
        for actual in ({}, INICIO, duplicadas, {"src/c.py": BASE, "src/d.py": OTRA},
                       {**duplicadas, "src/a.py": "# comentario\n" + BASE}):
            self.assertEqual(dup.comparar(duplicadas, actual)["avisos"], [])
        r = dup.comparar(duplicadas, {**duplicadas, "src/0.py": OTRA})
        aviso, = r["avisos"]
        self.assertEqual((aviso["antes"], aviso["ahora"]), (2, 3))
        self.assertEqual(aviso["nueva"]["ruta"], "src/0.py")
        self.assertEqual(aviso["tipo"], "exacta")

    def test_traslado_y_alta_en_mismo_cambio(self):
        r = dup.comparar(INICIO, {"src/0.py": OTRA, "src/z.py": BASE})
        aviso, = r["avisos"]
        self.assertEqual(aviso["nueva"]["ruta"], "src/0.py")
        self.assertEqual(aviso["original"]["ruta"], "src/z.py")

    def test_orden_y_recorte_visible(self):
        entradas = {f"src/m{i}.py": BASE for i in range(30)}
        r = dup.comparar(INICIO, {**INICIO, **entradas})
        self.assertEqual(r, dup.comparar(INICIO, dict(reversed(list({**INICIO, **entradas}.items())))))
        self.assertEqual((len(r["avisos"]), r["omitidos"]), (20, 10))

    def test_similitudes_y_medicion(self):
        r = medir.medir()
        self.assertEqual((r["casos"], r["duplicaciones"], r["legitimos"]), (15, 7, 8))
        self.assertEqual(r["detalle"]["falsas_alarmas"], ["reglas_independientes"])
        self.assertEqual(r["detalle"]["omisiones"], ["media_con_paso_extra"])
        self.assertEqual((r["deteccion"], r["tasa_falsas_alarmas"]), (6/7, 1/8))

    def test_globales_atributos_y_parametros_no_se_confunden(self):
        for otra in ("def otra(y): return global_y + y",
                     "def otra(y): return y + y", "def otra(y): return y - global_x"):
            r = dup.comparar({}, {"src/a.py": "def f(x): return x + global_x\n" + otra})
            self.assertFalse(r["avisos"])

    def test_no_ejecuta_ni_publica_literales(self):
        fuente = 'raise ValueError("PRIVADO")\ndef f(x): return x + "PRIVADO"'
        with patch("builtins.exec", side_effect=AssertionError), \
             patch("importlib.import_module", side_effect=AssertionError):
            r = dup.comparar({}, {"src/a.py": fuente, "src/b.py": fuente})
        self.assertEqual(len(r["avisos"]), 1)
        self.assertNotIn("PRIVADO", str(r))

    def test_argumentos_ambitos_y_revisiones(self):
        for args in ((), ("WP-31", ANTES, DESPUES, "scripts"),
                     ("WP-031", ANTES, DESPUES, "scripts", "scripts"),
                     ("WP-031", ANTES, DESPUES, "scripts", "WP-031"),
                     ("WP-031", ANTES, DESPUES, "WP-031", "scripts"),
                     ("WP-031", ANTES, DESPUES, "../PRIVADO"),
                     ("WP-031", ANTES, DESPUES, "src/inexistente"),
                     ("WP-031", DESPUES, ANTES, "scripts"),
                     ("WP-031", "a"*40, DESPUES, "scripts"),
                     ("WP-031", ANTES, "--PRIVADO", "scripts")):
            with self.subTest(args=args):
                self.cli(*args, codigo=2)

    def test_inventario_truncado_enlace_y_limites(self):
        oid = "a"*40
        registro = f"100644 blob {oid}    18\tscripts/a.py\0"
        for datos in (registro[:-1], registro.replace("100644", "120000"),
                      registro.replace("18\t", "300000\t"), registro*2,
                      registro.replace("scripts/a.py", "src/a.py")):
            with patch.object(dup, "git", return_value=datos) as git:
                with self.assertRaises(ValueError):
                    dup.fuentes(ANTES, ["scripts"])
                self.assertEqual(git.call_count, 1)

    def test_sintaxis_invalida_sin_salida_parcial(self):
        with patch.object(dup, "fuentes", return_value=({**INICIO, "scripts/b.py": "PRIVADO !"}, 0)), \
             patch.object(sys, "stderr") as error, patch.object(sys, "stdout") as salida:
            self.assertEqual(dup.main(["WP-031", ANTES, DESPUES, "scripts"]), 2)
            salida.write.assert_not_called()
            self.assertNotIn("PRIVADO", str(error.write.call_args_list))

    def test_literal_atributo_y_orden_de_parametros_con_calculo(self):
        for fuente in ("def g(a,b): return a.importe * b + 3",
                       "def g(a,b): return a.coste * b + 2",
                       "def g(a,b): return b.importe * a + 2"):
            caso = {"src/base.py": "def f(x,y): return x.importe * y + 2", "src/alta.py": fuente}
            self.assertFalse(dup.comparar({}, caso)["avisos"])

    def test_inventario_excluye_directorios_y_valida_tamano_real(self):
        oid = "a"*40
        fila = f"100644 blob {oid}    18\tscripts/a.py\0"
        with patch.object(dup, "git", return_value=fila.replace("a.py", "vendor/a.py")) as git:
            self.assertEqual(dup.fuentes(ANTES, ["scripts"]), ({}, 1))
            self.assertEqual(git.call_count, 1)
        with patch.object(dup, "git", side_effect=[fila, "corto"]):
            with self.assertRaises(ValueError):
                dup.fuentes(ANTES, ["scripts"])

    def test_raiz_anidada_sustituida_por_enlace_no_es_borrado(self):
        oid = "a"*40
        with patch.object(dup, "git", side_effect=["", f"120000 blob {oid}\tsrc\0"]):
            with self.assertRaises(ValueError):
                dup.fuentes(ANTES, ["src/ventas"])

    def test_sin_avisos_misma_revision_explicita(self):
        salida = self.cli("WP-031", DESPUES, DESPUES, "scripts")
        self.assertEqual((salida["estado"], salida["avisos"]), ("sin_avisos", []))
        self.assertEqual(salida["funciones_base"], salida["funciones_candidata"])

    def test_c1_arbol_valido_pero_modulo_no_compilable(self):
        for codigo in ('return "PRIVADO"', 'def f(x, x): return x + "PRIVADO"'):
            for lado in ("base", "candidata"):
                with self.subTest(codigo=codigo.split()[0], lado=lado):
                    bien = ({"scripts/a.py": BASE}, 0)
                    mal = ({"scripts/a.py": BASE, "scripts/b.py": codigo}, 0)
                    fotos = [mal, bien] if lado == "base" else [bien, mal]
                    with patch.object(dup, "fuentes", side_effect=fotos), \
                         patch.object(sys, "stderr") as error, patch.object(sys, "stdout") as salida:
                        self.assertEqual(dup.main(["WP-031", ANTES, DESPUES, "scripts"]), 2)
                        salida.write.assert_not_called()
                        self.assertNotIn("PRIVADO", str(error.write.call_args_list))
                        self.assertNotIn("Traceback", str(error.write.call_args_list))
