import errno
import hashlib
import io
import json
import os
import stat
import sys
import unittest
from contextlib import ExitStack, redirect_stderr
from pathlib import Path
from unittest.mock import call, patch


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
try:
    import ciclo_supervisado as ciclo
finally:
    sys.path.pop(0)


def sha(datos):
    return hashlib.sha256(datos).hexdigest()


def marca(etiqueta):
    return sha(etiqueta.encode("ascii"))


def expediente(wp="WP-038", cantidad=2):
    fichas = []
    for identidad in ("A", "B")[:cantidad]:
        fases = []
        for rol in ("plan", "autor", "qa", "revision"):
            fases.append({
                "rol": rol,
                "modelo": "gpt-6.3-astra" if rol == "revision" else "gpt-6.2-astra",
                "contexto": marca(identidad + rol),
                "resultado": "conforme",
            })
        fichas.append({
            "id": identidad,
            "candidata": marca(identidad),
            "oraculo": marca(identidad + "-casos"),
            "prueba": marca(identidad + "-qa"),
            "fases": fases,
            "antes": 1,
            "total": 3,
            "correctas": 3,
            "leccion": marca("leccion"),
            "procede": None if identidad == "A" else fichas[0]["candidata"],
        })
    return {"version": 1, "wp": wp, "encargos": fichas}


def codificar(objeto):
    return json.dumps(objeto, separators=(",", ":")).encode("ascii")


class Conciliacion(unittest.TestCase):
    def ejecutar(self, original, observada, wp="WP-038", custodia=None):
        argumentos = [wp, "esperada", "observada", sha(original) if custodia is None else custodia]
        archivos = {"esperada": (original, (1, 7)), "observada": (observada, (1, 8))}
        with patch.object(ciclo, "leer_archivo", side_effect=archivos.__getitem__):
            with redirect_stderr(io.StringIO()) as errores:
                codigo = ciclo.main(argumentos)
        self.assertIn(errores.getvalue(), ("", "Entrada inválida.\n", "Discrepancia.\n"))
        return codigo

    def test_conciliacion_compara_estructura_y_fija_bytes_originales(self):
        documento = expediente()
        original = codificar(documento)
        reordenada = json.dumps(documento, sort_keys=True, indent=2).encode()
        self.assertEqual(self.ejecutar(original, reordenada), 0)
        self.assertEqual(self.ejecutar(reordenada, original, custodia=sha(original)), 1)
        self.assertEqual(self.ejecutar(original, original, wp="WP-039"), 1)

    def test_rechaza_el_mismo_archivo_por_rutas_equivalentes(self):
        carpeta = Path(__file__).resolve().parents[2] / "evidence" / "WP-038"
        expectativa = str(carpeta / "expectativa.json")
        huella = sha(Path(expectativa).read_bytes())
        with redirect_stderr(io.StringIO()):
            self.assertEqual(ciclo.main(["WP-038", expectativa, str(carpeta / "observacion.json"), huella]), 0)
        for ruta in (expectativa, os.path.join(carpeta, ".", "expectativa.json")):
            with self.subTest(ruta=ruta), redirect_stderr(io.StringIO()) as errores:
                self.assertEqual(ciclo.main(["WP-038", expectativa, ruta, huella]), 2)
                self.assertEqual(errores.getvalue(), "Entrada inválida.\n")

    def test_entregas_generales_y_wp_038(self):
        for wp, cantidad, codigo in (
            ("WP-038", 1, 2), ("WP-039", 1, 0), ("WP-000", 2, 0),
        ):
            with self.subTest(wp=wp, cantidad=cantidad):
                datos = codificar(expediente(wp, cantidad))
                self.assertEqual(self.ejecutar(datos, datos, wp=wp), codigo)

    def test_sustitucion_de_un_valor_valido(self):
        documento = expediente()
        original = codificar(documento)
        for campo in ("candidata", "oraculo", "prueba", "antes", "contexto", "wp"):
            variante = expediente()
            ficha = variante["encargos"][1]
            if campo == "wp":
                variante[campo] = "WP-039"
            elif campo == "contexto":
                ficha["fases"][2][campo] = marca("otro-contexto")
            else:
                ficha[campo] = 2 if campo == "antes" else marca("sustituto")
            with self.subTest(campo=campo):
                self.assertEqual(self.ejecutar(original, codificar(variante)), 1)

    def test_sustitucion_de_ambos_archivos(self):
        original = codificar(expediente())
        otro = expediente()
        otro["encargos"][0]["prueba"] = marca("otro-recibo")
        cambiado = codificar(otro)
        self.assertEqual(self.ejecutar(cambiado, cambiado, custodia=sha(original)), 1)

    def test_uso_y_argumentos(self):
        for argv in ([], ["WP-038", "e", "o"], ["x"] * 5):
            with self.subTest(argv=argv), patch.object(sys, "argv", ["ciclo", *argv]):
                with redirect_stderr(io.StringIO()), patch.object(ciclo, "leer_archivo") as leer:
                    self.assertEqual(ciclo.main(), 2)
                    leer.assert_not_called()
        datos = codificar(expediente())
        for wp, huella in (
            ("WP-０３８", sha(datos)), ("WP-038\n", sha(datos)),
            ("WP-038", "A" * 64), ("WP-038", "0" * 63), ("WP-038", ""),
        ):
            with self.subTest(wp=wp, huella=huella):
                self.assertEqual(self.ejecutar(datos, datos, wp, huella), 2)

    def test_error_de_lectura_sin_datos_recibidos(self):
        with patch.object(ciclo, "leer_archivo", side_effect=OSError("detalle sintético")):
            with redirect_stderr(io.StringIO()) as errores:
                self.assertEqual(ciclo.main(["WP-038", "e", "o", "0" * 64]), 2)
        self.assertEqual(errores.getvalue(), "Entrada inválida.\n")

    def test_json_hostil_en_cualquiera_de_los_archivos(self):
        original = codificar(expediente())
        prefijo = b'"resultado":"conforme"'
        for invalido in (
            b"{", b"\xff", original + b"{}", b"[" * 3000 + b"]" * 3000,
            original.replace(b'"version":1', b'"version":1,"version":1', 1),
            original.replace(prefijo, prefijo + b',"resul\\u0074ado":"conforme"', 1),
            *(original.replace(b'"antes":1', b'"antes":' + token, 1)
              for token in (b"NaN", b"Infinity", b"-Infinity", b"9" * 5000)),
        ):
            with self.subTest(longitud=len(invalido)):
                self.assertEqual(self.ejecutar(original, invalido), 2)
                self.assertEqual(self.ejecutar(invalido, original), 2)

    def test_estructura_cerrada(self):
        for nivel in ("raiz", "ficha", "fase"):
            for cambio in ("falta", "extra"):
                documento = expediente()
                ficha = documento["encargos"][0]
                objeto = {"raiz": documento, "ficha": ficha, "fase": ficha["fases"][0]}[nivel]
                if cambio == "falta":
                    del objeto[next(iter(objeto))]
                else:
                    objeto["extra"] = "dato"
                with self.subTest(nivel=nivel, cambio=cambio), self.assertRaises(ValueError):
                    ciclo.validar(documento)

    def test_campos_y_relaciones_invalidos(self):
        a, b = expediente()["encargos"]
        casos = [
            ((), "version", True), ((), "version", 1.0), ((), "version", 2),
            ((), "wp", "WP-٠٣٨"), ((), "encargos", {}), ((), "encargos", []),
            ((), "encargos", [a, b, b]),
            ((0,), "id", "B"), ((1,), "id", "A"),
            ((0,), "antes", True), ((0,), "antes", 0), ((0,), "antes", 4),
            ((0,), "total", 3.0), ((0,), "total", 0), ((0,), "total", 10001),
            ((0,), "correctas", 2), ((0,), "correctas", 3.0),
            ((0,), "procede", a["candidata"]), ((1,), "procede", None),
            ((1,), "procede", b["candidata"]), ((1,), "leccion", marca("otra")),
            ((0,), "leccion", "g" * 64), ((0,), "prueba", []),
            ((0,), "candidata", "A" * 64), ((0,), "oraculo", "0" * 65),
            ((0,), "fases", {}), ((0,), "fases", a["fases"][:3]),
            ((0, 0), "rol", "autor"), ((0, 2), "modelo", "gpt-6.3-astra"),
            ((1, 3), "modelo", "gpt-6.2-astra"), ((1, 1), "resultado", True),
            ((0, 0), "contexto", "0" * 63),
            ((1, 0), "contexto", a["fases"][0]["contexto"]),
            ((0, 2), "contexto", a["fases"][1]["contexto"]),
        ]
        for clave in ("candidata", "oraculo", "prueba"):
            casos.append(((1,), clave, a[clave]))
        for ruta, clave, valor in casos:
            documento = expediente()
            objeto = documento
            for coleccion, indice in zip(("encargos", "fases"), ruta):
                objeto = objeto[coleccion][indice]
            objeto[clave] = valor
            with self.subTest(ruta=ruta, clave=clave, valor=valor), self.assertRaises(ValueError):
                ciclo.validar(documento)

    def test_enteros_iguales_a_bool_y_limite_inclusivo(self):
        documento = expediente()
        ficha = documento["encargos"][0]
        ficha.update(antes=1, total=1, correctas=1)
        original = codificar(documento)
        for campo in ("antes", "total", "correctas"):
            with self.subTest(campo=campo):
                ficha[campo] = True
                self.assertEqual(self.ejecutar(original, codificar(documento)), 2)
                ficha[campo] = 1
        ficha.update(antes=10000, total=10000, correctas=10000)
        datos = codificar(documento)
        self.assertEqual(self.ejecutar(datos, datos), 0)


def metadatos(modo=stat.S_IFREG, longitud=3, inodo=7, enlaces=1):
    return os.stat_result((modo, inodo, 1, enlaces, 0, 0, longitud, 0, 0, 0))


class Lectura(unittest.TestCase):
    def setUp(self):
        pila = ExitStack()
        self.addCleanup(pila.close)
        for nombre in ("open", "stat", "fstat", "read", "close"):
            setattr(self, nombre, pila.enter_context(patch.object(ciclo.os, nombre)))
        self.open.side_effect = [10, 11, 12]
        self.stat.return_value = self.fstat.return_value = metadatos()

    def test_componentes_sin_enlaces_y_lecturas_parciales(self):
        self.read.side_effect = [b"a", b"bc", b""]
        self.assertEqual(ciclo.leer_archivo("/evidencia/recibo"), (b"abc", (1, 7)))
        directorio = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        fichero = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        self.assertEqual(self.open.call_args_list, [
            call("/", directorio), call("evidencia", directorio, dir_fd=10),
            call("recibo", fichero, dir_fd=11),
        ])
        self.stat.assert_called_once_with("recibo", dir_fd=11, follow_symlinks=False)
        self.assertEqual(self.close.call_args_list, [call(10), call(12), call(11)])

    def test_enlace_intermedio(self):
        self.open.side_effect = [10, OSError(errno.ELOOP, "enlace")]
        with self.assertRaises(OSError):
            ciclo.leer_archivo("enlace/recibo")
        self.assertTrue(self.open.call_args.args[1] & os.O_NOFOLLOW)
        self.stat.assert_not_called()
        self.read.assert_not_called()
        self.close.assert_called_once_with(10)

    def test_rechazo_antes_de_abrir(self):
        for previo in (
            metadatos(stat.S_IFLNK), metadatos(stat.S_IFDIR), metadatos(stat.S_IFIFO),
            metadatos(stat.S_IFCHR), metadatos(stat.S_IFSOCK), metadatos(enlaces=2),
            metadatos(longitud=ciclo.LIMITE + 1),
        ):
            with self.subTest(previo=previo):
                self.open.reset_mock()
                self.open.side_effect = [10]
                self.stat.return_value = previo
                with self.assertRaises(ValueError):
                    ciclo.leer_archivo("recibo")
                self.assertEqual(self.open.call_count, 1)
                self.read.assert_not_called()

    def test_sustitucion_entre_stat_y_open(self):
        for actual in (
            metadatos(stat.S_IFIFO), metadatos(inodo=8),
            metadatos(enlaces=2), metadatos(longitud=ciclo.LIMITE + 1),
        ):
            with self.subTest(actual=actual):
                self.open.side_effect = [10, 11]
                self.close.reset_mock()
                self.fstat.return_value = actual
                with self.assertRaises(ValueError):
                    ciclo.leer_archivo("recibo")
                self.read.assert_not_called()
                self.assertEqual(self.close.call_args_list, [call(11), call(10)])

    def test_limite_sobre_bytes_leidos(self):
        lleno = b"x" * ciclo.LIMITE
        self.read.side_effect = [lleno, b""]
        self.assertEqual(ciclo.leer_archivo("recibo"), (lleno, (1, 7)))
        self.open.side_effect = [10, 11]
        self.read.side_effect = [lleno, b"x"]
        with self.assertRaises(ValueError):
            ciclo.leer_archivo("recibo")
        self.read.assert_called_with(11, 1)


if __name__ == "__main__":
    unittest.main()
