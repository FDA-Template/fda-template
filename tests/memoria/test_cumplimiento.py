"""Oráculo independiente de WP-040. Ejecutar desde la raíz de la copia en examen."""
import ast
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


RAIZ = Path.cwd().resolve()
REGISTRO = Path("memoria/errores.json")
FUENTE = "evidence/WP-039/ciclos.md"
PRUEBAS = "tests/cumplimiento/test_cumplimiento.py"
GOBIERNO = "test_c1_gobierno_permitido_por_contrato"
TRANSICIONES = "test_c1_transiciones_de_permiso"
NUEVO = "test_c1_ejecutable_nuevo"
ALTAS = (
    ("ERR-008", "H1", "rutas de gobierno", GOBIERNO),
    ("ERR-009", "H2", "permiso ejecutable", TRANSICIONES),
)

# Anclas tomadas de la base pública 956783deedb7b94871c7b9b54b167038c4f153de.
HISTORICO = "b38a8c1f7ad5564fdd678b8567d93ecafd8bed2a5c40f3ae9fa37fa2cda46a5e"
PAQUETE = "ead18af220ae4de176137b37a3fa6e2eafd8b91c0d88944d77a1cb1cf6ae2f75"
REGISTRO_BASE = "cd3812c965bbb218d3bf745e4f88d3ba01edc8c25578e2ff760f6cc3795a7fac"
EMISOR_BASE = "83381060b95911947025966b1e5412a8d9325d9e864cd0502abe44111c130d0d"


def claves_unicas(pares):
    objeto = dict(pares)
    if len(objeto) != len(pares):
        raise ValueError("JSON con clave repetida")
    return objeto


def leer_json(datos):
    return json.loads(datos, object_pairs_hook=claves_unicas)


def huella_json(valor):
    datos = json.dumps(valor, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(datos.encode("utf-8")).hexdigest()


def peticion(tarea):
    return json.dumps({"version": 1, "wp": "WP-040", "tarea": tarea}).encode("utf-8")


class MemoriaCumplimiento(unittest.TestCase):
    def cli(self, raiz, script, args, entrada=b"", codigo=0):
        proceso = subprocess.run(
            [sys.executable, "-IB", "scripts/" + script, *args], cwd=raiz,
            input=entrada, capture_output=True, timeout=15, check=False, env={},
        )
        self.assertEqual(proceso.returncode, codigo, (proceso.stdout, proceso.stderr))
        if codigo:
            self.assertEqual(proceso.stdout, b"")
            self.assertTrue(proceso.stderr.strip())
            self.assertNotIn(b"Traceback", proceso.stderr)
            return
        self.assertEqual(proceso.stderr, b"")
        return leer_json(proceso.stdout)

    def buscar(self, tarea, raiz=RAIZ, codigo=0):
        return self.cli(raiz, "memoria_errores.py", ["WP-040"], peticion(tarea), codigo)

    def origen(self, ident, raiz=RAIZ, codigo=0):
        return self.cli(raiz, "transferencia.py", ["WP-033", "origen", ident], codigo=codigo)

    def copia(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        raiz = Path(temporal.name).resolve()
        archivos = [RAIZ / REGISTRO]
        archivos.extend((RAIZ / "scripts").glob("*.py"))
        archivos.extend((RAIZ / "evidence").glob("WP-*/ciclos.md"))
        for ruta in (
            "tests/finops/test_coste_fases.py", "tests/diagnostico/test_diagnostico.py",
            "tests/finops/test_captura_uso.py", "tests/regresiones/test_regresiones.py",
            "tests/aprendizaje/test_aprendizaje.py", PRUEBAS,
        ):
            archivos.append(RAIZ / ruta)
        for origen in archivos:
            destino = raiz / origen.relative_to(RAIZ)
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(origen, destino)
        return raiz

    def comprobar_consulta(self, ident, hallazgo, tarea, metodo):
        salida = self.buscar(tarea)
        self.assertEqual(salida["estado"], "revisar", salida)
        self.assertEqual(salida["wp"], "WP-040")
        self.assertEqual(salida["omitidos"], 0)
        self.assertEqual([a["id"] for a in salida["avisos"]], [ident])
        aviso = salida["avisos"][0]
        self.assertEqual(aviso["origen"], "WP-039")
        self.assertEqual(aviso["hallazgo"], hallazgo)
        self.assertEqual(aviso["riesgo"], "alto")
        self.assertEqual(aviso["fuente"], FUENTE)
        self.assertEqual(aviso["prueba"], f"{PRUEBAS}::{metodo}")
        self.assertIn(tarea, aviso["motivos"])
        fichas = leer_json((RAIZ / REGISTRO).read_bytes())["errores"]
        ficha = next(f for f in fichas if f["id"] == ident)
        self.assertEqual(ficha["estado"], "vigente")
        self.assertEqual(ficha["prueba"], metodo)
        for campo in ("origen", "hallazgo", "riesgo", "error", "causa", "prevencion"):
            self.assertTrue(aviso[campo].strip())
            self.assertEqual(aviso[campo], ficha[campo])
        for motivo in aviso["motivos"]:
            self.assertIn(motivo, ficha["senales"])
            self.assertIn(" " + motivo.casefold() + " ", " " + tarea.casefold() + " ")

    def test_consulta_rutas_de_gobierno(self):
        self.comprobar_consulta(*ALTAS[0])

    def test_consulta_permiso_ejecutable(self):
        self.comprobar_consulta(*ALTAS[1])

    def test_consulta_ajena(self):
        self.assertEqual(self.buscar("calcular una media"), {
            "wp": "WP-040", "estado": "sin_coincidencias", "avisos": [], "omitidos": 0,
        })

    def test_preserva_las_siete_fichas_y_su_orden(self):
        registro = leer_json((RAIZ / REGISTRO).read_bytes())
        self.assertIs(type(registro["version"]), int)
        self.assertEqual(registro["version"], 1)
        self.assertEqual(huella_json(registro["errores"][:7]), HISTORICO)

    def test_solo_dos_altas_con_identidad_y_riesgo_previstos(self):
        fichas = leer_json((RAIZ / REGISTRO).read_bytes())["errores"][7:]
        self.assertCountEqual([f["id"] for f in fichas], [a[0] for a in ALTAS])
        for ident, hallazgo, senal, metodo in ALTAS:
            ficha = next(f for f in fichas if f["id"] == ident)
            self.assertEqual((ficha["origen"], ficha["hallazgo"], ficha["prueba"]),
                             ("WP-039", hallazgo, metodo))
            self.assertEqual((ficha["estado"], ficha["riesgo"]), ("vigente", "alto"))
            self.assertIn(senal, ficha["senales"])

    def test_referencias_a_metodos_y_hallazgos_publicos(self):
        arbol = ast.parse((RAIZ / PRUEBAS).read_bytes())
        metodos = {n.name for clase in arbol.body if isinstance(clase, ast.ClassDef)
                   for n in clase.body if isinstance(n, ast.FunctionDef)}
        self.assertTrue((RAIZ / FUENTE).is_file(), FUENTE)
        informe = (RAIZ / FUENTE).read_text(encoding="utf-8")
        for metodo in (GOBIERNO, TRANSICIONES, NUEVO):
            self.assertIn(metodo, metodos)
            self.assertIn(metodo, informe)
        for hallazgo in ("H1", "H2"):
            self.assertRegex(informe, rf"\b{hallazgo}\b")

    def test_referencia_rota_invalida_incluso_otra_consulta(self):
        raiz = self.copia()
        tarea = "clave duplicada"
        self.assertEqual([a["id"] for a in self.buscar(tarea, raiz)["avisos"]], ["ERR-001"])
        # Se rompe una referencia histórica distinta a la consultada en ambos árboles.
        archivo = raiz / "tests/aprendizaje/test_aprendizaje.py"
        datos = archivo.read_bytes()
        nombre = b"def test_c1_cegar_rechaza_dictamen_discrepante_y_acepta_el_corregido("
        self.assertEqual(datos.count(nombre), 1)
        archivo.write_bytes(datos.replace(nombre, b"def test_referencia_retirada("))
        self.buscar(tarea, raiz, codigo=2)

    def test_consulta_con_clave_repetida_de_igual_valor(self):
        original = peticion("calcular una media")
        self.assertEqual(self.cli(RAIZ, "memoria_errores.py", ["WP-040"], original)["avisos"], [])
        repetida = original.replace(b'"version": 1', b'"version": 1, "version": 1')
        self.assertNotEqual(original, repetida)
        self.cli(RAIZ, "memoria_errores.py", ["WP-040"], repetida, codigo=2)

    def test_referencia_de_h2_rota_impide_emitir_h1(self):
        raiz = self.copia()
        tarea = "rutas de gobierno"
        self.assertEqual([a["id"] for a in self.buscar(tarea, raiz)["avisos"]], ["ERR-008"])
        ruta = raiz / PRUEBAS
        datos = ruta.read_bytes()
        nombre = f"def {TRANSICIONES}(".encode("ascii")
        self.assertEqual(datos.count(nombre), 1)
        ruta.write_bytes(datos.replace(nombre, b"def test_referencia_retirada("))
        self.buscar(tarea, raiz, codigo=2)

    def test_paquete_publico_y_procedencia_inalterados(self):
        self.assertEqual(huella_json(self.origen("ERR-001")), PAQUETE)

    def test_emisor_solo_actualiza_la_huella_del_registro(self):
        emisor = (RAIZ / "scripts/transferencia.py").read_bytes()
        huella = hashlib.sha256((RAIZ / REGISTRO).read_bytes()).hexdigest().encode("ascii")
        self.assertEqual(emisor.count(huella), 1)
        original = emisor.replace(huella, REGISTRO_BASE.encode("ascii"))
        self.assertEqual(hashlib.sha256(original).hexdigest(), EMISOR_BASE)

    def test_emisor_rechaza_registro_semanticamente_identico_con_bytes_distintos(self):
        raiz = self.copia()
        self.assertEqual(huella_json(self.origen("ERR-001", raiz)), PAQUETE)
        ruta = raiz / REGISTRO
        ruta.write_bytes(ruta.read_bytes() + b"\n")
        self.origen("ERR-001", raiz, codigo=2)

    def test_las_dos_altas_carecen_de_autorizacion_de_transferencia(self):
        self.assertEqual(huella_json(self.origen("ERR-001")), PAQUETE)
        for ident, *_ in ALTAS:
            with self.subTest(ident=ident):
                self.origen(ident, codigo=2)


if __name__ == "__main__":
    unittest.main()
