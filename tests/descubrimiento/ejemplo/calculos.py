"""Ejemplo sintético. Se inspecciona el texto sin cargar el módulo."""


def centro(valores):
    if not valores:
        raise ValueError("Se necesita al menos un dato")
    return sum(valores) / len(valores)


def media(archivo):
    return archivo.suffix in {".mp4", ".mp3"}
