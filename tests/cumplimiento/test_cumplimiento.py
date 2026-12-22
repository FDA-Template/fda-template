"""Oráculo de caja negra de WP-039. Solo usa Git local y objetos sintéticos."""

import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


FDA = Path(__file__).resolve().parents[2]
CONTROL = FDA / "scripts" / "cumplimiento.py"
WP = "WP-101"
RAMA = "wp/WP-101-prueba"
CONTRATO = "work-packages/WP-101-prueba.md"
PROYECTO = "ensayo/demo"
FABRICA = "FDA-Template/fda-template"
PROTEGIDOS = (
    "work-packages/ACTIVE", ".github/workflows/ensayo.yml", ".claude/config",
    ".codex/config", ".agents/config", "CODEOWNERS", "docs/CODEOWNERS",
    "CLAUDE.md", "AGENTS.md", "fda.lock.json",
)
TEXTO = ("# Ensayo\n\n## Archivos permitidos\n- work-packages/WP-101*.md\n"
         "- entrega/**\n" + "".join("- " + p + "\n" for p in PROTEGIDOS)
         + "\n## Archivos prohibidos\n- entrega/reservado/**\n").encode()
PERFIL = {
    "revision": "998770f3a3554d9e9869c898d2e78cba9c2bc6d7",
    "verificador": "scripts/ciclo_supervisado.py",
    "sha256": "686719cb3b6e40c11005cf6673e234d30d67fb21e65f6d28a5c5d5223f18bd34",
    "roles": {"plan": "gpt-6.2-astra", "autor": "gpt-6.2-astra",
              "qa": "gpt-6.2-astra", "revision": "gpt-6.3-astra",
              "coordinacion": "Codex"},
    "contextos_separados": True, "revision_solo_lectura": True,
    "seguridad": True, "correcciones": 2, "producto_autorizado": False,
    "publicacion": False, "autofusion": False, "entrada": "docs/PROCESO-FDA.md",
}


def huella(datos):
    return hashlib.sha256(datos).hexdigest()


def serializar(objeto):
    return (json.dumps(objeto, ensure_ascii=True) + "\n").encode()


def escribir(raiz, nombre, datos):
    ruta = raiz / nombre
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_bytes(datos)


class Expediente:
    def __init__(self, raiz, entorno, proyecto=PROYECTO, lock=None,
                 en_contrato=None, en_candidata=None):
        raiz.mkdir()
        self.repo = raiz / "repo"
        self.repo.mkdir()
        self.entorno = entorno
        self.custodia = raiz / "custodia"
        self.custodia.mkdir()
        self.git("init", "--quiet")
        self.git("symbolic-ref", "HEAD", "refs/heads/" + RAMA)
        self.git("config", "--local", "user.name", "Ensayo")
        self.git("config", "--local", "user.email", "ensayo@example.invalid")
        defecto = {"project": proyecto, "repository": "https://github.com/" + FABRICA,
                   "revision": PERFIL["revision"], "perfil_local": PERFIL,
                   "manual": "docs/PROCESO-FDA.md", "target_branch": "main"}
        lock_bytes = serializar(defecto if lock is None else lock)
        if proyecto != FABRICA or lock is not None:
            escribir(self.repo, "fda.lock.json", lock_bytes)
        # Si alguien importa uno de estos archivos del destino quedará constancia.
        senuelo = (b"from pathlib import Path\n"
                   b"Path(__file__).with_name('EJECUTADO').write_bytes(b'si')\n")
        for modulo in ("ciclo_supervisado", "scope_rules", "cumplimiento"):
            escribir(self.repo, "scripts/" + modulo + ".py", senuelo)
        escribir(self.repo, "ajeno.txt", b"texto para el renombre\n")
        self.base = self.commit("base")
        escribir(self.repo, CONTRATO, TEXTO)
        if en_contrato:
            en_contrato(self)
        self.contractual = self.commit("contrato")
        escribir(self.repo, "entrega/muestra.txt", b"muestra\n")
        if en_candidata:
            en_candidata(self)
        self.candidata = self.commit("entrega")
        # Esta prueba observa el objeto de la candidata, sin ejecutar su árbol.
        objeto = self.git("show", self.candidata + ":entrega/muestra.txt")
        if objeto != b"muestra\n":
            raise AssertionError("El objeto Git no contiene la muestra esperada")
        self.pruebas = ("OK lectura del blob entrega/muestra.txt " + self.candidata
                        + " sha256=" + huella(objeto) + "\n").encode()
        self.perfil = copy.deepcopy(PERFIL)
        self.qa = {"wp": WP, "candidata": self.candidata, "rol": "qa",
                   "modelo": "gpt-6.2-astra", "contexto": "/ensayo/qa",
                   "resultado": "conforme", "total": 1, "correctas": 1}
        self.revision = {"wp": WP, "candidata": self.candidata, "rol": "revision",
                         "modelo": "gpt-6.3-astra", "contexto": "/ensayo/revision",
                         "resultado": "conforme", "seguridad": True, "solo_lectura": True}
        self.manifiesto = {
            "version": 1, "proyecto": proyecto, "wp": WP, "rama": RAMA,
            "base": self.base, "base_contrato": self.contractual,
            "candidata": self.candidata, "contrato": CONTRATO,
            "contrato_sha256": huella(TEXTO),
            "lock_sha256": None if proyecto == FABRICA else huella(lock_bytes),
            "contexto_plan": "/ensayo/plan", "contexto_autor": "/ensayo/autor",
        }

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repo, env=self.entorno,
                              check=True, capture_output=True, timeout=10).stdout

    def commit(self, nombre):
        self.git("add", "-A")
        self.git("commit", "--quiet", "-m", nombre)
        return self.git("rev-parse", "HEAD").decode("ascii").strip()

    def sellar(self, archivo=None, cambios=None, transformar=None):
        """Recalcula las referencias dependientes para aislar la diferencia causal."""
        datos = {"pruebas.txt": self.pruebas}

        def guardar(nombre, original):
            copia = original.copy()
            if nombre == archivo and cambios:
                copia.update(cambios)
            bruto = serializar(copia)
            datos[nombre] = transformar(bruto) if nombre == archivo and transformar else bruto
            return huella(datos[nombre])

        if archivo == "pruebas.txt" and transformar:
            datos[archivo] = transformar(datos[archivo])
        pruebas = huella(datos["pruebas.txt"])
        perfil = guardar("perfil.json", self.perfil)
        qa = guardar("qa.json", dict(self.qa, pruebas_sha256=pruebas))
        revision = guardar("revision.json", dict(self.revision, qa_sha256=qa))
        ancla = guardar("manifiesto.json", dict(self.manifiesto, perfil_sha256=perfil,
                        pruebas_sha256=pruebas, qa_sha256=qa, revision_sha256=revision))
        for nombre, contenido in datos.items():
            escribir(self.custodia, nombre, contenido)
        return ancla


class Cumplimiento(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not CONTROL.is_file():
            raise AssertionError("Falta scripts/cumplimiento.py en la copia FDA")

    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name).resolve()
        plantillas = self.raiz / "plantillas"
        plantillas.mkdir()
        self.entorno = {"PATH": os.defpath, "HOME": str(self.raiz), "LC_ALL": "C",
                        "TMPDIR": str(self.raiz), "GIT_CONFIG_NOSYSTEM": "1",
                        "GIT_CONFIG_GLOBAL": os.devnull, "GIT_TERMINAL_PROMPT": "0",
                        "GIT_TEMPLATE_DIR": str(plantillas), "GIT_ALLOW_PROTOCOL": ""}
        self.numero = 0
        self.valido = self.crear()
        self.comprobar(self.valido, 0, "control de familia")

    def crear(self, **opciones):
        self.numero += 1
        return Expediente(self.raiz / str(self.numero), self.entorno, **opciones)

    def cli(self, args, esperado, caso, control=CONTROL):
        resultado = subprocess.run([sys.executable, "-IB", str(control), *map(str, args)],
                                   cwd=self.raiz, env=self.entorno, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, timeout=12)
        palabra = (b"CONFORME\n", b"DENEGADO\n", b"USO\n")[esperado]
        self.assertEqual((resultado.returncode, resultado.stdout), (esperado, palabra), caso)
        print(f"{caso} | {resultado.returncode} | {palabra.decode().strip()}", flush=True)

    def comprobar(self, exp, codigo, caso, **opciones):
        self.cli([exp.repo, exp.custodia, exp.sellar(**opciones)], codigo, caso)

    def test_perfiles_y_lectura_de_objetos(self):
        self.comprobar(self.crear(proyecto=FABRICA), 0, "FDA sin lock")
        exp = self.valido
        ancla = exp.sellar()
        escribir(exp.repo, CONTRATO, b"checkout distinto del objeto")
        escribir(exp.repo, "fda.lock.json", b"checkout distinto del objeto")

        def estado():
            return {p.relative_to(exp.repo): p.read_bytes() for p in exp.repo.rglob("*")
                    if p.is_file()}

        previo = estado()
        self.cli([exp.repo, exp.custodia, ancla], 0, "checkout sucio y fuentes senuelo")
        self.assertEqual(estado(), previo)
        self.assertFalse((exp.repo / "scripts/EJECUTADO").exists())

    def test_uso_y_ancla(self):
        exp = self.valido
        ancla = exp.sellar()
        args = [exp.repo, exp.custodia, ancla]
        for n in range(3):
            self.cli(args[:n], 2, f"aridad {n}")
        self.cli([*args, "extra"], 2, "argumento adicional")
        self.cli([exp.custodia, exp.repo, ancla], 1, "orden de argumentos")
        for etiqueta, valor in [("truncada", ancla[:-1]), ("mayusculas", ancla.upper()),
                                ("otra", "0" * 64)]:
            self.cli([exp.repo, exp.custodia, valor], 1, "ancla " + etiqueta)
        self.cli([self.raiz / "sin-repo", exp.custodia, ancla], 1, "repo ausente")
        self.cli([exp.repo, self.raiz / "sin-custodia", ancla], 1, "custodia ausente")

    def test_integridad_y_ausencias(self):
        exp = self.valido
        for ruta in sorted(exp.custodia.iterdir()):
            with self.subTest(nombre=ruta.name):
                ancla = exp.sellar()
                ruta.unlink()
                self.cli([exp.repo, exp.custodia, ancla], 1, ruta.name + " ausente")
                exp.sellar()
                with ruta.open("ab") as salida:
                    salida.write(b" ")
                self.cli([exp.repo, exp.custodia, ancla], 1, ruta.name + " sustituido")
        ancla = exp.sellar()
        ruta = exp.custodia / "pruebas.txt"
        destino = self.raiz / "mismos-bytes"
        ruta.rename(destino)
        ruta.symlink_to(destino)
        self.cli([exp.repo, exp.custodia, ancla], 1, "evidencia enlace simbolico")
        ruta.unlink()
        os.link(destino, ruta)
        self.cli([exp.repo, exp.custodia, ancla], 1, "evidencia enlace fisico")

    def test_esquemas_y_referencias(self):
        exp = self.valido
        casos = {
            "manifiesto.json": [("version", True), ("campo_extra", None),
                ("contexto_autor", exp.manifiesto["contexto_plan"]), ("wp", "WP-１０１"),
                ("contrato_sha256", "a" * 64), ("contrato", "work-packages/WP-101-otro.md"),
                ("base", exp.candidata), ("base", exp.git("rev-parse", "HEAD^{tree}").decode().strip()),
                ("base_contrato", exp.candidata), ("candidata", exp.contractual),
                ("rama", "wp/WP-101-otra"), ("proyecto", "ensayo/ajeno"),
                ("lock_sha256", None)],
            "qa.json": [("candidata", exp.contractual), ("wp", "WP-102"),
                ("rol", "autor"), ("modelo", "otro"), ("resultado", "pendiente"),
                ("total", 0), ("correctas", 0), ("total", 2), ("total", True),
                ("correctas", True), ("pruebas_sha256", "b" * 64),
                ("contexto", exp.manifiesto["contexto_autor"]), ("contexto", "")],
            "revision.json": [("candidata", exp.contractual), ("wp", "WP-102"),
                ("modelo", "otro"), ("solo_lectura", False), ("seguridad", False),
                ("seguridad", 1), ("contexto", exp.qa["contexto"]),
                ("contexto", "x" * 161), ("qa_sha256", "c" * 64)],
            "perfil.json": [("publicacion", True), ("autofusion", 0),
                ("correcciones", True), ("revision", "d" * 40), ("sha256", "e" * 64),
                ("verificador", "scripts/otro.py"), ("roles", dict(PERFIL["roles"], qa="otro"))],
        }
        for archivo, pares in casos.items():
            for campo, valor in pares:
                with self.subTest(archivo=archivo, campo=campo, valor=valor):
                    self.comprobar(exp, 1, f"{archivo} {campo}={valor!r}", archivo=archivo,
                                   cambios={campo: valor})
        self.comprobar(exp, 1, "cero pruebas completas", archivo="qa.json",
                       cambios={"total": 0, "correctas": 0})

    def test_bytes_no_validos(self):
        for archivo, etiqueta, funcion in [
            ("perfil.json", "duplicado anidado igual",
             lambda b: b.replace(b'"roles": {', b'"roles": {"qa": "gpt-6.2-astra", ')),
            ("manifiesto.json", "duplicado igual", lambda b: b'{"version": 1, ' + b[1:]),
            ("revision.json", "UTF-8 invalido", lambda b: b.replace(b"conforme", b"\xff")),
            ("qa.json", "constante no JSON", lambda b: b.replace(b'"total": 1', b'"total": NaN')),
            ("pruebas.txt", "registro vacio", lambda b: b""),
            ("pruebas.txt", "registro excesivo", lambda b: b"x" * (128 * 1024 + 1)),
        ]:
            with self.subTest(caso=etiqueta):
                self.comprobar(self.valido, 1, etiqueta, archivo=archivo, transformar=funcion)

    def test_rangos_y_contrato(self):
        def renombrar(exp):
            (exp.repo / "ajeno.txt").rename(exp.repo / "entrega/traslado.txt")

        def restaurar(exp):
            (exp.repo / "ajeno.txt").write_bytes(b"texto para el renombre\n")

        def fuera(exp):
            escribir(exp.repo, "ajeno.txt", b"otra version\n")

        casos = [
            ("fuera solo en diff del mandato", {"en_contrato": fuera}),
            ("fuera solo en diff contractual", {"en_contrato": fuera, "en_candidata": restaurar}),
            ("renombre con origen fuera", {"en_candidata": renombrar}),
            ("prohibido bajo permitido", {"en_candidata": lambda e:
                 escribir(e.repo, "entrega/reservado/parte.txt", b"parte")}),
            ("contrato alterado", {"en_candidata": lambda e: escribir(e.repo, CONTRATO, TEXTO + b"\n")}),
            ("contrato ausente", {"en_candidata": lambda e: (e.repo / CONTRATO).unlink()}),
            ("contrato ambiguo", {"en_contrato": lambda e:
                 escribir(e.repo, "work-packages/WP-101-otro.md", TEXTO)}),
            ("enlace de Git", {"en_candidata": lambda e:
                 (e.repo / "entrega/enlace").symlink_to("muestra.txt")}),
        ]
        for etiqueta, opciones in casos:
            with self.subTest(caso=etiqueta):
                self.comprobar(self.crear(**opciones), 1, etiqueta)

    def test_proteccion_independiente_del_contrato(self):
        for ruta in PROTEGIDOS:
            with self.subTest(ruta=ruta):
                exp = self.crear(en_candidata=lambda e: escribir(e.repo, ruta, b"cambio\n"))
                self.comprobar(exp, 1, "ruta protegida " + ruta)

    def test_gitlink_y_rama(self):
        exp = self.valido
        exp.git("checkout", "--detach", "--quiet")
        self.comprobar(exp, 1, "HEAD separado en OID correcto")
        exp.git("checkout", "--quiet", RAMA)
        exp.git("update-index", "--add", "--cacheinfo", "160000", exp.base, "entrega/modulo")
        exp.git("commit", "--quiet", "-m", "gitlink sintetico")
        oid = exp.git("rev-parse", "HEAD").decode().strip()
        self.assertEqual(exp.git("show", oid + ":entrega/muestra.txt"), b"muestra\n")
        exp.pruebas = ("OK lectura de muestra " + oid + "\n").encode()
        exp.qa["candidata"] = exp.revision["candidata"] = exp.manifiesto["candidata"] = oid
        self.comprobar(exp, 1, "gitlink permitido por nombre")

    def test_candidata_sin_cambio_efectivo(self):
        exp = self.valido
        exp.git("checkout", "--quiet", "-b", "ensayo-vacio", exp.contractual)
        exp.git("commit", "--allow-empty", "--quiet", "-m", "vacio")
        oid = exp.git("rev-parse", "HEAD").decode().strip()
        exp.git("branch", "-f", RAMA, oid)
        exp.git("checkout", "--quiet", RAMA)
        self.assertEqual(exp.git("show", oid + ":" + CONTRATO), TEXTO)
        exp.pruebas = ("OK lectura del contrato " + oid + "\n").encode()
        exp.qa["candidata"] = exp.revision["candidata"] = exp.manifiesto["candidata"] = oid
        self.comprobar(exp, 1, "commit distinto con arbol contractual identico")

    def test_identidad_y_perfil_del_lock(self):
        original = {"project": PROYECTO, "repository": "https://github.com/" + FABRICA,
                    "revision": PERFIL["revision"], "perfil_local": PERFIL}
        for clave, valor in [("project", "ensayo/ajeno"), ("revision", "a" * 40),
                             ("repository", "https://example.invalid/ensayo"),
                             ("perfil_local", dict(PERFIL, seguridad=1))]:
            with self.subTest(clave=clave):
                self.comprobar(self.crear(lock=dict(original, **{clave: valor})),
                               1, "lock " + clave)
        self.comprobar(self.crear(proyecto=FABRICA, lock=original), 1, "FDA con lock y ancla nula")

    def test_lector_de_confianza_identificado(self):
        exp = self.valido
        copia = self.raiz / "fda" / "scripts"
        copia.mkdir(parents=True)
        for fuente in CONTROL.parent.glob("*.py"):
            shutil.copyfile(fuente, copia / fuente.name)
        args = [exp.repo, exp.custodia, exp.sellar()]
        self.cli(args, 0, "copia independiente de herramientas", copia / CONTROL.name)
        with (copia / PERFIL["verificador"].split("/")[-1]).open("ab") as lector:
            lector.write(b"\n")
        self.cli(args, 1, "lector de confianza con un byte distinto", copia / CONTROL.name)

    def test_c1_gobierno_permitido_por_contrato(self):
        rutas = ("specs/adr/ADR-001.md", "specs/decisions/DEC-001.md",
                 "work-packages/_TEMPLATE.md")
        entradas = "".join("- " + ruta + "\n" for ruta in rutas).encode()
        contrato = TEXTO.replace(b"## Archivos prohibidos", entradas + b"\n## Archivos prohibidos")

        def instalar(exp):
            escribir(exp.repo, CONTRATO, contrato)

        control = self.crear(en_contrato=instalar)
        control.manifiesto["contrato_sha256"] = huella(contrato)
        self.comprobar(control, 0, "C1 contrato que permite las tres rutas sin cambiarlas")
        for ruta in rutas:
            with self.subTest(ruta=ruta):
                exp = self.crear(en_contrato=instalar, en_candidata=lambda e:
                                 escribir(e.repo, ruta, ("gobierno " + ruta + "\n").encode()))
                exp.manifiesto["contrato_sha256"] = huella(contrato)
                self.comprobar(exp, 1, "C1 gobierno permitido " + ruta)

    def test_c1_transiciones_de_permiso(self):
        # Una muestra existente en la base permite probar ambos sentidos sin
        # introducir el ejecutable durante la instalación del contrato.
        ruta_muestra = "entrega/permiso.txt"
        casos = [(CONTRATO, "100644", "100755"),
                 (ruta_muestra, "100644", "100755"),
                 (ruta_muestra, "100755", "100644")]
        for indice, (ruta, anterior, nuevo) in enumerate(casos):
            with self.subTest(ruta=ruta, anterior=anterior, nuevo=nuevo):
                class MuestraPreexistente(Expediente):
                    def commit(instancia, nombre):
                        if nombre == "base":
                            escribir(instancia.repo, ruta_muestra, b"muestra de permisos\n")
                            (instancia.repo / ruta_muestra).chmod(int(anterior[-3:], 8))
                        return super().commit(nombre)

                exp = MuestraPreexistente(self.raiz / ("permiso-" + str(indice)), self.entorno)
                self.comprobar(exp, 0, "C1 control de modos originales " + anterior)
                exp.git("checkout", "--quiet", "-B", RAMA, exp.contractual)
                original = exp.git("ls-tree", "HEAD", "--", ruta).split()
                self.assertEqual(original[0], anterior.encode())
                bandera = "+x" if nuevo == "100755" else "-x"
                exp.git("update-index", "--chmod=" + bandera, "--", ruta)
                exp.git("commit", "--quiet", "-m", "solo permiso")
                oid = exp.git("rev-parse", "HEAD").decode().strip()
                final = exp.git("ls-tree", oid, "--", ruta).split()
                self.assertEqual(final, [nuevo.encode(), *original[1:]])
                self.assertEqual(exp.git("diff", "--name-only", "-z", exp.contractual, oid),
                                 ruta.encode() + b"\0")
                self.assertEqual(exp.git("show", oid + ":" + CONTRATO), TEXTO)
                exp.pruebas = ("OK lectura del contrato " + oid + "\n").encode()
                exp.qa["candidata"] = exp.revision["candidata"] = exp.manifiesto["candidata"] = oid
                self.comprobar(exp, 1, f"C1 solo modo {ruta} {anterior} a {nuevo}")

    def test_c1_ejecutable_nuevo(self):
        def agregar(exp):
            escribir(exp.repo, "entrega/nuevo.txt", b"texto del nuevo archivo\n")
            (exp.repo / "entrega/nuevo.txt").chmod(0o755)

        exp = self.crear(en_candidata=agregar)
        entrada = exp.git("ls-tree", exp.candidata, "--", "entrega/nuevo.txt")
        self.assertEqual(entrada.split()[0], b"100755")
        self.comprobar(exp, 1, "C1 archivo nuevo con permiso de ejecucion")
