"""Contrato portátil de observaciones de interfaz. Sin navegador ni datos de usuario."""
import re

# Paso, vista, selección, acción habilitada, datos visibles, escrituras confirmadas.
CASOS = {
    "UI-01": ("recarga_lenta", "Con A seleccionado, iniciar dos recargas en orden.",
              [("esperar_recarga", "cargando", "A", False, True, 0),
               ("recibir_nueva", "actual", "A", True, True, 0),
               ("recibir_antigua", "actual", "A", True, True, 0)]),
    "UI-02": ("error_y_recuperacion", "Comenzar una consulta sin datos ni selección.",
              [("fallar", "error", None, False, False, 0),
               ("reintentar", "cargando", None, False, False, 0),
               ("recuperar", "actual", None, False, True, 0),
               ("seleccionar", "actual", "A", True, True, 0)]),
    "UI-03": ("conservar_seleccion", "Preparar A y B y cambiar el orden sin cambiar sus identidades.",
              [("seleccionar", "actual", "A", True, True, 0),
               ("reordenar", "ordenada", "A", True, True, 0),
               ("retirar_seleccionada", "actual", None, False, True, 0)]),
    "UI-04": ("caducidad", "Seleccionar una opción válida y avanzar el reloj hasta su vencimiento.",
              [("seleccionar", "actual", "A", True, True, 0),
               ("vencer", "caducada", "A", False, True, 0),
               ("intentar_confirmar", "caducada", "A", False, True, 0)]),
    "UI-05": ("revocacion", "Con una lectura pendiente, retirar el acceso durante la sesión.",
              [("seleccionar", "actual", "A", True, True, 0),
               ("revocar", "sin_acceso", None, False, False, 0),
               ("recibir_tardia", "sin_acceso", None, False, False, 0),
               ("intentar_confirmar", "sin_acceso", None, False, False, 0)]),
}
CAMPOS = ("paso", "vista", "seleccion", "confirmar", "datos_visibles", "guardados")
PASOS = {fila[0] for _, _, pasos in CASOS.values() for fila in pasos}
VISTAS = {fila[1] for _, _, pasos in CASOS.values() for fila in pasos} | {"anterior"}


def plan():
    return [dict(id=clave, area="interfaz", prueba=nombre, fuente="WP-025",
                 preparacion=inicio, pasos=[dict(zip(CAMPOS, fila)) for fila in pasos])
            for clave, (nombre, inicio, pasos) in CASOS.items()]


def validar(datos, wp, origen, revision):
    if not isinstance(datos, dict) or set(datos) != {"wp", "revision", "origen", "casos"}:
        raise ValueError
    if datos["wp"] != wp or datos["origen"] != origen or datos["revision"] != revision:
        raise ValueError
    if origen == "observada":
        if not revision or not re.fullmatch(r"[a-f0-9]{40}", revision):
            raise ValueError
    elif origen != "ensayo" or revision is not None:
        raise ValueError
    casos = datos["casos"]
    if not isinstance(casos, dict) or not casos.keys() <= CASOS.keys():
        raise ValueError
    for filas in casos.values():
        if not isinstance(filas, list):
            raise ValueError
        for fila in filas:
            if not isinstance(fila, dict) or set(fila) != set(CAMPOS):
                raise ValueError
            if (fila["paso"] not in PASOS or fila["vista"] not in VISTAS
                    or fila["seleccion"] not in ("A", "B", None)
                    or type(fila["confirmar"]) is not bool
                    or type(fila["datos_visibles"]) is not bool
                    or type(fila["guardados"]) is not int or fila["guardados"] < 0):
                raise ValueError
    return casos


def comprobar(caso, observaciones):
    """Reporta la primera divergencia sin reproducir el contenido recibido."""
    filas = observaciones.get(caso["id"])
    if filas is None or len(filas) < len(caso["pasos"]):
        return {"estado": "omitida", "motivo": "faltan_pasos"}
    if len(filas) > len(caso["pasos"]):
        return {"estado": "fallo", "motivo": "sobran_pasos"}
    for esperado, real in zip(caso["pasos"], filas):
        distintos = [campo for campo in CAMPOS if esperado[campo] != real[campo]]
        if distintos:
            return dict(estado="fallo", paso=esperado["paso"], campos=distintos)
    return {"estado": "correcta"}
