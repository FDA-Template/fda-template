"""Oráculo de caja negra de WP-042. Cada lectura arranca un proceso aislado."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


RAIZ = Path.cwd()
CLI = RAIZ / "scripts/reanudacion.py"
WP = "WP-900"
RAMA = "wp/WP-900-guia"
CONTRATO = "work-packages/WP-900-guia.md"
TEXTO = b"# WP-900 Guia\n\nestado: in_progress\n\n## Resultado\nEnsayo local.\n"
DIARIO = "evidence/WP-900/pasos.json"
PASOS = ["preparar", "medir"]
CODIGOS = {"pendiente": 0, "incierto": 1, "completo": 0, "invalido": 2}


def datos(objeto):
    return (json.dumps(objeto, ensure_ascii=False) + "\n").encode()


def iniciar(paso):
    return {"paso": paso, "estado": "iniciado"}


def recibo(paso):
    return datos({"wp": WP, "paso": paso, "resultado": "confirmado"})


def confirmar(paso):
    return {"paso": paso, "estado": "confirmado", "sha256": hashlib.sha256(recibo(paso)).hexdigest()}


def diario(eventos=(), pasos=PASOS, **otros):
    return datos(dict({"wp": WP, "pasos": pasos, "eventos": list(eventos)}, **otros))


def ruta_recibo(paso):
    return f"evidence/{WP}/recibos/{paso}.json"


class Historia:
    def __init__(self, base, env, documento, contrato):
        self.repo = base
        self.env = env
        base.mkdir()
        self.git("init", "--quiet", "-b", RAMA)
        self.git("config", "user.name", "Ensayo")
        self.git("config", "user.email", "ensayo@example.invalid")
        self.guardar(CONTRATO, contrato)
        self.guardar(DIARIO, documento)
        self.inicio = self.commit()

    def git(self, *args, entrada=None):
        return subprocess.run(
            ["git", "-c", "core.hooksPath=" + os.devnull, "-c", "core.fsmonitor=false", *args],
            input=entrada, cwd=self.repo, env=self.env, capture_output=True,
            check=True, timeout=15,
        ).stdout.decode("ascii").strip()

    def guardar(self, ruta, contenido):
        archivo = self.repo / ruta
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_bytes(contenido)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "--quiet", "--allow-empty", "-m", "Evidencia sintetica")
        return self.git("rev-parse", "HEAD")

    def eventos(self, *valores):
        self.guardar(DIARIO, diario(valores))
        return self.commit()


class Reanudacion(unittest.TestCase):
    def setUp(self):
        self.assertTrue(CLI.is_file(), "Falta scripts/reanudacion.py")
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name).resolve()
        plantillas = self.raiz / "plantillas"
        plantillas.mkdir()
        self.env = {"PATH": os.defpath, "HOME": str(self.raiz), "LC_ALL": "C",
                    "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
                    "GIT_ALLOW_PROTOCOL": "", "GIT_TERMINAL_PROMPT": "0",
                    "GIT_TEMPLATE_DIR": str(plantillas), "GIT_OPTIONAL_LOCKS": "0"}
        self.numero = 0

    def historia(self, documento=None, contrato=TEXTO):
        self.numero += 1
        return Historia(self.raiz / str(self.numero), self.env,
                        diario() if documento is None else documento, contrato)

    def salida(self, args, estado, paso=None):
        resultado = subprocess.run(
            [sys.executable, "-IB", str(CLI), *map(str, args)],
            cwd=self.raiz, env=self.env, capture_output=True,
            stdin=subprocess.DEVNULL, timeout=30,
        )
        self.assertEqual(resultado.stderr, b"")
        self.assertEqual(resultado.returncode, CODIGOS[estado], resultado.stdout)
        pares = json.loads(resultado.stdout.decode("utf-8"), object_pairs_hook=list)
        self.assertCountEqual(pares, [("estado", estado), ("paso", paso)])

    def leer(self, h, estado, paso=None, oid=None):
        self.salida([WP, h.repo, h.inicio, oid or h.git("rev-parse", "HEAD")], estado, paso)

    def test_interrupciones_y_dos_procesos_por_punta(self):
        h = self.historia()
        a, b = PASOS
        for _ in range(2):
            self.leer(h, "pendiente", a)
        h.eventos(iniciar(a))
        self.leer(h, "incierto", a)
        h.guardar(ruta_recibo(a), recibo(a))
        # Un recibo suelto y un diario más adelantado en el checkout no acreditan el efecto.
        h.guardar(DIARIO, diario([iniciar(a), confirmar(a)]))
        for _ in range(2):
            self.leer(h, "incierto", a)
        h.eventos(iniciar(a), confirmar(a))
        for _ in range(2):
            self.leer(h, "pendiente", b)
        h.eventos(iniciar(a), confirmar(a), iniciar(b))
        self.leer(h, "incierto", b)
        h.guardar(ruta_recibo(b), recibo(b))
        h.eventos(iniciar(a), confirmar(a), iniciar(b), confirmar(b))
        antes = {p.relative_to(h.repo): p.read_bytes() for p in h.repo.rglob("*") if p.is_file()}
        for _ in range(2):
            self.leer(h, "completo")
        despues = {p.relative_to(h.repo): p.read_bytes() for p in h.repo.rglob("*") if p.is_file()}
        self.assertEqual(antes, despues)

    def test_identidad_y_uso(self):
        h = self.historia()
        punta = h.commit()
        argumentos = [WP, h.repo, h.inicio, punta]
        self.salida(argumentos, "pendiente", PASOS[0])
        for args in [[], argumentos[:-1], [*argumentos, "extra"],
                     ["WP-901", *argumentos[1:]], ["WP-９００", *argumentos[1:]],
                     [WP, h.repo, h.inicio[:12], punta], [*argumentos[:-1], h.inicio],
                     [*argumentos[:-1], punta.upper()], [*argumentos[:-1], "HEAD"],
                     [WP, h.repo, h.git("rev-parse", "HEAD^{tree}"), punta]]:
            with self.subTest(argumentos=args):
                self.salida(args, "invalido")
        h.git("branch", "-m", "wp/WP-900-otra")
        self.salida(argumentos, "invalido")
        h.git("checkout", "--detach", "--quiet", punta)
        self.salida(argumentos, "invalido")

    def test_cabecera_e_identidad_del_contrato(self):
        for texto in [TEXTO.replace(b"WP-900", b"WP-901"),
                      TEXTO.replace(b"in_progress", b"blocked"),
                      TEXTO.replace(b"estado: in_progress", b"estado: in_progress\nestado: in_progress")]:
            with self.subTest(texto=texto):
                self.leer(self.historia(contrato=texto), "invalido")
        h = self.historia()
        h.guardar("work-packages/WP-900-otro.md", TEXTO)
        h.inicio = h.commit()
        self.leer(h, "invalido")

    def test_esquema_y_limites_del_diario_inicial(self):
        casos = [diario([iniciar(PASOS[0])]), diario(wp="WP-901"), diario(extra=True),
                 diario(pasos=[]), diario(pasos=["a", "a"]), diario(pasos=["a" * 33]),
                 diario(pasos=["a" + str(i) for i in range(33)]), diario(pasos=["é"]),
                 diario(pasos=[True]), diario().replace(b'{"wp":', b'{"wp":"WP-900","wp":'),
                 b" " * (128 * 1024) + diario(), b"\xff", b"[]"]
        for i, contenido in enumerate(casos):
            with self.subTest(variante=i):
                self.leer(self.historia(contenido), "invalido")
        ids = ["a" * 32] + [f"p_{i}" for i in range(31)]
        self.leer(self.historia(diario(pasos=ids)), "pendiente", ids[0])

    def test_orden_y_confirmacion(self):
        a, b = PASOS
        casos = [[iniciar(b)], [confirmar(a)], [iniciar(a), iniciar(b)],
                 [iniciar(a), iniciar(a)], [iniciar(a), confirmar(b)],
                 [dict(iniciar(a), extra=False)], [iniciar(a), dict(confirmar(a), sha256="0" * 64)],
                 [iniciar(a), dict(confirmar(a), sha256=confirmar(a)["sha256"].upper())]]
        for serie in casos:
            with self.subTest(eventos=serie):
                h = self.historia()
                h.guardar(ruta_recibo(a), recibo(a))
                h.eventos(*serie)
                self.leer(h, "invalido")
        h = self.historia()
        h.guardar(DIARIO, diario(pasos=list(reversed(PASOS))))
        h.commit()
        self.leer(h, "invalido")

    def test_recibo_ausente_y_contenido_invalido_incluso_si_la_huella_cuadra(self):
        a = PASOS[0]
        for doc in [None, recibo(a).replace(b"WP-900", b"WP-901"),
                    recibo(a).replace(b"preparar", b"medir"),
                    recibo(a).replace(b"confirmado", b"iniciado"),
                    recibo(a).replace(b'{"wp":', b'{"extra":0,"wp":'),
                    recibo(a).replace(b'{"wp":', b'{"wp":"WP-900","wp":')]:
            with self.subTest(recibo=doc):
                h = self.historia()
                fin = confirmar(a)
                if doc is not None:
                    h.guardar(ruta_recibo(a), doc)
                    fin["sha256"] = hashlib.sha256(doc).hexdigest()
                h.eventos(iniciar(a), fin)
                self.leer(h, "invalido")

    def test_historia_invalida_aunque_se_restablezca_la_punta(self):
        a = PASOS[0]
        for defecto in ("retroceso", "recibo", "contrato"):
            with self.subTest(defecto=defecto):
                h = self.historia()
                h.eventos(iniciar(a))
                h.guardar(ruta_recibo(a), recibo(a))
                h.eventos(iniciar(a), confirmar(a))
                self.leer(h, "pendiente", PASOS[1])
                ruta, previo, cambio = {
                    "retroceso": (DIARIO, diario([iniciar(a), confirmar(a)]), diario([iniciar(a)])),
                    "recibo": (ruta_recibo(a), recibo(a), recibo(a) + b" "),
                    "contrato": (CONTRATO, TEXTO, TEXTO + b"\n"),
                }[defecto]
                h.guardar(ruta, cambio)
                h.commit()
                h.guardar(ruta, previo)
                h.commit()
                self.leer(h, "invalido")

    def test_modos_git_y_enlaces(self):
        a = PASOS[0]
        for ruta in (CONTRATO, DIARIO, ruta_recibo(a)):
            for modo in ("ejecutable", "enlace"):
                with self.subTest(ruta=ruta, modo=modo):
                    h = self.historia()
                    if ruta == ruta_recibo(a):
                        h.guardar(ruta, recibo(a))
                        h.guardar(DIARIO, diario([iniciar(a), confirmar(a)]))
                    p = h.repo / ruta
                    if modo == "enlace":
                        destino = p.with_suffix(".datos")
                        p.rename(destino)
                        p.symlink_to(destino.name)
                    else:
                        p.chmod(0o755)
                    punta = h.commit()
                    if ruta != ruta_recibo(a):
                        h.inicio = punta
                    esperado = "120000" if modo == "enlace" else "100755"
                    self.assertEqual(h.git("ls-tree", punta, "--", ruta).split()[0], esperado)
                    self.leer(h, "invalido")

    def test_historia_no_lineal_y_tramo_excesivo(self):
        h = self.historia()
        arbol = h.git("rev-parse", "HEAD^{tree}")
        izquierda = h.git("commit-tree", arbol, "-p", h.inicio, "-m", "uno")
        derecha = h.git("commit-tree", arbol, "-p", h.inicio, "-m", "dos")
        merge = h.git("commit-tree", arbol, "-p", izquierda, "-p", derecha, "-m", "fusion")
        h.git("update-ref", "refs/heads/" + RAMA, merge)
        self.leer(h, "invalido")
        h = self.historia()
        previo = h.inicio
        arbol = h.git("rev-parse", "HEAD^{tree}")
        for _ in range(101):
            previo = h.git("commit-tree", arbol, "-p", previo, "-m", "tramo")
        h.git("update-ref", "refs/heads/" + RAMA, previo)
        self.leer(h, "invalido")

    def test_enlaces_del_entregable(self):
        capitulo = "25-reanudacion.md"
        manual = RAIZ / "docs/manual"
        self.assertTrue((manual / capitulo).read_text(encoding="utf-8").strip())
        filas = (manual / "MANUAL.md").read_text(encoding="utf-8").splitlines()
        self.assertEqual(sum(f.startswith("|") and f"]({capitulo})" in f for f in filas), 1)
        for ruta in ("work-packages/WP-042-reanudacion.md", "evidence/WP-042/instancia.md"):
            self.assertIn("docs/manual/" + capitulo, (RAIZ / ruta).read_text(encoding="utf-8"))
