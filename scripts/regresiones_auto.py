"""Biblioteca ampliada con regresiones de ciclos revisados. Manual 20."""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import regresiones as r  # noqa: E402
from regresiones import exigir  # noqa: E402


# Se autoriza la fuente completa, nunca métodos, clases o rutas desde stdin.
NUEVAS = {
    "descubrimiento": ("descubrimiento/test_descubrir.py", "Descubrimiento", "DES", "WP-029"),
    "duplicaciones": ("duplicaciones/test_duplicaciones.py", "Duplicaciones", "DUP", "WP-031"),
}
SUITES = {**r.SUITES, **NUEVAS}
# SHA-256 de prueba, cierre, verificación previa y posterior en la base revisada.
FUENTES = {
    "descubrimiento": (
        "2fc885dcbe19d1c75694adebaa4409c655383ca2ef5bebe407cacf1facbf9424",
        "a20a2d9f16b2def5c0c87cd14cbb9c69829db99e0a2344b6551457955dcd22eb",
        "f45c4bf13c5707c43cf7afc6d65e1ce60607a5877202af97e45e0ac3f53344f7",
        "97a2826d8fb48acbd212fc348eb56e8cb4cf99416b436b843235e1802e4d63e2"),
    "duplicaciones": (
        "a090c0e87574463f4cd7b6bdd124cd826cb5e0c0199413e75c7d0c268201c033",
        "d0f6b0f0c5f40503086d3c025b43f9e62ce6bf1bffd03cbca43480469cb2edae",
        "5023b42098f5a09c97193da99185e221d884c2a13e49c22b44dbef759c465c52",
        "9bd9d8ad329aadcd6a7b3d0769d59e9874d4d1f9b84ec33277396854f26b1348"),
}
IMPACTO = {
    "scripts/coste_fases.py": ("costes",),
    "scripts/captura_uso.py": ("consumo",),
    "scripts/diagnostico.py": ("diagnostico", "duplicaciones"),
    "scripts/descubrir.py": ("descubrimiento", "duplicaciones"),
    "scripts/duplicaciones.py": ("duplicaciones",),
    "scripts/regresiones.py": tuple(SUITES),
    "scripts/regresiones_auto.py": tuple(SUITES),
    "tests/regresiones/catalogo.json": tuple(r.SUITES),
    "tests/regresiones/test_regresiones.py": tuple(r.SUITES),
    "tests/regresiones_auto/test_regresiones_auto.py": tuple(SUITES),
    "tests/regresiones_auto/cambio.json": tuple(SUITES),
    **{"tests/" + datos[0]: (area,) for area, datos in SUITES.items()},
}


def leer_fijado(ruta, huella):
    path = r.RAIZ / ruta
    exigir(path.resolve() == path and path.is_file() and path.stat().st_size <= 2_000_000)
    bruto = path.read_bytes()
    exigir(hashlib.sha256(bruto).hexdigest() == huella)
    return bruto.decode("utf-8")


def incorporar(area):
    """Cruzar el inventario real con los dos informes del ciclo, sin importar la suite."""
    ruta, clase, prefijo, wp = NUEVAS[area]
    prueba, cierre, rojo, verde = FUENTES[area]
    carpeta = f"evidence/{wp}/"
    leer_fijado("tests/" + ruta, prueba)
    ciclos = leer_fijado(carpeta + "ciclos.md", cierre)
    previo = leer_fijado(carpeta + "regresion-previa-C1.log", rojo)
    final = leer_fijado(carpeta + "verificacion-C1.log", verde)
    comando = f"=== COMANDO: python3 -I -B -m unittest discover -s tests/{area} -v"
    exigir(previo.startswith(comando + " -k test_c1 ===\n") and previo.endswith("=== EXIT: 1 ===\n"))
    antes = previo.splitlines()[1].split()[2]
    exigir(re.fullmatch("[0-9a-f]{40}", antes))
    lineas = json.loads(previo[previo.index("["):previo.rindex("]") + 1])
    bloque = final.split(comando + " ===\n")
    exigir(len(bloque) == 2)
    salida, marca, resto = bloque[1].partition("=== EXIT:")
    exigir(marca and resto.startswith(" 0 ===\n") and salida.rstrip().endswith("\nOK"))
    despues = salida.splitlines()[1].split()[2]
    exigir(re.fullmatch("[0-9a-f]{40}", despues) and antes != despues)
    exigir(any(fila.startswith("| C1 |") and f"| cerrado | {despues} · verificacion-C1.log · R1 APTO |" in fila
               for fila in ciclos.splitlines()))
    metodos = sorted(m for m in r.metodos(area, SUITES) if m.startswith("test_c1_"))
    exigir(metodos)
    altas = []
    for metodo in metodos:
        nombre = f"{metodo} ({Path(ruta).stem}.{clase}.{metodo})"
        fallos = sum(l.strip().startswith(nombre + " ") and l.endswith(" ... FAIL") for l in lineas)
        exigir(fallos and salida.splitlines().count(nombre + " ... ok") == 1)
        altas.append(dict(id=f"{prefijo}-{metodo}", area=area, prueba=metodo, fuente=wp + "/C1",
                          esencial=True, antes=antes, despues=despues, variantes_fallidas=fallos))
    total = sum(c["variantes_fallidas"] for c in altas)
    exigir(f"FAILED (failures={total})" in lineas)
    return altas


def validar(datos, wp):
    exigir(isinstance(datos, dict) and set(datos) == {"version", "wp", "riesgo", "cambios"})
    exigir(type(datos["version"]) is int and datos["version"] == 1 and datos["wp"] == wp)
    exigir(datos["riesgo"] in ("bajo", "medio", "alto"))
    cambios = datos["cambios"]
    exigir(isinstance(cambios, list) and 1 <= len(cambios) <= 100)
    for ruta in cambios:
        exigir(isinstance(ruta, str) and len(ruta) <= 256)
        exigir(all(re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*", parte) for parte in ruta.split("/")))
    exigir(len({ruta.lower() for ruta in cambios}) == len(cambios))


def informe(datos, modo):
    riesgo = datos["riesgo"]
    altas = [caso for area in NUEVAS for caso in incorporar(area)]
    leer_fijado("tests/regresiones/catalogo.json",
                "697267b317477323f43bb4a1978349ca65b4291f728faafd0de04d0160dc5032")
    _, biblioteca = r.seleccionar(list(r.SUITES), "medio")
    areas = set()
    sin_cobertura = []
    for indice, ruta in enumerate(datos["cambios"], start=1):
        if ruta in IMPACTO:
            areas.update(IMPACTO[ruta])
        else:
            sin_cobertura.append(indice)

    casos, excluidas = [], []
    for caso in biblioteca + altas:
        if areas and riesgo == "alto":
            motivo = "riesgo_alto"
        elif caso["area"] not in areas:
            excluidas.append(dict(id=caso["id"], motivo="otra_area"))
            continue
        elif riesgo == "bajo" and not caso["esencial"]:
            excluidas.append(dict(id=caso["id"], motivo="no_esencial"))
            continue
        else:
            motivo = "area_esencial" if riesgo == "bajo" else "area_completa"
        casos.append(dict(caso, estado="prevista", motivo=motivo))

    pendientes = []
    estado = "plan"
    if modo == "ejecutar":
        exigir(Path.cwd().resolve() == r.RAIZ)
        r.ejecutar(casos, {}, SUITES)
        pendientes = [c["id"] for c in casos if c["estado"] != "correcta"]
        estado = "correcta"
    if not casos or pendientes or sin_cobertura:
        estado = "incompleta_o_fallida"
    return dict(estado=estado, wp=datos["wp"], modo=modo, riesgo=riesgo, areas_afectadas=sorted(areas),
                altas=altas, casos=casos, excluidas=excluidas, interfaz_aparte=list(r.ui.CASOS),
                sin_cobertura=sin_cobertura, pendientes=pendientes,
                seleccionadas=len(casos), correctas=sum(c["estado"] == "correcta" for c in casos))


def main():
    try:
        exigir(len(sys.argv) == 3)
        wp, modo = sys.argv[1:]
        exigir(re.fullmatch(r"WP-[0-9]{3}", wp) and modo in ("plan", "ejecutar"))
        bruto = sys.stdin.buffer.read(65537)
        exigir(len(bruto) <= 65536)
        datos = json.loads(bruto.decode("utf-8"), object_pairs_hook=r.objeto)
        validar(datos, wp)
        resultado = informe(datos, modo)
    except (ValueError, KeyError, TypeError, RecursionError, OSError, SyntaxError, IndexError, RuntimeError):
        print("Compruebe entrada, biblioteca y evidencias de las correcciones.", file=sys.stderr)
        return 2
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 1 if resultado["estado"] == "incompleta_o_fallida" else 0


if __name__ == "__main__":
    sys.exit(main())
