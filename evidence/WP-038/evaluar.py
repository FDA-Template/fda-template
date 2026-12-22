import importlib.util
import io
import json
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path


ARCHIVOS = {
    "a": Path("tests/ciclo_supervisado/ejercicio_a.py"),
    "b": Path("tests/ciclo_supervisado/ejercicio_b.py"),
}


def constante_invalida(_):
    raise ValueError


def leer_oraculo():
    oraculo = json.load(sys.stdin, parse_constant=constante_invalida)
    if type(oraculo) is not dict or oraculo.keys() != ARCHIVOS.keys():
        raise ValueError
    for casos in oraculo.values():
        if type(casos) is not list:
            raise ValueError
        for caso in casos:
            if type(caso) is not list or len(caso) != 2:
                raise ValueError
            texto, esperado = caso
            if type(texto) is not str or type(esperado) is not bool:
                raise ValueError
    return oraculo


def referencia(ejercicio, texto):
    try:
        valor = json.loads(texto, parse_constant=constante_invalida)
    except ValueError:
        return False

    if ejercicio == "b":
        if type(valor) is not dict or valor.keys() != {"opciones"}:
            return False
        opciones = valor["opciones"]
        return (
            type(opciones) is dict
            and opciones.keys() == {"activo"}
            and type(opciones["activo"]) is bool
        )

    pendientes = [valor]
    while pendientes:
        objeto = pendientes.pop()
        if type(objeto) is not dict or not objeto:
            return False
        for clave, hijo in objeto.items():
            if not clave:
                return False
            if type(hijo) is dict:
                pendientes.append(hijo)
            elif type(hijo) is not int:
                return False
    return True


def cargar_candidata(ejercicio):
    ruta = Path.cwd() / ARCHIVOS[ejercicio]
    if ruta.resolve(strict=True) != ruta or not ruta.is_file():
        raise ValueError
    spec = importlib.util.spec_from_file_location("ejercicio_" + ejercicio, ruta)
    if spec is None or spec.loader is None:
        raise ImportError
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    validar = modulo.validar
    if not callable(validar):
        raise TypeError
    return validar


def ejecutar():
    if len(sys.argv) not in (2, 3):
        return 2
    ejercicio = sys.argv[1]
    modo = sys.argv[2] if len(sys.argv) == 3 else "despues"
    if ejercicio not in ARCHIVOS or modo not in ("antes", "despues"):
        return 2

    casos = leer_oraculo()[ejercicio]
    if not casos:
        return 2

    resultados = []
    fallos = []
    with io.StringIO() as salida, redirect_stdout(salida), redirect_stderr(salida):
        if modo == "despues":
            validar = cargar_candidata(ejercicio)
        for indice, (texto, esperado) in enumerate(casos):
            if modo == "antes":
                resultado = referencia(ejercicio, texto)
                valido = True
            else:
                try:
                    resultado = validar(texto)
                    valido = type(resultado) is bool
                except BaseException:
                    valido = False
                if not valido:
                    # Un rechazo por incumplimiento siempre cuenta como fallo.
                    resultado = False
            resultados.append(resultado)
            if not valido or resultado is not esperado:
                fallos.append(indice)

    informe = {
        "ejercicio": ejercicio,
        "modo": modo,
        "total": len(casos),
        "correctas": len(casos) - len(fallos),
        "fallos": fallos,
        "resultados": resultados,
    }
    print(json.dumps(informe, separators=(",", ":")))
    return int(bool(fallos))


try:
    codigo = ejecutar()
except BaseException:
    codigo = 2
sys.exit(codigo)