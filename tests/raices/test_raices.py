import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path.cwd().resolve()
P = "paquete_demo"
OPT = ("--paquete", P)
ARGS = (P, *OPT)
WP = "WP-035"
D, R, G = "descubrir", "reutilizacion", "duplicaciones"
QUERY = dict(version=1, wp=WP, tarea="Calcular la media")
FN = "raise AssertionError('fuente ejecutada')\ndef media(xs):\n    return sum(xs) / len(xs)\n"
REF = f"{P}/calculos.py:2"
TEST = f"{P}/test_media.py:2"


class Raices(unittest.TestCase):
    def setUp(self):
        tmp = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()).resolve(strict=True)
        carpeta = tempfile.TemporaryDirectory(dir=tmp)
        self.addCleanup(carpeta.cleanup)
        self.dir = Path(carpeta.name).resolve(strict=True)
        self.env = dict(PATH=os.defpath, HOME=str(self.dir), TMPDIR=str(self.dir),
                        GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, LC_ALL="C")
        self.ejemplo = json.loads((ROOT / "docs/manual/ejemplos/reutilizacion-media.json").read_bytes())
        self.base = dict(QUERY, requisitos=self.ejemplo["requisitos"])
        self.write(f"{P}/calculos.py", FN)
        llamada = f"from {P}.calculos import media\n"
        self.write(f"{P}/uso.py", llamada + "valor = media([1])\n")
        self.write(f"{P}/test_media.py", llamada + "def test_media(): assert media([1]) == 1\n")
        self.write("src/otro.py", "x = 1\n")

    def write(self, ruta, texto):
        path = self.dir / ruta
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(texto, encoding="utf-8")
        return path

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=QA", "-c", "user.email=qa@example.invalid", *args],
            cwd=self.dir, env=self.env, stderr=subprocess.PIPE, text=True).strip()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "inventario")
        return self.git("rev-parse", "HEAD")

    def inicio(self):
        self.git("init", "-q", "--template=")
        return self.commit()

    def cli(self, script, args, datos=None, rc=0, wp=WP):
        entrada = datos if isinstance(datos, bytes) else json.dumps(datos).encode() if datos is not None else b""
        p = subprocess.run([sys.executable, "-IB", str(ROOT / "scripts" / (script + ".py")), wp, *args],
                           cwd=self.dir, env=self.env, input=entrada, capture_output=True)
        self.assertEqual(p.returncode, rc, (script, args, p.stderr, p.stdout[:300]))
        if rc == 2:
            self.assertFalse(p.stdout.strip())
        else:
            return json.loads(p.stdout)

    def plan(self, huella):
        ficha = dict(relacion="aplicable", observado=self.base["requisitos"], motivo="Coincide.", prueba=TEST)
        return dict(self.base, huella=huella, evaluaciones={REF: ficha}, opcion="reutilizar", elegida=REF,
                    motivo="Coincide.", alternativa="Crear otra función.", prueba_prevista="Probar la media.",
                    preservar=None, consumidores=[], contraste=None)

    def lectores(self, args, rev, rc):
        for script, prefijo, datos in ((D, (), QUERY), (R, ("preparar",), self.base),
                                       (G, (rev, "HEAD"), None)):
            with self.subTest(script=script, args=args):
                self.cli(script, (*prefijo, *args), datos, rc)

    def test_descubrimiento_y_plan(self):
        self.write(f"{P}/Private/ignorar.py", "sintaxis inválida!")
        d = self.cli(D, ARGS, QUERY)
        self.assertEqual((d["archivos"], d["raices"], d["estado"]), (3, [P], "revisar"))
        c, = d["resultados"]
        self.assertEqual((c["ruta"], c["linea"], c["funcion"]), (f"{P}/calculos.py", 2, "media"))
        for campo, archivo in (("usos", "uso.py"), ("pruebas", "test_media.py")):
            self.assertEqual(c[campo], [dict(ruta=f"{P}/{archivo}", linea=2)])
        prep = self.cli(R, ("preparar", *ARGS), self.base)
        self.assertEqual(set(prep["candidatas"]), {REF})
        fuentes = {f"{P}/{n}": (self.dir / P / n).read_text() for n in ("calculos.py", "uso.py", "test_media.py")}
        material = [self.base, [P], [c], 0, fuentes, {"paquete": P}]
        huella = hashlib.sha256(json.dumps(material, sort_keys=True).encode()).hexdigest()
        self.assertEqual(prep["huella"], huella)
        plan = self.plan(huella)
        self.assertEqual(self.cli(R, ("revisar", *ARGS), plan)["estado"], "coherente")
        self.cli(R, ("revisar", P), plan, 2)
        for args in ((P, "src", *OPT), ("src", *ARGS)):
            self.assertIn("actualizar_busqueda", self.cli(R, ("revisar", *args), plan, 1)["pendientes"])
        self.assertEqual(self.cli(R, ("preparar", P, "src", *OPT), self.base)["huella"],
                         self.cli(R, ("preparar", "src", *ARGS), self.base)["huella"])

    def test_historico(self):
        raiz = "tests/descubrimiento/ejemplo"
        shutil.copytree(ROOT / raiz, self.dir / raiz)
        plan = self.ejemplo
        base = {k: plan[k] for k in self.base}
        d = self.cli(D, (raiz,), {k: base[k] for k in QUERY}, wp=base["wp"])
        rutas = {s["ruta"] for c in d["resultados"] for s in [c, *c["usos"], *c["pruebas"]]}
        material = [base, [raiz], d["resultados"], d["omitidos"],
                    {r: (self.dir / r).read_bytes().decode("utf-8-sig") for r in rutas}]
        ref = hashlib.sha256(json.dumps(material, sort_keys=True).encode()).hexdigest()
        prep = self.cli(R, ("preparar", raiz), base, wp=base["wp"])
        self.assertEqual(prep["huella"], ref)
        self.assertEqual(set(prep["candidatas"]), set(plan["evaluaciones"]))
        rc = int(ref != plan["huella"])
        informe = self.cli(R, ("revisar", raiz), plan, rc, base["wp"])
        self.assertEqual(informe["pendientes"], ["actualizar_busqueda"] if rc else [])

    def test_copia_git(self):
        rev = self.inicio()
        self.write(f"{P}/copia.py", FN)
        self.commit()
        aviso, = self.cli(G, (rev, "HEAD", *ARGS))["avisos"]
        self.assertEqual((aviso["tipo"], aviso["original"]["ruta"], aviso["nueva"]["ruta"]),
                         ("exacta", f"{P}/calculos.py", f"{P}/copia.py"))

    def test_autoridad(self):
        self.write(f"{P}/parte/x.py", "")
        self.write("src/A/x.py", "")
        rev = self.inicio()
        self.lectores(("src/A", *ARGS), rev, 0)
        for args in ((P,), ("src", *OPT), (P, P, *OPT), (P, "--paquete"), (*ARGS, *OPT),
                     (*ARGS, "src"), (P, f"--paquete={P}"), (P, "--paquete", P.upper()),
                     (P.upper(), "--paquete", P.upper()), (f"{P}/parte", *OPT),
                     (f"{P}/parte", "--paquete", f"{P}/parte"), (P, f"{P}/parte", *OPT),
                     ("src/A", "src/a", *ARGS), ("src/../src", *ARGS)):
            self.lectores(args, rev, 2)
        for script, prefijo, datos in ((D, (), QUERY), (R, ("preparar",), self.base)):
            self.cli(script, (*prefijo, P), dict(datos, paquete=P), 2)

    def test_nombres(self):
        nombres = ("_A9", "type", "a" * 100, "a" * 101, "2abc", "área", "a-b", ".oculto",
                   "class", "match", "case", "_", "Src", "src", "SeCrEtS", "credentials")
        for nombre in nombres:
            self.write(f"{nombre}/m.py", FN)
        rev = self.inicio()
        for nombre in nombres:
            self.lectores((nombre, "--paquete", nombre), rev, 0 if nombre in nombres[:3] else 2)

    def test_ancestro_en_ambas_revisiones(self):
        args = ("src/padre/hijo", *ARGS)
        ausente = self.inicio()
        valida = self.write("src/padre/hijo/f.py", FN)
        existe = self.commit()
        self.cli(G, (ausente, existe, *args))
        shutil.rmtree(valida.parent.parent)
        (self.dir / "src/padre").symlink_to("../" + P, target_is_directory=True)
        enlace = self.commit()
        self.cli(G, (existe, enlace, *args), rc=2)
        (self.dir / "src/padre").unlink()
        self.write("src/padre/hijo/f.py", FN)
        vuelta = self.commit()
        self.cli(G, (enlace, vuelta, *args), rc=2)
        shutil.rmtree(valida.parent.parent)
        self.cli(G, (vuelta, self.commit(), *args))

    def test_enlaces_locales(self):
        ruta = self.dir / P / "calculos.py"
        for crear in (lambda p: p.symlink_to(ruta), lambda p: os.link(ruta, p)):
            enlace = self.dir / P / "otro.py"
            self.cli(D, ARGS, QUERY)
            crear(enlace)
            self.cli(D, ARGS, QUERY, 2)
            enlace.unlink()

    def test_limites_raices(self):
        partes = ["src"] + ["a"] * 12
        self.write("/".join(partes + ["f.py"]), FN)
        extras = [f"src/d{i}" for i in range(8)]
        for ruta in extras:
            self.write(ruta + "/f.py", FN)
        rev = self.inicio()
        for n in (12, 13):
            self.lectores(("/".join(partes[:n]), *ARGS), rev, 0 if n == 12 else 2)
        for n in (7, 8):
            self.lectores((*extras[:n], *ARGS), rev, 0 if n == 7 else 2)

    def test_limites_stdin(self):
        for script, prefijo, datos, limite in ((D, (), QUERY, 16384), (R, ("preparar",), self.base, 65536)):
            entrada = json.dumps(datos).encode().ljust(limite)
            self.cli(script, (*prefijo, *ARGS), entrada)
            self.cli(script, (*prefijo, *ARGS), entrada + b" ", 2)

    def test_limites_inventario(self):
        for caso in ("archivo", "total", "fuentes", "profundidad", "entradas"):
            with self.subTest(caso=caso):
                shutil.rmtree(self.dir / P)
                if caso in ("archivo", "total"):
                    n, tam = (1, 256000) if caso == "archivo" else (16, 250000)
                    for i in range(n):
                        ruta = self.write(f"{P}/f{i}.py", "#" * tam)
                elif caso == "profundidad":
                    ruta = self.write(P + "/d" * 22 + "/f.py", "")
                else:
                    n = 400 if caso == "fuentes" else 5000
                    for i in range(n):
                        self.write(f"{P}/{i}" + (".py" if i == 0 or caso == "fuentes" else ".txt"), "")
                self.cli(D, ARGS, QUERY)
                if caso in ("archivo", "total"):
                    with ruta.open("ab") as flujo:
                        flujo.write(b"#")
                elif caso == "profundidad":
                    ruta.rename(self.write(str(ruta.parent / "d/f.py"), ""))
                else:
                    self.write(f"{P}/extra.py", "")
                self.cli(D, ARGS, QUERY, 2)
