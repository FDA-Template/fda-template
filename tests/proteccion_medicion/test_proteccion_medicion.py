"""WP-045. Oráculo de la CLI local y de los documentos contratados."""
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path.cwd()
SCRIPT = ROOT / "scripts/proteccion_medicion.py"
MANUAL = ROOT / "docs/manual"
CHAPTER = "28-proteccion-medicion.md"
WP = "WP-900"
INVALID = {"estado": "invalido"}


def lote(ident="L1", **changes):
    return dict({"id": ident, "intervenciones": 2, "minutos": 7,
                 "correcciones": 1, "incidencias": ["A"] * 6}, **changes)


def medicion(*lotes, origen="sintetico"):
    return {"wp": WP, "origen": origen, "lotes": list(lotes)}


def totales(lotes=1, intervenciones=2, minutos=7, correcciones=1,
            incidencias=6, causas=1, recurrencias=0, origen="sintetico"):
    return dict(origen=origen, lotes=lotes, intervenciones=intervenciones,
                minutos=minutos, correcciones=correcciones, incidencias=incidencias,
                causas=causas, recurrencias=recurrencias)


def politica(**changes):
    return dict({"wp": WP, "origen": "sintetico", "principal": "main",
                 "destino": "main", "via": "push", "revision": False,
                 "controles": True}, **changes)


class ProteccionMedicion(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.directorio = Path(temporal.name)
        self.assertTrue(SCRIPT.is_file(), "Falta la CLI de WP-045")

    def verificar(self, modo, entrada, esperado, codigo=0, wp=WP, extra=()):
        raw = entrada if isinstance(entrada, bytes) else json.dumps(entrada).encode()
        p = subprocess.run([sys.executable, "-IB", SCRIPT, wp, modo, *extra],
                           input=raw, cwd=self.directorio, capture_output=True,
                           env={"PATH": "", "HOME": str(self.directorio)}, timeout=10)
        self.assertEqual(p.returncode, codigo, (p.stdout, p.stderr))
        self.assertEqual(p.stderr, b"")
        # La serialización canónica distingue bool de int, y null de cero.
        def unico(pares):
            self.assertEqual(len(pares), len(dict(pares)))
            return dict(pares)
        obtenido = json.loads(p.stdout.decode("utf-8"), object_pairs_hook=unico)
        self.assertEqual(json.dumps(obtenido, sort_keys=True), json.dumps(esperado, sort_keys=True))
        self.assertEqual(list(self.directorio.iterdir()), [])

    def test_politica_para_ambas_principales(self):
        for principal, via, revision, controles in itertools.product(
                ("main", "trunk"), ("push", "pr"), (False, True), (False, True)):
            with self.subTest(principal=principal, via=via, revision=revision, controles=controles):
                entrada = politica(principal=principal, destino=principal, via=via,
                                   revision=revision, controles=controles)
                decision = "permitir" if via == "pr" and revision and controles else "denegar"
                self.verificar("politica", entrada, {"simulado": decision})
        for principal, destino in (("main", "trunk"), ("trunk", "main"), ("M", "x_" + "Z" * 62)):
            self.verificar("politica", politica(principal=principal, destino=destino),
                           {"simulado": "fuera_de_politica"})

    def test_causas_por_lote_y_no_por_incidencia(self):
        primero = lote()
        segundo = lote("L2", incidencias=["A", "A", "B"])
        self.verificar("medir", medicion(primero), totales())
        self.verificar("medir", medicion(primero, segundo), totales(2, 4, 14, 2, 9, 2, 1))
        tercero = lote("L3", incidencias=["B", "A", "B"])
        self.verificar("medir", medicion(primero, segundo, tercero),
                       totales(3, 6, 21, 3, 12, 2, 3))

    def test_desconocidos_independientes_y_cohortes_separadas(self):
        for origen in ("sintetico", "real", "sintetico"):
            # Todos los valores proceden del generador sintético, incluso la etiqueta de control.
            with self.subTest(etiqueta=origen):
                self.verificar("medir", medicion(lote(minutos=None, incidencias=[]), origen=origen),
                               totales(minutos=None, incidencias=0, causas=0, origen=origen))
        self.verificar("medir", medicion(lote(), lote("L2", intervenciones=None, incidencias=None)),
                       totales(2, None, 14, 2, None, None, None))
        self.verificar("medir", medicion(lote(correcciones=None)), totales(correcciones=None))

    def test_esquema_y_limites_politica(self):
        for cambio in ({"origen":"real"}, {"wp":"WP-001"}, {"destino":"a/otra"},
                       {"principal":"á"}, {"principal":"A"*65}, {"destino":""},
                       {"revision":1}, {"controles":0}, {"via":"merge"}, {"extra":0}):
            with self.subTest(cambio=cambio):
                self.verificar("politica", politica(**cambio), INVALID, 2)
        entrada = politica()
        del entrada["controles"]
        self.verificar("politica", entrada, INVALID, 2)
        self.verificar("politica", politica(), INVALID, 2, extra=("otra",))
        self.verificar("otra", politica(), INVALID, 2)
        self.verificar("politica", politica(wp="WP-90"), INVALID, 2, wp="WP-90")

    def test_medicion_rechaza_lotes_y_causas_invalidos(self):
        for cambios in ({"minutos":None, "correcciones":-1}, {"intervenciones":False},
                        {"minutos":1.5}, {"incidencias":["A",""]}, {"incidencias":["A"*33]},
                        {"incidencias":["A"]*1001}, {"incidencias":"A"}, {"id":"a/b"},
                        {"extra":True}):
            with self.subTest(campos=list(cambios)):
                self.verificar("medir", medicion(lote(**cambios)), INVALID, 2)
        for entrada in (medicion(lote(), lote()), medicion(), medicion(lote(), origen="mixto"),
                        medicion(*[lote(str(i)) for i in range(101)]),
                        dict(medicion(lote()), wp="WP-001")):
            with self.subTest(lotes=len(entrada["lotes"])):
                self.verificar("medir", entrada, INVALID, 2)
        self.verificar("medir", medicion(lote(id="A"*32, incidencias=["B"*32]*1000)),
                       totales(incidencias=1000))

    def test_documentos_json_malformados_o_demasiado_grandes(self):
        for modo, datos, campo in (("politica", politica(), b'"revision": false'),
                                   ("medir", medicion(lote()), b'"minutos": 7')):
            bruto = json.dumps(datos).encode()
            self.assertEqual(bruto.count(campo), 1)
            self.verificar(modo, bruto.replace(campo, campo+b", "+campo), INVALID, 2)
            self.verificar(modo, bruto.ljust(128*1024+1, b" "), INVALID, 2)
            self.verificar(modo, b"\xff", INVALID, 2)

    def test_politica_observada_sin_operaciones_externas(self):
        # La CLI real usa stdin normal. El observador registra y corta cualquier intento
        # de red, de iniciar procesos o de escribir en el sistema de archivos.
        observador = """
import os, runpy, sys
intentos = []
def observar(evento, args):
    escritura = evento == 'open' and args[2] & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC)
    if escritura or evento.startswith(('socket.', 'subprocess.', 'os.exec', 'os.spawn')) or evento in (
            'os.system', 'os.mkdir', 'os.remove', 'os.rename', 'os.rmdir', 'os.link', 'os.symlink',
            'os.chmod', 'os.truncate'):
        intentos.append(evento)
        raise RuntimeError('Operación externa')
sys.argv = sys.argv[1:]
sys.path.insert(0, os.path.dirname(sys.argv[0]))
sys.addaudithook(observar)
try:
    runpy.run_path(sys.argv[0], run_name='__main__')
finally:
    if intentos:
        raise AssertionError(intentos)
"""
        for modo, entrada, esperado in (("politica", politica(), {"simulado": "denegar"}),
                                       ("medir", medicion(lote()), totales())):
            p = subprocess.run([sys.executable, "-IB", "-c", observador, SCRIPT, WP, modo],
                               input=json.dumps(entrada).encode(), cwd=self.directorio,
                               capture_output=True, timeout=10,
                               env={"PATH": "", "HOME": str(self.directorio)})
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(json.loads(p.stdout), esperado)


class Documentos(unittest.TestCase):
    def test_apertura_fijada(self):
        for nombre, sha in (
            ("work-packages/WP-045-proteccion-medicion.md",
             "e2c5e0a73080ca1ffd6094d320dec76ebe0e1f945ddd3bc16d78aa0b36fb6234"),
            ("evidence/WP-045/instancia.md",
             "3ff3a81f0ccc1f71ab3a9331afda97f461aea2776ad5528543c79d800dc7d5ba")):
            with self.subTest(nombre=nombre):
                self.assertEqual(hashlib.sha256((ROOT/nombre).read_bytes()).hexdigest(), sha)

    def test_indice_solo_fila_del_capitulo(self):
        lineas = (MANUAL/"MANUAL.md").read_text(encoding="utf-8").splitlines()
        inicio = lineas.index("## Índice") + 1
        while inicio < len(lineas) and not lineas[inicio].strip():
            inicio += 1
        self.assertEqual(lineas[inicio:inicio + 2], ["| Documento | Cuándo leerlo |", "|---|---|"])
        propias = []
        for fila in lineas[inicio + 2:]:
            if not fila.startswith("|"):
                break
            celda = fila.split("|")[1].strip()
            if celda.startswith("[28 ") or celda.endswith((f"]({CHAPTER})", f"](./{CHAPTER})")):
                propias.append(celda)
        self.assertEqual(len(propias), 1)
        self.assertRegex(propias[0], r"^\[28 — [^\]]+\]\((?:\./)?28-proteccion-medicion\.md\)$")
        self.assertTrue((MANUAL/CHAPTER).is_file())

    def test_capitulo_operativo(self):
        capitulo = (MANUAL/CHAPTER).read_text(encoding="utf-8").lower()
        for concepto in (r"push", r"\bpr\b|pull request", r"main", r"revisi|aprob",
                         r"control|check", r"alcance|per[ií]metro", r"permis|derecho|privilegio",
                         r"excepci|bypass|elusi", r"cost|precio|tarifa", r"rever|restaur|volver",
                         r"evidenc|comprob|verific", r"denominador|base de c[aá]lculo",
                         r"incidenc", r"recurr", r"sint[eé]tic"):
            with self.subTest(concepto=concepto):
                self.assertRegex(capitulo, concepto)
