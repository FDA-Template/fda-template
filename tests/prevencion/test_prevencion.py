"""WP-043. Caja negra con FDA_INTEGRADA apuntando a la distribución revisada."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path.cwd()
WP = "WP-900"
REV_FDA = "77840e2f09b9fe32a972d169f6535f7ff3473381"
MEMORIA = "b5a6f0cd31ac4d39a0830414db820b48b1ab04f9632e1ac704bea56199f816a3"
GUIA, OTRA = "docs/guia.md", "docs/otra.md"
CONOCIDA = "scripts/coste_fases.py"
METODOS = ("test_c1_gobierno_permitido_por_contrato", "test_c1_transiciones_de_permiso",
           "test_c1_ejecutable_nuevo")
ESTADOS = {0: "apto", 1: "pendiente", 2: "invalido"}

# Este lanzador observa el evento del intérprete que crea el subproceso. No sustituye
# ninguna herramienta ni le suministra salidas. Todas las llamadas permitidas se ejecutan.
OBSERVADOR = """
import json, os, runpy, sys
registro, programa, *opciones = sys.argv[1:]
def observar(evento, args):
    if evento == 'subprocess.Popen':
        comando = args[1]
        if not isinstance(comando, (list, tuple)):
            comando = [comando]
        with open(registro, 'a', encoding='utf-8') as salida:
            print(json.dumps([os.fsdecode(a) for a in comando]), file=salida)
sys.argv = [programa, *opciones]
sys.path.insert(0, os.path.dirname(programa))
sys.addaudithook(observar)
runpy.run_path(programa, run_name='__main__')
"""


def serializar(obj):
    return (json.dumps(obj, ensure_ascii=False) + "\n").encode()


def huella(bruto):
    return hashlib.sha256(bruto).hexdigest()


def unico(pares):
    resultado = dict(pares)
    if len(pares) != len(resultado):
        raise ValueError("Claves duplicadas en salida")
    return resultado


class Prevencion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (ROOT/"scripts/prevencion.py").is_file():
            raise AssertionError("Falta scripts/prevencion.py")
        cls.fda = Path(os.environ["FDA_INTEGRADA"]).resolve(strict=True)
        if cls.fda == ROOT.resolve():
            raise AssertionError("FDA_INTEGRADA debe ser una distribución externa")
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.base = Path(temp.name).resolve()
        plantilla = cls.base/"plantilla"
        plantilla.mkdir()
        cls.env = {"PATH": os.defpath, "HOME": str(cls.base), "LC_ALL": "C",
                   "TMPDIR": str(cls.base), "GIT_CONFIG_NOSYSTEM": "1",
                   "GIT_CONFIG_GLOBAL": os.devnull, "GIT_TEMPLATE_DIR": str(plantilla),
                   "GIT_ALLOW_PROTOCOL": "", "GIT_TERMINAL_PROMPT": "0",
                   "GIT_OPTIONAL_LOCKS": "0"}
        if cls.git(cls.fda, "rev-parse", "HEAD").decode().strip() != REV_FDA:
            raise AssertionError("FDA_INTEGRADA tiene una revisión distinta a la contratada")
        if huella((cls.fda/"memoria/errores.json").read_bytes()) != MEMORIA:
            raise AssertionError("El registro de la FDA de control no coincide")

        cls.repo = cls.base/"candidata"
        shutil.copytree(ROOT, cls.repo, symlinks=True,
                        ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
        cls.git(cls.repo, "init", "--quiet")
        cls.git(cls.repo, "config", "--local", "core.hooksPath", os.devnull)
        cls.git(cls.repo, "config", "--local", "user.name", "Ensayo")
        cls.git(cls.repo, "config", "--local", "user.email", "ensayo@example.invalid")
        cls.git(cls.repo, "config", "--local", "protocol.allow", "never")
        cls.muestras = {GUIA: b"Guia sintetica A\n", OTRA: b"Guia sintetica B\n",
                        CONOCIDA: (ROOT/CONOCIDA).read_bytes()}
        for ruta in (GUIA, OTRA):
            (cls.repo/ruta).write_bytes(cls.muestras[ruta])
        cls.git(cls.repo, "add", "--all")
        cls.git(cls.repo, "commit", "--quiet", "-m", "Instancia sintetica de QA")
        cls.oid = cls.git(cls.repo, "rev-parse", "HEAD").decode().strip()

    @classmethod
    def git(cls, cwd, *args):
        return subprocess.run(["git", "-c", "core.hooksPath="+os.devnull,
                               "-c", "core.fsmonitor=false", *args], cwd=cwd,
                              env=cls.env, capture_output=True, check=True, timeout=30).stdout

    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=self.base)
        self.addCleanup(temp.cleanup)
        self.custodia = Path(temp.name)

    def sellar(self, cambios=(GUIA, OTRA), rutas=None, con_recibo=True, tarea="clave duplicada",
               cambiar_salida=None, cambiar_recibo=None, cambiar_entrada=None):
        # La acreditación sintética se obtiene leyendo los blobs *en* la revisión comprobada.
        rutas = list(cambios if rutas is None else rutas)
        for nombre in ("entrada.json", "recibo.json", "salida.json"):
            (self.custodia/nombre).unlink(missing_ok=True)
        casos = []
        for n, ruta in enumerate(rutas, start=1):
            self.assertEqual(self.git(self.repo, "show", self.oid+":"+ruta), self.muestras[ruta])
            casos.append(dict(id=f"D{n}", rutas=[ruta], resultado="ok"))
        salida = dict(wp=WP, oid=self.oid, casos=casos)
        if cambiar_salida:
            cambiar_salida(salida)
        recibo_sha = None
        if con_recibo:
            salida_raw = serializar(salida)
            (self.custodia/"salida.json").write_bytes(salida_raw)
            recibo = dict(wp=WP, oid=self.oid, salida_sha256=huella(salida_raw),
                          total=len(casos), correctas=len(casos), rutas=rutas)
            if cambiar_recibo:
                cambiar_recibo(recibo)
            recibo_raw = serializar(recibo)
            (self.custodia/"recibo.json").write_bytes(recibo_raw)
            recibo_sha = huella(recibo_raw)
        entrada = dict(wp=WP, oid=self.oid, tarea=tarea, riesgo="bajo",
                       cambios=list(cambios), recibo_sha256=recibo_sha)
        if cambiar_entrada:
            cambiar_entrada(entrada)
        raw = serializar(entrada)
        (self.custodia/"entrada.json").write_bytes(raw)
        return huella(raw)

    def cli(self, etiqueta, ancla, codigos, *, oid=None, fda=None, extra=(), observar=False):
        args = [sys.executable, "-IB", self.repo/"scripts/prevencion.py", WP, oid or self.oid,
                fda or self.fda, self.custodia, ancla, *extra]
        registro = self.base/(self.custodia.name+".procesos")
        if observar:
            args[2:2] = ["-c", OBSERVADOR, registro]
        p = subprocess.run(args, cwd=self.repo, env=self.env, capture_output=True,
                           timeout=150, stdin=subprocess.DEVNULL)
        print(f"{etiqueta} | {p.returncode} | {p.stdout.decode('utf-8', 'replace').strip()}", flush=True)
        self.assertIn(p.returncode, codigos, (p.stdout, p.stderr))
        self.assertEqual(p.stderr, b"")
        self.assertEqual(json.loads(p.stdout.decode("utf-8"), object_pairs_hook=unico),
                         {"estado": ESTADOS[p.returncode]})
        if observar:
            comandos = [json.loads(linea) for linea in registro.read_text(encoding="utf-8").splitlines()]
            # Se publican solo las herramientas, su modo y la cantidad observada.
            memorias = [c for c in comandos if any(Path(a).name == "memoria_errores.py" for a in c)]
            selectores = [c for c in comandos if any(Path(a).name == "regresiones_auto.py" for a in c)]
            suites = [c for c in comandos if "unittest" in c]
            print(f"observación de hijos directos | memoria={len(memorias)} | "
                  f"selector={len(selectores)} | unittest={len(suites)}", flush=True)
            # Si se delega a otro proceso, el observador de este intérprete no ve
            # sus nietos. Se conservan los controles independientes de resultado.
            if memorias:
                self.assertGreaterEqual(len(memorias), 4)
                self.assertTrue(all(WP in c for c in memorias))
            if selectores:
                self.assertTrue(all("ejecutar" in c and "plan" not in c for c in selectores))

    def herramienta(self, raiz, args, entrada, etiqueta):
        p = subprocess.run([sys.executable, "-IB", *args], cwd=raiz, env=self.env,
                           input=serializar(entrada), capture_output=True, timeout=150)
        print(f"{etiqueta} | {p.returncode} | {p.stdout.decode('utf-8').strip()}", flush=True)
        return p.returncode, json.loads(p.stdout.decode("utf-8"), object_pairs_hook=unico)

    def test_fuentes_reales_memoria_y_tres_regresiones(self):
        for tarea, ident, metodo in (("rutas de gobierno", "ERR-008", METODOS[0]),
                                     ("permiso ejecutable", "ERR-009", METODOS[1]),
                                     ("calcular una media", None, None),
                                     ("clave duplicada", "ERR-001",
                                      "test_clave_wp_repetida_como_unica_diferencia")):
            with self.subTest(tarea=tarea):
                codigo, doc = self.herramienta(self.fda, ["scripts/memoria_errores.py", WP],
                                               dict(version=1, wp=WP, tarea=tarea), tarea)
                self.assertEqual((codigo, doc["wp"], doc["omitidos"]), (0, WP, 0))
                self.assertEqual(doc["estado"], "revisar" if ident else "sin_coincidencias")
                self.assertEqual([a["id"] for a in doc["avisos"]], [ident] if ident else [])
                if ident:
                    aviso = doc["avisos"][0]
                    self.assertTrue(aviso["prueba"].endswith("::"+metodo))
                    if ident != "ERR-001":
                        self.assertEqual((aviso["origen"], aviso["fuente"]),
                                         ("WP-039", "evidence/WP-039/ciclos.md"))
        args = [sys.executable, "-IB", "-m", "unittest", "discover", "-s", "tests/cumplimiento",
                "-p", "test_cumplimiento.py", "-v"]
        for metodo in METODOS:
            args.extend(["-k", metodo])
        p = subprocess.run(args, cwd=self.fda, env=self.env, capture_output=True, timeout=150)
        texto = p.stderr.decode("utf-8")
        print(f"tres métodos reales | {p.returncode}\n{p.stdout.decode()}\n{texto}", flush=True)
        self.assertEqual(p.returncode, 0, texto)
        self.assertRegex(texto, r"Ran 3 tests? in ")
        self.assertTrue(texto.rstrip().endswith("\nOK"))
        for metodo in METODOS:
            self.assertRegex(texto, rf"(?m)^{metodo} \([^\n]+\) \.\.\. ok$")

    def selector(self, raiz, modo, cambios):
        return self.herramienta(raiz, ["scripts/regresiones_auto.py", WP, modo],
                                dict(version=1, wp=WP, riesgo="bajo", cambios=list(cambios)),
                                f"selector real {modo}")

    def test_selector_real_distingue_plan_ejecucion_y_huecos(self):
        cambios = [CONOCIDA, GUIA]
        for modo in ("plan", "ejecutar"):
            codigo, informe = self.selector(self.fda, modo, cambios)
            self.assertEqual((codigo, informe["estado"], informe["modo"], informe["wp"]),
                             (1, "incompleta_o_fallida", modo, WP))
            self.assertEqual(informe["sin_cobertura"], [2])
            n = informe["seleccionadas"]
            self.assertGreater(n, 0)
            self.assertEqual(len(informe["casos"]), n)
            self.assertEqual(informe["correctas"], n if modo == "ejecutar" else 0)
            self.assertEqual(informe["pendientes"], [])
            esperado = "correcta" if modo == "ejecutar" else "prevista"
            self.assertTrue(all(c["estado"] == esperado for c in informe["casos"]))
        self.cli("mixto con cobertura exclusiva del hueco",
                 self.sellar(cambios=cambios, rutas=[GUIA]), {0})

    def test_cobertura_completa_faltante_y_ausente(self):
        self.cli("control dos huecos cubiertos", self.sellar(), {0}, observar=True)
        self.cli("uno de dos huecos", self.sellar(rutas=[GUIA]), {1})
        self.cli("huecos sin recibo", self.sellar(con_recibo=False), {1})

    def test_sin_huecos_un_recibo_declarado_tambien_se_verifica(self):
        self.cli("selección real completa sin recibo", self.sellar((CONOCIDA,), con_recibo=False), {0})
        ancla = self.sellar((CONOCIDA,))
        with (self.custodia/"salida.json").open("ab") as f:
            f.write(b" ")
        self.cli("recibo presentado sin huecos y bytes distintos", ancla, {2})

    def test_sha_identidades_y_fuentes_declaradas(self):
        ancla = self.sellar()
        self.cli("ancla ajena", "0"*64, {2})
        self.cli("OID discordante", ancla, {2}, oid="0"*40)
        self.cli("aridad", ancla, {2}, extra=("otro",))
        for nombre in ("salida.json", "recibo.json"):
            with self.subTest(nombre=nombre):
                ancla = self.sellar()
                path = self.custodia/nombre
                path.write_bytes(path.read_bytes()+b" ")
                self.cli("bytes ajenos "+nombre, ancla, {2})
        ancla = self.sellar()
        path = self.custodia/"salida.json"
        renombrado = path.with_suffix(".original")
        path.rename(renombrado)
        self.cli("salida declarada ausente", ancla, {2})
        path.symlink_to(renombrado)
        self.cli("salida enlazada con bytes idénticos", ancla, {2})

    def test_conciliacion_de_recibos_resellados(self):
        variantes = (
            ("WP de entrada", dict(cambiar_entrada=lambda e:e.update(wp="WP-901")), {2}),
            ("OID de recibo", dict(cambiar_recibo=lambda r:r.update(oid="0"*40)), {2}),
            ("WP de salida", dict(cambiar_salida=lambda s:s.update(wp="WP-901")), {2}),
            ("total no coincide", dict(cambiar_recibo=lambda r:r.update(total=3)), {1,2}),
            ("entero booleano", dict(cambiar_recibo=lambda r:r.update(correctas=True)), {2}),
            ("ID repetido", dict(cambiar_salida=lambda s:s["casos"][1].update(id="D1")), {2}),
            ("no ejecutada", dict(cambiar_salida=lambda s:s["casos"][0].update(resultado="prevista")), {1,2}),
            ("regresión directa", dict(cambiar_salida=lambda s:s["casos"][0].update(resultado="fallo")), {1,2}),
            ("unión no coincide", dict(cambiar_recibo=lambda r:r.update(rutas=[GUIA])), {1,2}),
            ("etiqueta ajena al esquema", dict(cambiar_entrada=lambda e:e.update(estado="apto")), {2}),
        )
        for etiqueta, cambios, codigos in variantes:
            with self.subTest(etiqueta=etiqueta):
                self.cli(etiqueta, self.sellar(**cambios), codigos)

    def test_documento_duplicado_y_limite_de_entrada(self):
        self.sellar()
        ruta = self.custodia/"entrada.json"
        original = ruta.read_bytes()
        clave = b'"wp": "WP-900"'
        self.assertEqual(original.count(clave), 1)
        for etiqueta, raw in (("clave repetida", original.replace(clave, clave+b", "+clave)),
                              ("entrada supera 128 KiB", original.ljust(128*1024+1, b" "))):
            with self.subTest(etiqueta=etiqueta):
                ruta.write_bytes(raw)
                self.cli(etiqueta, huella(raw), {2})

    def test_consulta_del_encargo_con_omisiones(self):
        tarea = "clave duplicada, fila truncada, opciones repetidas, rutas de gobierno, permiso ejecutable"
        codigo, resultado = self.herramienta(self.fda, ["scripts/memoria_errores.py", WP],
                                             dict(wp=WP, version=1, tarea=tarea), "encargo con omisiones")
        self.assertEqual(codigo, 0)
        self.assertGreater(resultado["omitidos"], 0)
        self.cli("omisión comprobada por la memoria real", self.sellar(tarea=tarea), {1,2})

    def test_registro_modificado_y_fallo_real_seleccionado(self):
        copia = self.custodia.parent/("fda-"+self.custodia.name)
        shutil.copytree(self.fda, copia, symlinks=True)
        path = copia/"memoria/errores.json"
        original = path.read_bytes()
        path.write_bytes(original+b" ")
        self.cli("registro con huella distinta", self.sellar(), {2}, fda=copia)
        path.write_bytes(original)
        # Sólo se cambia un importe del ejemplo de costes en una *copia*. Ningún
        # programa ni método se reemplaza. El selector histórico da fallos genuinos.
        path = copia/"docs/manual/ejemplos/coste-fases.json"
        ejemplo = json.loads(path.read_bytes())
        ejemplo["eventos"][0]["usd"] = "0.91"
        path.write_bytes(serializar(ejemplo))
        cambios = [CONOCIDA, GUIA]
        codigo, informe = self.selector(copia, "ejecutar", cambios)
        self.assertEqual(codigo, 1)
        self.assertEqual(informe["sin_cobertura"], [2])
        self.assertGreater(informe["seleccionadas"], informe["correctas"])
        self.assertTrue(informe["pendientes"])
        self.assertTrue(any(c["estado"] in ("fallo", "error") for c in informe["casos"]))
        # Una distribución alterada puede rechazarse antes de ejecutar. Si se llega
        # al selector, su regresión también impide presentar pese a cubrir ambas rutas.
        self.cli("selección fallida con recibo completo", self.sellar(cambios), {1,2}, fda=copia)


class Documentos(unittest.TestCase):
    def test_interfaz_rechaza_invocacion_sin_argumentos(self):
        programa = ROOT/"scripts/prevencion.py"
        self.assertTrue(programa.is_file(), "La base carece de la CLI de prevención")
        p = subprocess.run([sys.executable, "-IB", programa], cwd=ROOT, capture_output=True,
                           stdin=subprocess.DEVNULL, timeout=150)
        self.assertEqual(p.returncode, 2, (p.stdout, p.stderr))
        self.assertEqual(p.stderr, b"")
        self.assertEqual(json.loads(p.stdout.decode("utf-8"), object_pairs_hook=unico),
                         {"estado": "invalido"})

    def test_apertura_fijada(self):
        for archivo, sha in (
                ("work-packages/WP-043-prevencion.md", "4c428afb5c9e156c6c5f5b418150f9be2cdd6dc4954ceaa401dff371bfc16298"),
                ("evidence/WP-043/instancia.md", "0c64c880a510df2d32e87fc30ce5f07107bfadde00a30c37c8326eaa5b2fd3a1")):
            self.assertEqual(huella((ROOT/archivo).read_bytes()), sha)

    def test_indice_y_piloto(self):
        manual = ROOT/"docs/manual"
        capitulo = "26-prevencion.md"
        patron = re.compile(rb"\]\((?:\./)?" + re.escape(capitulo.encode()) + rb"\)")
        lineas = (manual/"MANUAL.md").read_text(encoding="utf-8").splitlines()
        inicio = lineas.index("## Índice") + 1
        while inicio < len(lineas) and not lineas[inicio].strip():
            inicio += 1
        self.assertEqual(lineas[inicio:inicio + 2], ["| Documento | Cuándo leerlo |", "|---|---|"])
        propias = []
        for fila in lineas[inicio + 2:]:
            if not fila.startswith("|"):
                break
            celda = fila.split("|")[1].strip()
            if celda.startswith("[26 ") or celda.endswith((f"]({capitulo})", f"](./{capitulo})")):
                propias.append(celda)
        self.assertEqual(len(propias), 1)
        self.assertRegex(propias[0], r"^\[26 — [^\]]+\]\((?:\./)?26-prevencion\.md\)$")
        self.assertTrue((manual/capitulo).is_file())
        self.assertRegex((manual/"09-piloto-supervisado.md").read_bytes(), patron)
        contenido = (manual/capitulo).read_text(encoding="utf-8").lower()
        for patron_texto in (r"ancla|huella", r"independien|extern", r"\bqa\b|pruebas independientes",
                             r"ruta", r"recibo", r"selecc|regres", r"memoria", r"oid|revisi[oó]n"):
            self.assertRegex(contenido, patron_texto)
