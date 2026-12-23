"""Regresión de navegación. Ejecutar unittest desde la raíz del repositorio."""
from pathlib import Path
import re
import tempfile
import unittest


MANUAL = Path("docs/manual")
CAPITULOS = {
    "25": "25-reanudacion.md",
    "26": "26-prevencion.md",
    "27": "27-via-documental.md",
    "28": "28-proteccion-medicion.md",
    "29": "29-coordinacion-observacion.md",
}
ENLACE = re.compile(r"\[(\d+)\s+[^\]]+\]\((?:\./)?([^()]+)\)")


class Navegacion(unittest.TestCase):
    def comprobar(self, texto, carpeta):
        lineas = texto.splitlines()
        self.assertEqual(lineas.count("## Índice"), 1)
        principio = lineas.index("## Índice") + 1
        while principio < len(lineas) and not lineas[principio].strip():
            principio += 1
        self.assertLess(principio + 1, len(lineas), "Falta la tabla del índice")
        self.assertRegex(lineas[principio], r"^\s*\|\s*Documento\s*\|")
        self.assertRegex(lineas[principio + 1], r"^\s*\|\s*:?-{3,}:?\s*\|")

        encontrados = []
        for fila in lineas[principio + 2:]:
            if not fila.strip().startswith("|"):
                break
            primera_celda = fila.strip().split("|")[1].strip()
            enlace = ENLACE.fullmatch(primera_celda)
            etiqueta = re.match(r"\[(\d+)\b", primera_celda)
            if etiqueta and etiqueta[1] in CAPITULOS:
                self.assertIsNotNone(enlace, "Enlace de capítulo mal formado: " + fila)
            if enlace:
                numero, destino = enlace.groups()
                if numero in CAPITULOS or destino in CAPITULOS.values():
                    self.assertIn(numero, CAPITULOS)
                    self.assertEqual(destino, CAPITULOS[numero], fila)
                    self.assertTrue((carpeta / destino).is_file(), destino)
                    encontrados.append(numero)
        self.assertEqual(encontrados, list(CAPITULOS), "Filas 25 a 29 únicas y en orden")

    def test_tabla_del_manual(self):
        self.comprobar((MANUAL / "MANUAL.md").read_text(encoding="utf-8"), MANUAL)

    def test_variantes_de_navegacion(self):
        cabecera = "## Índice\n\n| Documento | Cuándo leerlo |\n|---|---|\n"
        filas = [f"| [{n} — Capítulo]({destino}) | Consulta |\n"
                 for n, destino in CAPITULOS.items()]
        posterior = "| [30 — Seguimiento](30-seguimiento.md) | Consulta |\n"
        with tempfile.TemporaryDirectory() as temporal:
            carpeta = Path(temporal)
            for nombre in (*CAPITULOS.values(), "30-seguimiento.md"):
                (carpeta / nombre).write_text("# Capítulo\n", encoding="utf-8")
            self.comprobar(cabecera + "".join(filas) + posterior, carpeta)
            variantes = {
                "ausente": filas[1:],
                "repetida": [filas[0], *filas],
                "fuera de la tabla": [*filas[1:], "\nOtra tabla\n\n", filas[0]],
                "destino de otro capítulo": [filas[0].replace(CAPITULOS["25"], CAPITULOS["26"]),
                                             *filas[1:]],
                "desorden": [filas[1], filas[0], *filas[2:]],
            }
            for nombre, variante in variantes.items():
                with self.subTest(nombre=nombre), self.assertRaises(AssertionError):
                    self.comprobar(cabecera + "".join(variante), carpeta)
            (carpeta / CAPITULOS["25"]).unlink()
            with self.subTest(nombre="destino inexistente"), self.assertRaises(AssertionError):
                self.comprobar(cabecera + "".join(filas), carpeta)
