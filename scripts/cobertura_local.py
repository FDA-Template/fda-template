"""Comprueba la cobertura externa con el inventario y los recibos de coordinación."""

import hashlib
import json
import os
import re
import stat
import sys


MAX_BYTES = 1024 * 1024
MAX_LISTA = 1024
REVISION = re.compile(r'[0-9a-f]{40}')
IDENTIDAD = re.compile(r'[A-Za-z0-9_-]{1,64}')
COMPONENTE = re.compile(r'[A-Za-z0-9_.-]+')
RIESGOS = ('bajo', 'medio', 'alto')


def exigir(condicion):
    if not condicion:
        raise ValueError('Entrada inválida')


def objeto_unico(pares):
    objeto = {}
    for clave, valor in pares:
        exigir(clave not in objeto)
        objeto[clave] = valor
    return objeto


def leer_json(flujo, huella=None):
    datos = flujo.read(MAX_BYTES + 1)
    exigir(len(datos) <= MAX_BYTES)
    if huella is not None:
        exigir(hashlib.sha256(datos).hexdigest() == huella)
    return json.loads(datos.decode('utf-8'), object_pairs_hook=objeto_unico)


def leer_archivo(ruta, huella):
    exigir(re.fullmatch(r'[0-9a-f]{64}', huella))
    partes = ruta.split('/')
    exigir(partes[-1] != '')
    directorio = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    padre = os.open('/' if ruta.startswith('/') else '.', directorio)
    try:
        for parte in partes[:-1]:
            if parte and parte != '.':
                siguiente = os.open(parte, directorio, dir_fd=padre)
                os.close(padre)
                padre = siguiente
        opciones = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_NOCTTY
        archivo = os.open(partes[-1], opciones, dir_fd=padre)
        try:
            exigir(stat.S_ISREG(os.fstat(archivo).st_mode))
            with os.fdopen(archivo, 'rb', closefd=False) as flujo:
                return leer_json(flujo, huella)
        finally:
            os.close(archivo)
    finally:
        os.close(padre)


def campos(objeto, nombres):
    exigir(isinstance(objeto, dict) and objeto.keys() == set(nombres.split()))


def lista(valor):
    exigir(isinstance(valor, list) and len(valor) <= MAX_LISTA)
    return valor


def texto(valor, patron):
    exigir(isinstance(valor, str) and patron.fullmatch(valor))
    return valor


def rutas_y_reglas(declaracion, catalogo):
    grafias = {}

    def ruta(valor):
        exigir(isinstance(valor, str) and 0 < len(valor) <= 255)
        for parte in valor.split('/'):
            exigir(parte not in ('.', '..') and COMPONENTE.fullmatch(parte))
        exigir(grafias.setdefault(valor.casefold(), valor) == valor)
        return valor

    necesarias = set()
    for clave in ('previstas', 'reales'):
        valores = lista(declaracion[clave])
        grupo = {ruta(valor) for valor in valores}
        exigir(len(grupo) == len(valores))
        necesarias.update(grupo)

    reglas = {}
    for regla in lista(catalogo['reglas']):
        campos(regla, 'ruta riesgo casos')
        exigir(regla['riesgo'] in RIESGOS)
        clave = (ruta(regla['ruta']), regla['riesgo'])
        exigir(clave not in reglas)
        casos = [texto(caso, IDENTIDAD) for caso in lista(regla['casos'])]
        exigir(len({caso.casefold() for caso in casos}) == len(casos))
        reglas[clave] = casos
    return necesarias, reglas


def ejecuciones_ok(recibos, candidata):
    vistos = set()
    correctos = set()
    for recibo in lista(recibos['ejecuciones']):
        campos(recibo, 'id candidata resultado')
        ident = texto(recibo['id'], IDENTIDAD)
        plegado = ident.casefold()
        exigir(plegado not in vistos)
        vistos.add(plegado)
        revision = texto(recibo['candidata'], REVISION)
        resultado = recibo['resultado']
        exigir(resultado in ('ok', 'fallo', 'omitido'))
        if revision == candidata and resultado == 'ok':
            correctos.add(ident)
    return correctos


def comprobar(argumentos):
    wp, ruta_catalogo, huella_catalogo, ruta_recibos, huella_recibos = argumentos
    exigir(re.fullmatch(r'WP-[0-9]{3}', wp))
    declaracion = leer_json(sys.stdin.buffer)
    catalogo = leer_archivo(ruta_catalogo, huella_catalogo)
    recibos = leer_archivo(ruta_recibos, huella_recibos)
    campos(declaracion, 'version wp origen candidata previstas reales riesgo')
    campos(catalogo, 'version wp origen procedencia reglas')
    campos(recibos, 'version wp origen procedencia ejecuciones')
    origen = texto(declaracion['origen'], REVISION)
    for documento in (declaracion, catalogo, recibos):
        exigir(type(documento['version']) is int and documento['version'] == 1)
        exigir(documento['wp'] == wp and documento['origen'] == origen)
    exigir(catalogo['procedencia'] == 'local' and recibos['procedencia'] == 'local')
    candidata = texto(declaracion['candidata'], REVISION)
    riesgo = declaracion['riesgo']
    exigir(riesgo in RIESGOS)
    rutas, reglas = rutas_y_reglas(declaracion, catalogo)
    correctos = ejecuciones_ok(recibos, candidata)
    if not rutas:
        return 1
    for ruta in rutas:
        casos = reglas.get((ruta, riesgo))
        if not casos or not correctos.issuperset(casos):
            return 1
    return 0


if __name__ == '__main__':
    try:
        codigo = comprobar(sys.argv[1:])
    except (ValueError, OSError, RecursionError):
        codigo = 2
    print(json.dumps({'externa': codigo}, separators=(',', ':')))
    sys.exit(codigo)
