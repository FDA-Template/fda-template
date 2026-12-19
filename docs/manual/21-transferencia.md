[← Manual](MANUAL.md)

# 21 — Transferencia de aprendizajes entre proyectos

Una prueba de rechazo puede pasar por el motivo equivocado. En
[WP-022, hallazgo H1](../../evidence/WP-022/ciclos.md), el documento usado
para probar una clave repetida conservaba otro defecto. El programa podía
rechazarlo aunque se hubiera perdido el control de duplicados. La
[prueba corregida](../../tests/finops/test_coste_fases.py#L138) parte de un
documento válido y cambia una sola cosa.

## Qué puede aprovechar otro equipo

Si el contrato exige claves únicas, esta pareja de documentos sintéticos
permite comprobar si el lector detecta una clave repetida.

| Documento | Lector que conserva el último valor | Lector que exige claves únicas |
|---|---|---|
| `{"nivel":2}` | Acepta | Acepta |
| `{"nivel":2,"nivel":2}` | Acepta | Rechaza |

Aceptar el control es indispensable. Si ambos documentos se rechazan, la
prueba no demuestra por qué. Si el destino permite claves repetidas, descartar
esta regla para ese contrato. No trasladar una decisión de negocio como si
fuera universal.

## Reproducir el ensayo de la FDA

En una copia revisada, desde su raíz, con Python 3.11 y el aislamiento del WP,
ejecutar las dos órdenes. La segunda utiliza una copia de referencia del
paquete dentro de una [ficha ficticia de destino](ejemplos/transferencia.json).
La [demostración aislada](../../evidence/WP-033/aislamiento.md) conecta
directamente los dos procesos y comprueba la igualdad antes del ensayo.

```bash
python3 -I -B scripts/transferencia.py WP-033 origen ERR-001
python3 -I -B scripts/transferencia.py WP-033 destino < docs/manual/ejemplos/transferencia.json
```

El [emisor y receptor](../../scripts/transferencia.py) se invocan por
separado con el identificador de encargo explícito. El emisor admite solo
ERR-001 de la [memoria](16-memoria-errores.md). Contrasta las huellas SHA-256
del registro, el cierre y el archivo de pruebas revisados en la base de
WP-033. Verifica vigencia y referencias. Construye desde constantes el ID
versionado, la procedencia pública, la regla y la pareja de prueba. Nunca
incluye explicaciones libres, entradas del operador, código ni registros.

El receptor no necesita abrir archivos de origen. Exige coincidencia exacta
del paquete con su referencia local. Comprueba los dos lectores con código
local fijo. Los datos no proporcionan rutas, instrucciones ni código ejecutable.
Las huellas detectan diferencias respecto a las fuentes fijadas. No autentican
al remitente ni comprueban si existe una retirada posterior en otro repositorio.

## Qué se comprueba en el destino ficticio

La ficha local del receptor es JSON UTF-8 de hasta 16 384 bytes, sin claves
repetidas ni campos extra. Versión entera 1, WP del ensayo igual al argumento,
paquete público y contexto obligatorios. La autorización y la PR pueden faltar
o valer null para representar requisitos pendientes. Nunca incluirlas en
el paquete del emisor.

El contexto declara el laboratorio ficticio (una letra de b a z), el WP
de destino con tres dígitos, la lección versionada, la revisión de 40
caracteres hexadecimales minúsculos y la política `claves_unicas` o
`admite_repetidas`. El permiso y la PR deben repetir las mismas cuatro
referencias. Se exige aprobación booleana verdadera y una PR abierta de
número entero positivo de hasta nueve cifras. Se trata de datos de ensayo.
Podrían inventarse. Ninguna declaración de esa ficha autoriza una acción.

| Salida | Qué significa |
|---|---|
| 0 en origen | Paquete preparado en la salida estándar. No se hace ningún envío. |
| 0 en destino | `ensayo_completo`. Coinciden las referencias y los lectores responden como se esperaba. `adoptada` sigue en falso. |
| 1 | `incompatible`, `referencia_ajena`, `falta_autorizacion` o `falta_pr`. Resolver la causa en destino antes de continuar. |
| 2 | Error de formato, procedencia, fuente o contraste. No hay informe parcial. Revisar la copia y el ejemplo. |

## Antes de adoptar realmente

1. **Origen.** Revisar con la persona responsable la causa, vigencia de la
   corrección, permiso de divulgación y utilidad fuera del proyecto. Conservar
   las evidencias completas allí. Si una referencia revela información privada,
   bloquear la transferencia. Redactar un caso inventado y revisar la versión
   exacta que se propone compartir. Hay que autorizar por separado cualquier
   envío. La herramienta actual solo conoce el ejemplo público de la FDA.
2. **Destino.** Comparar la regla con el contrato local y buscar si ya existe
   una prueba equivalente. Confirmar con el responsable que la versión sigue
   vigente. Registrar autorización propia y presupuesto en el WP del destino.
   Aplicar el [manual 09](09-piloto-supervisado.md) antes de ejecutar allí.
3. **Prueba y PR.** En el entorno autorizado, reproducir el caso con el
   código real del destino y conservar control y variante. Registrar versión
   de la lección, repositorio, WP y revisión en la PR de adopción. Contrastar
   la autorización original y la PR con sus fuentes reales. Ante cambios de
   revisión, repetir el contraste y renovar el permiso si no los cubre.
   Requerir revisión independiente, controles y fusión humana. Registrar la
   aceptación de uso aparte. Una retirada posterior requiere nueva evaluación.

La entrega ensaya estos límites en dos contextos locales. No conecta
repositorios, habilita adopción automática ni añade lecciones a otros
proyectos. Ampliar casos, referencias o formatos exige revisión y pruebas.
