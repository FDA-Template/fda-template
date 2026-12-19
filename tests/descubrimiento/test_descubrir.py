"""Aceptación de WP-029 con fuentes sintéticas y casos de la FDA."""
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path("scripts").resolve()))
import descubrir as d  # noqa: E402

EJEMPLO = "tests/descubrimiento/ejemplo"
CONSULTA = Path("docs/manual/ejemplos/descubrimiento.json").read_bytes()


class Descubrimiento(unittest.TestCase):
    def cli(self, entrada=CONSULTA, args=("WP-029", EJEMPLO), codigo=0):
        proc = subprocess.run([sys.executable, "-I", "-B", "scripts/descubrir.py", *args],
                              input=entrada, capture_output=True, timeout=15, check=False)
        self.assertEqual(proc.returncode, codigo, proc.stderr)
        self.assertNotIn(b"PRIVADO", proc.stderr + proc.stdout)
        self.assertNotIn(b"Traceback", proc.stderr)
        if codigo:
            self.assertFalse(proc.stdout)
            self.assertTrue(proc.stderr)
        else:
            self.assertFalse(proc.stderr)
            return json.loads(proc.stdout)

    def test_media_renombrada_primero_y_homonimo_aparte(self):
        r = self.cli()
        self.assertEqual((r["wp"], r["archivos"], r["omitidos"]), ("WP-029", 3, 0))
        buena, dudosa = r["resultados"]
        self.assertEqual((buena["funcion"], buena["ruta"], buena["linea"]),
                         ("centro", EJEMPLO + "/calculos.py", 4))
        self.assertIn("suma_y_longitud", buena["motivos"])
        self.assertEqual(buena["usos"], [{"ruta": EJEMPLO + "/informe.py", "linea": 5}])
        self.assertEqual(buena["pruebas"], [{"ruta": EJEMPLO + "/pruebas/caso.py", "linea": 5}])
        self.assertEqual((dudosa["funcion"], dudosa["motivos"]), ("media", ["nombre"]))
        self.assertFalse(dudosa["usos"] or dudosa["pruebas"])
        self.assertNotIn("archivo.suffix", str(r))

    def test_catalogo_fda_real_con_alias(self):
        entrada = Path("docs/manual/ejemplos/descubrimiento-fda.json").read_bytes()
        r = self.cli(entrada, ("WP-029", "scripts", "tests/regresiones"))
        primera = r["resultados"][0]
        self.assertEqual((primera["funcion"], primera["ruta"]),
                         ("validar_catalogo", "scripts/regresiones.py"))
        for campo, ruta, texto in (("usos", "scripts/regresiones.py", "validar_catalogo(catalogo)"),
                                  ("pruebas", "tests/regresiones/test_regresiones.py",
                                   "r.validar_catalogo(lista)")):
            lineas = Path(ruta).read_text().splitlines()
            self.assertTrue(any(x["ruta"] == ruta and lineas[x["linea"]-1].strip() == texto
                                for x in primera[campo]))

    def test_sinonimos_documentacion_y_palabras_enteras(self):
        fuentes = {"src/a.py": 'def average(x): pass\ndef mediana(x): pass\n'
                               'def centro(x):\n    """Calcula el promedio."""\n    pass'}
        for tarea in ("calcular la MEDIA", "promedio", "mean"):
            r = d.buscar(tarea, fuentes)
            self.assertEqual({x["funcion"] for x in r["resultados"]}, {"average", "centro"})
        self.assertEqual(d.buscar("exportar citas", fuentes)["estado"], "sin_coincidencias")

    def test_forma_de_calculo_requiere_misma_serie(self):
        for codigo in ("return sum(a) / len(b)", "return sum(a) * len(a)",
                       "def otra(): return sum(a) / len(a)"):
            self.assertFalse(d.buscar("media", {"a.py": "def centro(a,b):\n    "+codigo})["resultados"])

    def test_acentos_orden_y_limites(self):
        fuentes = {f"m{i}.py": "def validar_catalogo(): pass\n" + "validar_catalogo()\n"*12
                   for i in range(8)}
        r = d.buscar("validar el CATA\u0301LOGO", fuentes)
        self.assertEqual(r, d.buscar("validar catálogo", dict(reversed(list(fuentes.items())))))
        self.assertEqual((len(r["resultados"]), r["omitidos"]), (5, 3))
        self.assertEqual([x["ruta"] for x in r["resultados"]], [f"m{i}.py" for i in range(5)])
        self.assertEqual(len(r["resultados"][0]["usos"]), 10)
        self.assertEqual(r["resultados"][0]["usos_omitidos"], 2)

    def test_modulos_homonimos_y_sombreado(self):
        fuentes = {"a/util.py": "async def reservar(): pass\nasync def uso(): await reservar()",
                   "b/util.py": "def reservar(): pass",
                   "test_reserva.py": "from b.util import reservar as crear\ncrear()",
                   "otro.py": "import util\nutil.reservar()",
                   "oculto.py": "import a.util as u\ndef local(u): u.reservar()",
                   "libre.py": "reservar()"}
        a, b = d.buscar("reservar", fuentes)["resultados"]
        self.assertEqual(a["usos"], [{"ruta": "a/util.py", "linea": 2}])
        self.assertFalse(a["pruebas"] or b["usos"])
        self.assertEqual(b["pruebas"], [{"ruta": "test_reserva.py", "linea": 2}])

    def test_no_importa_ni_ejecuta_ni_reproduce_fuentes(self):
        datos = {"src/a.py": 'raise RuntimeError("PRIVADO")\ndef calcular(x="PRIVADO"): pass'}
        with patch("builtins.exec", side_effect=AssertionError), \
             patch("importlib.import_module", side_effect=AssertionError):
            r = d.buscar("calcular", datos)
        self.assertEqual(r["resultados"][0]["funcion"], "calcular")
        self.assertNotIn("PRIVADO", str(r))

    def test_clave_repetida_como_unica_diferencia(self):
        self.cli()
        self.cli(b'{"version":1,' + CONSULTA[1:], codigo=2)

    def test_identidad_y_rutas_antes_de_leer(self):
        for args in ((), ("WP-029",), ("WP-029", "WP-029", EJEMPLO),
                     ("WP-029", EJEMPLO, "WP-029"), ("WP-029", EJEMPLO, EJEMPLO),
                     ("WP-029", EJEMPLO, "tests"), ("WP-029", "tests", EJEMPLO),
                     ("WP-029", "../PRIVADO"), ("WP-029", "/tmp"), ("WP-029", ".git"),
                     ("WP-029", "scripts/../tests"), ("WP-029", "src/secrets")):
            with self.subTest(args=args):
                self.cli(args=args, codigo=2)

    def test_rechaza_enlaces_y_limita_lectura(self):
        with patch.object(Path, "is_symlink", return_value=True), \
             patch.object(Path, "open", side_effect=AssertionError):
            with self.assertRaises(ValueError):
                d.recoger([EJEMPLO])
        with patch.object(d, "MAX_ARCHIVO", 10):
            with self.assertRaises(ValueError):
                d.recoger([EJEMPLO])
        with patch.object(d, "MAX_TOTAL", 30):
            with self.assertRaises(ValueError):
                d.recoger([EJEMPLO])

    def test_consulta_cerrada_sin_eco(self):
        for cambio in ({"wp": "WP-028"}, {"version": True}, {"extra": "PRIVADO"},
                       {"tarea": []}, {"tarea": "   "}, {"tarea": "x"*2001}):
            self.cli(json.dumps(dict(json.loads(CONSULTA), **cambio)).encode(), codigo=2)
        for entrada in (b"\xff", b"["*3000, CONSULTA + b" "*16384):
            self.cli(entrada, codigo=2)
        self.cli(json.dumps(dict(json.loads(CONSULTA), tarea="PRIVADO")).encode())

    def test_error_de_sintaxis_no_da_resultados_parciales(self):
        fuentes = {"a.py": "def centro(): pass", "b.py": "PRIVADO def !"}
        with self.assertRaises((ValueError, SyntaxError)):
            d.buscar("centro", fuentes)
        with patch.object(d, "recoger", return_value=(fuentes, 0)), \
             patch.object(sys, "stdin") as entrada, patch.object(sys, "stdout") as salida, \
             patch.object(sys, "stderr") as error:
            entrada.buffer.read.return_value = CONSULTA
            self.assertEqual(d.main(["WP-029", EJEMPLO]), 2)
            salida.write.assert_not_called()
            self.assertNotIn("PRIVADO", str(error.write.call_args_list))

    def test_definiciones_repetidas_no_se_reparten_la_misma_llamada(self):
        fuentes = {"src/base.py": "def reservar(): pass\ndef reservar(): pass",
                   "src/uso.py": "from base import reservar\nreservar()"}
        r = d.buscar("reservar", fuentes)
        self.assertEqual(len(r["resultados"]), 2)
        for c in r["resultados"]:
            self.assertFalse(c["usos"])
            self.assertTrue(c["definicion_ambigua"])

    def test_filtro_y_cobertura_antes_de_abrir(self):
        with patch.object(Path, "is_dir", side_effect=AssertionError):
            for raices in (["scripts", "scripts"], ["scripts", "WP-029"], ["WP-029", "scripts"]):
                with self.assertRaises(ValueError):
                    d.recoger(raices)
        with patch.object(Path, "iterdir", return_value=iter([Path("scripts/secrets.py"),
                                                             Path("scripts/regresiones.py")])):
            fuentes, n = d.recoger(["scripts"])
            self.assertEqual((list(fuentes), n), (["scripts/regresiones.py"], 1))
        with patch.object(Path, "iterdir", return_value=iter([Path("scripts/falso.py")])), \
             patch.object(Path, "is_symlink", side_effect=lambda: next(enlaces)), \
             patch.object(Path, "open", side_effect=AssertionError):
            enlaces = iter([False, True])
            with self.assertRaises(ValueError):
                d.recoger(["scripts"])

    def test_c1_alias_condicional_no_se_atribuye(self):
        for alternativa in ("import src.b as u", "from src import b as u"):
            with self.subTest(alternativa=alternativa):
                fuentes = {"src/a.py": "def reservar(): pass", "src/b.py": "def reservar(): pass",
                           "src/uso.py": f"import src.a as u\nif condicion:\n    {alternativa}\nu.reservar()"}
                a, b = d.buscar("reservar", fuentes)["resultados"]
                self.assertEqual((a["usos"], b["usos"]), ([], []))

    def test_c1_submodulos_de_una_raiz_conservan_llamadas(self):
        for cabecera in ("import src.a\nimport src.b", "import src.b\nimport src.a"):
            with self.subTest(cabecera=cabecera):
                fuentes = {"src/a.py": "def reservar(): pass", "src/b.py": "def reservar(): pass",
                           "src/uso.py": cabecera + "\nsrc.a.reservar()\nsrc.b.reservar()"}
                a, b = d.buscar("reservar", fuentes)["resultados"]
                self.assertEqual(a["usos"], [{"ruta": "src/uso.py", "linea": 3}])
                self.assertEqual(b["usos"], [{"ruta": "src/uso.py", "linea": 4}])
