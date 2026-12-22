import json


def _objeto_sin_duplicados(pares):
    objeto = {}
    for clave, valor in pares:
        if clave in objeto:
            raise ValueError("Clave duplicada")
        objeto[clave] = valor
    return objeto


def validar(texto):
    if not isinstance(texto, str):
        return False

    try:
        raiz = json.loads(texto, object_pairs_hook=_objeto_sin_duplicados)
    except (ValueError, RecursionError):
        return False

    if not isinstance(raiz, dict) or raiz.keys() != {"opciones"}:
        return False

    opciones = raiz["opciones"]
    return (
        isinstance(opciones, dict)
        and opciones.keys() == {"activo"}
        and type(opciones["activo"]) is bool
    )