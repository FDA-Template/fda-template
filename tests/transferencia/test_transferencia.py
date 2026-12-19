"""Aceptación de WP-033 con un destinatario ficticio y sin acceso a productos."""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path("scripts").resolve()))
import transferencia as t  # noqa: E402

EJEMPLO = Path("docs/manual/ejemplos/transferencia.json").read_bytes()
FICHA = json.loads(EJEMPLO)
ORIGEN = ("WP-033", "origen", "ERR-001")
DESTINO = ("WP-033", "destino")


class Transferencia(unittest.TestCase):
    def cli(self, entrada=EJEMPLO, args=DESTINO, codigo=0):
        datos = entrada if isinstance(entrada, bytes) else json.dumps(entrada).encode()
        proc = subprocess.run([sys.executable, "-I", "-B", "scripts/transferencia.py", *args],
                              input=datos, capture_output=True, timeout=15, check=False)
        self.assertNotIn(b"PRIVADO", proc.stderr + proc.stdout)
        self.assertNotIn(b"Traceback", proc.stderr + proc.stdout)
        self.assertEqual(proc.returncode, codigo, proc.stderr)
        if codigo == 2:
            self.assertFalse(proc.stdout)
            self.assertTrue(proc.stderr)
            return
        self.assertFalse(proc.stderr)
        return json.loads(proc.stdout)

    def test_solo_paquete_revisado_y_reproducible(self):
        paquete = self.cli(b"", ORIGEN)
        self.assertEqual(paquete, FICHA["paquete"])
        self.assertEqual(self.cli(b"PRIVADO", ORIGEN), paquete)
        self.assertEqual(json.loads(paquete["control"]), {"nivel": 2})
        self.assertEqual(paquete["variante"], '{"nivel":2,"nivel":2}')
        self.assertNotIn("test_clave", str(paquete))
        self.assertNotIn("WP-901", str(paquete))

    def test_transferir_entre_procesos_y_comparar_lectores(self):
        paquete = self.cli(b"", ORIGEN)
        resultado = self.cli(dict(FICHA, paquete=paquete))
        self.assertEqual(resultado["estado"], "ensayo_completo")
        self.assertIs(resultado["adoptada"], False)
        self.assertEqual(resultado["lectores"], {
            "permisivo": {"control": True, "variante": True},
            "estricto": {"control": True, "variante": False}})
        self.assertNotIn("laboratorio-b", str(resultado))

    def test_destino_no_consulta_origen_ni_abre_ficheros(self):
        with patch.object(t, "origen", side_effect=AssertionError), \
                patch("io.open", side_effect=AssertionError), \
                patch("builtins.open", side_effect=AssertionError):
            self.assertEqual(t.destino(FICHA, "WP-033")["estado"], "ensayo_completo")

    def test_integridad_de_las_tres_fuentes(self):
        original = Path.read_bytes
        for nombre in ("errores.json", "ciclos.md", "test_coste_fases.py"):
            def alterar(path):
                return original(path) + b"PRIVADO" if path.name == nombre else original(path)

            with self.subTest(nombre=nombre), patch.object(Path, "read_bytes", alterar):
                with self.assertRaises(ValueError):
                    t.origen("ERR-001")
        with patch.object(Path, "read_bytes", side_effect=FileNotFoundError), self.assertRaises(OSError):
            t.origen("ERR-001")

    def test_descarta_ficha_retirada_o_ajena(self):
        ficha = json.loads(Path("memoria/errores.json").read_bytes())["errores"][0]
        for cambio in ({"estado": "retirado"}, {"id": "ERR-002"}, {"hallazgo": "H2"},
                       {"origen": "WP-024"}, {"prueba": "test_otra"}):
            with patch.object(t.memoria, "validar_registro", return_value=[dict(ficha, **cambio)]):
                with self.assertRaises(ValueError):
                    t.origen("ERR-001")

    def test_no_se_exporta_texto_libre_del_registro(self):
        ficha = json.loads(Path("memoria/errores.json").read_bytes())["errores"][0]
        with patch.object(t.memoria, "validar_registro", return_value=[dict(ficha, causa="PRIVADO")]):
            self.assertEqual(t.origen("ERR-001"), FICHA["paquete"])

    def test_adopcion_pendiente_si_falta_un_requisito(self):
        for campo, motivo in (("autorizacion", "falta_autorizacion"), ("pr", "falta_pr")):
            for nulo in (True, False):
                datos = copy.deepcopy(FICHA)
                if nulo:
                    datos[campo] = None
                else:
                    del datos[campo]
                salida = self.cli(datos, codigo=1)
                self.assertEqual(salida["estado"], motivo)
                self.assertIs(salida["adoptada"], False)

    def test_rechaza_denegacion_pr_cerrada_y_contrato_distinto(self):
        for parte, cambio, motivo in (
                ("autorizacion", {"aprobada": False}, "falta_autorizacion"),
                ("pr", {"estado": "cerrada"}, "falta_pr"),
                ("contexto", {"politica": "admite_repetidas"}, "incompatible")):
            datos = copy.deepcopy(FICHA)
            datos[parte].update(cambio)
            self.assertEqual(self.cli(datos, codigo=1)["estado"], motivo)

    def test_vinculo_de_autorizacion_y_pr(self):
        for seccion in ("autorizacion", "pr"):
            for campo, valor in (("wp", "WP-902"), ("revision", "c" * 40),
                                 ("destino", "laboratorio-c"), ("leccion", "ERR-002/v1")):
                datos = copy.deepcopy(FICHA)
                datos[seccion][campo] = valor
                with self.subTest(seccion=seccion, campo=campo):
                    self.assertEqual(self.cli(datos, codigo=1)["estado"], "referencia_ajena")
        datos = copy.deepcopy(FICHA)
        for campo in ("contexto", "autorizacion", "pr"):
            datos[campo]["leccion"] = "ERR-002/v1"
        self.assertEqual(self.cli(datos, codigo=1)["estado"], "referencia_ajena")

    def test_cambios_del_paquete_no_viajan(self):
        for clave in FICHA["paquete"]:
            datos = copy.deepcopy(FICHA)
            datos["paquete"][clave] = "PRIVADO"
            self.cli(datos, codigo=2)
        for clave in FICHA["paquete"]["procedencia"]:
            datos = copy.deepcopy(FICHA)
            datos["paquete"]["procedencia"][clave] = "PRIVADO"
            self.cli(datos, codigo=2)

    def test_identidad_tipos_y_campos_extra(self):
        for args in ((), (*DESTINO, "destino"), (*ORIGEN, "ERR-001"), ("WP-033", "origen", "ERR-007"),
                     ("WP-03", "destino"), ("WP-034", "destino"), ("WP-033", "PRIVADO")):
            self.cli(args=args, codigo=2)
        for clave in ("contexto", "autorizacion", "pr", "paquete"):
            datos = copy.deepcopy(FICHA)
            datos[clave]["extra"] = "PRIVADO"
            self.cli(datos, codigo=2)
        for campo, k, v in (("pr", "numero", True), ("pr", "numero", 0), ("pr", "numero", 1.5),
                            ("autorizacion", "aprobada", 1), ("contexto", "revision", "a" * 39),
                            ("contexto", "destino", "../PRIVADO"), ("contexto", "wp", "WP-1")):
            datos = copy.deepcopy(FICHA)
            datos[campo][k] = v
            self.cli(datos, codigo=2)

    def test_claves_duplicadas_tamano_y_formato(self):
        for dato in (dict(FICHA, version=True), dict(FICHA, version=1.0), dict(FICHA, extra="PRIVADO"),
                     EJEMPLO.replace(b'"numero": 17', b'"numero": 17, "numero": 17'),
                     EJEMPLO.replace(b'"version": 1', b'"version": 1, "version": 1'),
                     EJEMPLO + b" " * 16384, b"\xff", b"[" * 1500, b"PRIVADO", None, []):
            self.cli(dato, codigo=2)


if __name__ == "__main__":
    unittest.main()
