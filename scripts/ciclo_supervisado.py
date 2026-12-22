"""Concilia recibos locales con una expectativa fijada por el custodio."""

import hashlib
import json
import os
import re
import stat
import sys


LIMITE = 128 * 1024
WP = re.compile(r"WP-[0-9]{3}")
HUELLA = re.compile(r"[0-9a-f]{64}")
ROLES = ("plan", "autor", "qa", "revision")
CAMPOS_FICHA = {
    "id", "candidata", "oraculo", "prueba", "fases", "antes", "total",
    "correctas", "leccion", "procede",
}


def exigir(condicion):
    if not condicion:
        raise ValueError("datos inválidos")


def coincide(patron, valor):
    return type(valor) is str and patron.fullmatch(valor) is not None


def campos(objeto, claves):
    exigir(type(objeto) is dict and objeto.keys() == claves)


def leer_archivo(ruta):
    """Abre cada componente sin seguir enlaces y limita la lectura efectiva."""
    partes = ruta.split(os.sep)
    nombre = partes.pop()
    exigir(nombre not in ("", ".", ".."))
    modo_dir = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    directorio = os.open(os.sep if os.path.isabs(ruta) else ".", modo_dir)
    try:
        for parte in partes:
            if parte and parte != ".":
                siguiente = os.open(parte, modo_dir, dir_fd=directorio)
                os.close(directorio)
                directorio = siguiente

        previo = os.stat(nombre, dir_fd=directorio, follow_symlinks=False)
        exigir(stat.S_ISREG(previo.st_mode) and previo.st_nlink == 1)
        exigir(previo.st_size <= LIMITE)
        modo = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        descriptor = os.open(nombre, modo, dir_fd=directorio)
        try:
            actual = os.fstat(descriptor)
            exigir(stat.S_ISREG(actual.st_mode) and actual.st_nlink == 1)
            exigir(os.path.samestat(previo, actual) and actual.st_size <= LIMITE)
            datos = bytearray()
            while len(datos) <= LIMITE:
                bloque = os.read(descriptor, LIMITE + 1 - len(datos))
                if not bloque:
                    return bytes(datos), (actual.st_dev, actual.st_ino)
                datos.extend(bloque)
            raise ValueError("archivo demasiado grande")
        finally:
            os.close(descriptor)
    finally:
        os.close(directorio)


def objeto_unico(pares):
    objeto = {}
    for clave, valor in pares:
        exigir(clave not in objeto)
        objeto[clave] = valor
    return objeto


def constante_invalida(_):
    raise ValueError("constante JSON inválida")


def validar_fases(fases, contextos):
    exigir(type(fases) is list and len(fases) == len(ROLES))
    for fase, rol in zip(fases, ROLES):
        campos(fase, {"rol", "modelo", "contexto", "resultado"})
        modelo = "gpt-6.3-astra" if rol == "revision" else "gpt-6.2-astra"
        exigir(fase["rol"] == rol and fase["modelo"] == modelo)
        exigir(fase["resultado"] == "conforme")
        contexto = fase["contexto"]
        exigir(coincide(HUELLA, contexto) and contexto not in contextos)
        contextos.add(contexto)


def validar(documento):
    campos(documento, {"version", "wp", "encargos"})
    exigir(type(documento["version"]) is int and documento["version"] == 1)
    exigir(coincide(WP, documento["wp"]))
    encargos = documento["encargos"]
    exigir(type(encargos) is list and 1 <= len(encargos) <= 2)
    exigir(documento["wp"] != "WP-038" or len(encargos) == 2)

    contextos = set()
    artefactos = set()
    for indice, ficha in enumerate(encargos):
        campos(ficha, CAMPOS_FICHA)
        exigir(ficha["id"] == ("A", "B")[indice])
        for clave in ("antes", "total", "correctas"):
            exigir(type(ficha[clave]) is int)
        exigir(1 <= ficha["antes"] <= ficha["total"] <= 10000)
        exigir(ficha["correctas"] == ficha["total"])
        for clave in ("candidata", "oraculo", "prueba", "leccion"):
            exigir(coincide(HUELLA, ficha[clave]))
        actuales = {ficha[clave] for clave in ("candidata", "oraculo", "prueba")}
        exigir(artefactos.isdisjoint(actuales))
        artefactos.update(actuales)
        validar_fases(ficha["fases"], contextos)
        if indice == 0:
            exigir(ficha["procede"] is None)
        else:
            exigir(ficha["procede"] == encargos[0]["candidata"])
            exigir(ficha["leccion"] == encargos[0]["leccion"])


def decodificar(datos):
    documento = json.loads(
        datos.decode("utf-8"),
        object_pairs_hook=objeto_unico,
        parse_constant=constante_invalida,
    )
    validar(documento)
    return documento


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) != 4:
        print("Uso: ciclo_supervisado.py WP expectativa observacion huella", file=sys.stderr)
        return 2
    wp, expectativa, observacion, huella = argv
    try:
        exigir(coincide(WP, wp) and coincide(HUELLA, huella))
        original, identidad_expectativa = leer_archivo(expectativa)
        esperada = decodificar(original)
        recibida, identidad_observacion = leer_archivo(observacion)
        exigir(identidad_expectativa != identidad_observacion)
        observada = decodificar(recibida)
    except (OSError, ValueError, RecursionError):
        print("Entrada inválida.", file=sys.stderr)
        return 2

    if (hashlib.sha256(original).hexdigest() != huella
            or esperada["wp"] != wp or esperada != observada):
        print("Discrepancia.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
