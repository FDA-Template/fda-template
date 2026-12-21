import re
from json.decoder import scanstring


_ESPACIOS = re.compile(r"[ \t\r\n]*")
_ENTERO = re.compile(r"-?(?:0|[1-9][0-9]*)")


def validar(texto):
    if not isinstance(texto, str):
        return False

    fin = len(texto)
    pos = _ESPACIOS.match(texto).end()
    if not texto.startswith("{", pos):
        return False

    claves_por_objeto = [set()]
    pos += 1

    while True:
        pos = _ESPACIOS.match(texto, pos).end()
        if not texto.startswith('"', pos):
            return False
        try:
            clave, pos = scanstring(texto, pos + 1)
        except ValueError:
            return False

        claves = claves_por_objeto[-1]
        if not clave or clave in claves:
            return False
        claves.add(clave)

        pos = _ESPACIOS.match(texto, pos).end()
        if not texto.startswith(":", pos):
            return False
        pos = _ESPACIOS.match(texto, pos + 1).end()

        if texto.startswith("{", pos):
            claves_por_objeto.append(set())
            pos += 1
            continue

        entero = _ENTERO.match(texto, pos)
        if entero is None:
            return False
        pos = _ESPACIOS.match(texto, entero.end()).end()

        while texto.startswith("}", pos):
            claves_por_objeto.pop()
            pos = _ESPACIOS.match(texto, pos + 1).end()
            if not claves_por_objeto:
                return pos == fin

        if not texto.startswith(",", pos):
            return False
        pos += 1