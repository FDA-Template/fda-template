import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path.cwd().resolve() / "scripts" / "cobertura_local.py"
WP, ORIGEN, CANDIDATA = "WP-900", "a" * 40, "b" * 40
COMUN, REAL = ".github/workflows/test.yml", "src/real.py"
MIB = 1024 * 1024


def regla(ruta, casos, riesgo="alto"):
    return dict(ruta=ruta, riesgo=riesgo, casos=casos)


def recibo(ident):
    return dict(id=ident, candidata=CANDIDATA, resultado="ok")


def entradas():
    base = dict(version=1, wp=WP, origen=ORIGEN)
    return (
        dict(base, candidata=CANDIDATA, previstas=[COMUN], reales=[COMUN, REAL], riesgo="alto"),
        dict(base, procedencia="local", reglas=[regla(COMUN, ["A"]), regla(REAL, ["A", "B"])]),
        dict(base, procedencia="local", ejecuciones=[recibo("A"), recibo("B")]),
    )


def nodos(datos):
    d, c, r = datos
    return d, c, r, c["reglas"][0], r["ejecuciones"][0]


def codificar(objeto):
    return (json.dumps(objeto, ensure_ascii=False) + "\n").encode("utf-8")


class CoberturaCLI(unittest.TestCase):
    def setUp(self):
        padre = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()).resolve(strict=True)
        temporal = tempfile.TemporaryDirectory(dir=padre)
        self.addCleanup(temporal.cleanup)
        self.tmp = Path(temporal.name).resolve(strict=True)

    def cli(self, codigo, datos=None, *, crudos=None, huellas=None, rutas=None, wp=WP):
        bloques = [codificar(obj) for obj in (datos if datos is not None else entradas())]
        for i, contenido in (crudos or {}).items():
            bloques[i] = contenido
        args = [sys.executable, "-IB", str(SCRIPT), wp]
        for i, nombre in ((1, "catalogo"), (2, "recibos")):
            archivo = self.tmp / nombre
            archivo.write_bytes(bloques[i])
            digest = hashlib.sha256(bloques[i]).hexdigest()
            args.extend([str((rutas or {}).get(i, archivo)), (huellas or {}).get(i, digest)])
        p = subprocess.run(args, input=bloques[0], capture_output=True, timeout=10,
                           env={"TMPDIR": str(self.tmp)})
        self.assertEqual(p.returncode, codigo, (p.stdout[:200], p.stderr[:200]))
        salida = json.loads(p.stdout.decode("utf-8"), object_pairs_hook=list)
        self.assertEqual(salida, [("externa", codigo)])
        self.assertIs(type(salida[0][1]), int)

    def cambiar(self, i, clave, valor, codigo=2):
        with self.subTest(nodo=i, clave=clave, valor=valor):
            datos = entradas()
            nodos(datos)[i][clave] = valor
            self.cli(codigo, datos)

    def test_union_y_ejecucion_exacta(self):
        self.cli(0)
        d, c, r = entradas()
        d["previstas"].append("plan")
        self.cli(1, (d, c, r))
        self.cambiar(1, "reglas", c["reglas"][:1], 1)
        self.cambiar(2, "ejecuciones", r["ejecuciones"][:1], 1)
        self.cambiar(2, "ejecuciones", [], 1)
        self.cambiar(1, "reglas", [], 1)
        self.cambiar(3, "riesgo", "medio", 1)
        self.cambiar(3, "casos", [], 1)
        for resultado in ("fallo", "omitido"):
            self.cambiar(4, "resultado", resultado, 1)
        self.cambiar(4, "candidata", "c" * 40, 1)
        self.cambiar(4, "id", "ajeno", 1)
        self.cambiar(2, "ejecuciones", [*r["ejecuciones"], recibo("extra")], 0)
        d["previstas"] = []
        self.cli(0, (d, c, r))
        d["reales"] = []
        self.cli(1, (d, c, r))

    def test_reglas_por_riesgo(self):
        for riesgo in ("bajo", "medio", "alto"):
            with self.subTest(riesgo=riesgo):
                d, c, r = entradas()
                d["riesgo"] = riesgo
                for item in c["reglas"]:
                    item["riesgo"] = riesgo
                otro = "alto" if riesgo == "bajo" else "bajo"
                c["reglas"].append(regla(COMUN, ["sin_recibo"], otro))
                self.cli(0, (d, c, r))

    def test_esquemas_cerrados(self):
        for i, nodo in enumerate(nodos(entradas())):
            self.cambiar(i, "extra", 1)
            for clave in nodo:
                with self.subTest(nodo=i, ausente=clave):
                    datos = entradas()
                    del nodos(datos)[i][clave]
                    self.cli(2, datos)
        for i, indice, clave in ((0, 0, "wp"), (1, 1, "version"), (2, 2, "procedencia"),
                                 (1, 3, "ruta"), (2, 4, "id")):
            with self.subTest(repetida=clave, entrada=i):
                datos = entradas()
                par = json.dumps({clave: nodos(datos)[indice][clave]})[1:-1].encode()
                bruto = codificar(datos[i])
                self.assertIn(par, bruto)
                self.cli(2, crudos={i: bruto.replace(par, par + b", " + par, 1)})

    def test_tipos_y_dominios(self):
        for i in range(3):
            for valor in (True, 1.0, "1", 2):
                self.cambiar(i, "version", valor)
            self.cambiar(i, "wp", "WP-901")
            self.cambiar(i, "origen", "c" * 40)
        for i in (1, 2):
            self.cambiar(i, "procedencia", "externa")
        for i, clave in ((0, "previstas"), (0, "reales"), (1, "reglas"),
                         (2, "ejecuciones"), (3, "casos")):
            self.cambiar(i, clave, {})
            self.cambiar(i, clave, [True])
        for i in (0, 3):
            self.cambiar(i, "riesgo", "ALTO")
        self.cambiar(4, "resultado", "OK")
        for valor in ("A" * 40, "a" * 39, "g" * 40):
            datos = entradas()
            for doc in datos:
                doc["origen"] = valor
            self.cli(2, datos)
            for i in (0, 4):
                self.cambiar(i, "candidata", valor)
        for wp in ("WP-90", "wp-900", "WP-９００"):
            datos = entradas()
            for doc in datos:
                doc["wp"] = wp
            self.cli(2, datos, wp=wp)

    def test_rutas_e_identidades(self):
        for ruta in ("", "/a", "a/", "a//b", ".", "a/../b", "./a", "a\\b", "ñ", "a b", "a" * 256):
            self.cambiar(0, "previstas", [ruta])
            self.cambiar(3, "ruta", ruta)
        for ident in ("", "A.B", "ñ", "X" * 65):
            self.cambiar(3, "casos", [ident])
            self.cambiar(4, "id", ident)
        d, c, r = entradas()
        ruta, ident = "X" * 255, "_-09Az" + "X" * 58
        d["previstas"].append(ruta)
        c["reglas"].append(regla(ruta, [ident]))
        r["ejecuciones"].append(recibo(ident))
        self.cli(0, (d, c, r))
        for alias in (COMUN, COMUN.upper()):
            for clave in ("previstas", "reales"):
                self.cambiar(0, clave, entradas()[0][clave] + [alias])
            self.cambiar(1, "reglas", entradas()[1]["reglas"] + [regla(alias, ["A"])])
        for alias in ("A", "a"):
            self.cambiar(3, "casos", ["A", alias])
            self.cambiar(2, "ejecuciones", entradas()[2]["ejecuciones"] + [recibo(alias)])

    def test_limites_de_listas(self):
        d, c, r = entradas()
        nombres = [f"p{i}" for i in range(1024)]
        d.update(previstas=nombres.copy(), reales=nombres.copy())
        c["reglas"] = [regla(n, [n]) for n in nombres]
        c["reglas"][0]["casos"] = nombres.copy()
        r["ejecuciones"] = [recibo(n) for n in nombres]
        self.cli(0, (d, c, r))
        for obj, clave, extra in ((d, "previstas", "extra"), (d, "reales", "extra"),
                                  (c, "reglas", regla("extra", ["p0"])),
                                  (c["reglas"][0], "casos", "extra"),
                                  (r, "ejecuciones", recibo("extra"))):
            with self.subTest(lista=clave):
                obj[clave].append(extra)
                self.cli(2, (d, c, r))
                obj[clave].pop()

    def test_bytes_json_y_huellas(self):
        for i, doc in enumerate(entradas()):
            with self.subTest(entrada=i):
                bruto = codificar(doc)
                limite = bruto.ljust(MIB, b" ")
                self.cli(0, crudos={i: limite})
                for invalido in (limite + b" ", bruto + b"{}", bruto.decode().encode("utf-16"), b"\xff"):
                    self.cli(2, crudos={i: invalido})
                if i:
                    digest = hashlib.sha256(bruto).hexdigest()
                    for falsa in ("0" * 64, digest.upper(), digest[:-1]):
                        self.cli(2, huellas={i: falsa})
        datos = entradas()
        datos[2]["ejecuciones"][0]["resultado"] = "fallo"
        self.cli(2, datos, huellas={2: "0" * 64})

    def test_archivos_locales_regulares(self):
        carpeta = self.tmp / "alias"
        carpeta.symlink_to(self.tmp, target_is_directory=True)
        for i, nombre in ((1, "catalogo"), (2, "recibos")):
            enlace = self.tmp / (nombre + ".link")
            enlace.symlink_to(self.tmp / nombre)
            for ruta in (enlace, carpeta / nombre, self.tmp, self.tmp / "ausente"):
                with self.subTest(entrada=i, ruta=ruta):
                    self.cli(2, rutas={i: ruta})


if __name__ == "__main__":
    unittest.main()
