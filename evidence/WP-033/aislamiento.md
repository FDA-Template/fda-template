# Ensayo entre dos contextos de lectura

Código de ae8400b64e7959da9f10c0b898338a7ab6910baa en macOS, Python 3.11.
Dos procesos aislados, sin red ni escritura de archivos salvo el dispositivo
nulo. Solo comparten el código local de confianza y un canal de salida
estándar a entrada estándar. Identificadores y referencias de destino
ficticios. Las sondas comprueban que cada proceso tiene denegada la lectura
de los datos del otro. El destinatario compara lo recibido con su referencia,
repite la comprobación sin permiso y luego sin PR.

El primer arranque no pudo importar memoria_errores porque Python necesita
enumerar scripts para resolver sus módulos. Se autorizó la lectura del
directorio en sí, conservando la lista explícita de archivos legibles.
No se modificaron los permisos del sistema ni el código del ensayo.

## Resultado observado

```text
destino acceso denegado a la red
destino acceso denegado de escritura
destino acceso denegado al otro contexto
origen acceso denegado a la red
origen acceso denegado de escritura
origen acceso denegado al otro contexto
Paquete recibido idéntico al previsto
{"wp": "WP-033", "simulacion": true, "adoptada": false, "leccion": "ERR-001/v1", "lectores": {"permisivo": {"control": true, "variante": true}, "estricto": {"control": true, "variante": false}}, "estado": "ensayo_completo"}
EXIT 0
{"wp": "WP-033", "simulacion": true, "adoptada": false, "leccion": "ERR-001/v1", "estado": "falta_autorizacion"}
EXIT 1
{"wp": "WP-033", "simulacion": true, "adoptada": false, "leccion": "ERR-001/v1", "estado": "falta_pr"}
EXIT 1
Salida conjunta con pipefail activado 0
```

## Reproducción del contraste adicional

Desde la raíz física de la copia aislada en /private/tmp, sustituir RAIZ y
PADRE por las rutas absolutas de la copia y su directorio padre en ambos
perfiles. Usar cada prefijo seguido por `-c`, el siguiente programa como
único argumento y el rol correspondiente. Unir las dos órdenes mediante una
tubería con pipefail activo. Las salidas de las sondas van por stderr y
su orden entre procesos puede variar.

```python
import sys,json,socket,subprocess
from pathlib import Path
rol=sys.argv[1]
def denegado(nombre, operacion):
    try:
        operacion()
    except PermissionError:
        print(rol, "acceso denegado", nombre, file=sys.stderr)
    else:
        raise SystemExit(4)
denegado("a la red",lambda:socket.create_connection(("127.0.0.1",1)))
denegado("de escritura",lambda:Path("sonda").touch(exist_ok=False))
ejemplo=Path("docs/manual/ejemplos/transferencia.json")
denegado("al otro contexto",lambda:(ejemplo if rol=="origen" else Path("memoria/errores.json")).read_bytes())
cmd=[sys.executable,"-I","-B","scripts/transferencia.py","WP-033",rol]
if rol=="origen":
    salida=subprocess.run(cmd+["ERR-001"],input=b"",capture_output=True,check=True)
    sys.stdout.buffer.write(salida.stdout)
else:
    local=json.loads(ejemplo.read_bytes())
    recibido=json.load(sys.stdin)
    if recibido!=local["paquete"]:
        raise SystemExit(5)
    print("Paquete recibido idéntico al previsto",flush=True)
    local["paquete"]=recibido
    for cambio,codigo in (({},0),({"autorizacion":None},1),({"pr":None},1)):
        proc=subprocess.run(cmd,input=json.dumps(dict(local,**cambio)).encode())
        if proc.returncode!=codigo:
            raise SystemExit(6)
        print("EXIT",codigo,flush=True)
```

### Prefijo de origen

```bash
/usr/bin/env -i PATH=/usr/local/bin:/usr/bin:/bin HOME=/nonexistent LC_ALL=C /usr/bin/sandbox-exec -p '(version 1)
(allow default)
(deny network*)
(deny file-write*)
(allow file-write-data (literal "/dev/null"))
(deny file-read-data (subpath "/Users") (subpath "/private/tmp"))
(allow file-read-data (literal "RAIZ") (literal "PADRE") (literal "/private/tmp"))
(allow file-read-data (literal "RAIZ/scripts/transferencia.py"))
(allow file-read-data (literal "RAIZ/scripts/memoria_errores.py"))
(allow file-read-data (literal "RAIZ/scripts/coste_fases.py"))
(allow file-read-data (literal "RAIZ/scripts/regresiones_auto.py"))
(allow file-read-data (literal "RAIZ/scripts/regresiones.py"))
(allow file-read-data (literal "RAIZ/scripts/casos_interfaz.py"))
(allow file-read-data (literal "RAIZ/memoria/errores.json"))
(allow file-read-data (literal "RAIZ/evidence/WP-022/ciclos.md"))
(allow file-read-data (literal "RAIZ/evidence/WP-023/ciclos.md"))
(allow file-read-data (literal "RAIZ/evidence/WP-024/ciclos.md"))
(allow file-read-data (literal "RAIZ/evidence/WP-025/ciclos.md"))
(allow file-read-data (literal "RAIZ/evidence/WP-027/ciclos.md"))
(allow file-read-data (literal "RAIZ/tests/finops/test_coste_fases.py"))
(allow file-read-data (literal "RAIZ/tests/diagnostico/test_diagnostico.py"))
(allow file-read-data (literal "RAIZ/tests/finops/test_captura_uso.py"))
(allow file-read-data (literal "RAIZ/tests/regresiones/test_regresiones.py"))
(allow file-read-data (literal "RAIZ/tests/aprendizaje/test_aprendizaje.py"))
(allow file-read-data (literal "RAIZ/scripts"))' /usr/local/bin/python3 -I -B
```

### Prefijo de destino

```bash
/usr/bin/env -i PATH=/usr/local/bin:/usr/bin:/bin HOME=/nonexistent LC_ALL=C /usr/bin/sandbox-exec -p '(version 1)
(allow default)
(deny network*)
(deny file-write*)
(allow file-write-data (literal "/dev/null"))
(deny file-read-data (subpath "/Users") (subpath "/private/tmp"))
(allow file-read-data (literal "RAIZ") (literal "PADRE") (literal "/private/tmp"))
(allow file-read-data (literal "RAIZ/scripts/transferencia.py"))
(allow file-read-data (literal "RAIZ/scripts/memoria_errores.py"))
(allow file-read-data (literal "RAIZ/scripts/coste_fases.py"))
(allow file-read-data (literal "RAIZ/docs/manual/ejemplos/transferencia.json"))
(allow file-read-data (literal "RAIZ/scripts"))' /usr/local/bin/python3 -I -B
```

La denegación de lecturas se refiere a datos de usuario y temporales fuera
de las rutas permitidas en macOS. El ensayo no mide el aislamiento de una
infraestructura de producción.
