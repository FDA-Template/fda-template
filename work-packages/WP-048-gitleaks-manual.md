# WP-048 — Corregir dos falsos positivos de Gitleaks en las pruebas del manual

estado: in_progress
prioridad: P0
base_git: 06e2f7c29cd374b9159ab9bd196040044df1b268
rama: wp/WP-048-gitleaks-manual
destino: main
riesgo: medio
presupuesto_max_eur: 0
max_ciclos_correccion: 2

## Resultado y autoridad

Iván autoriza corregir las dos pruebas en FDA-Template/fda-template, verificar la candidata, publicar la rama de WP-048 y abrir su PR. La aceptación y la fusión corresponden a Iván. Codex custodia los recibos y comunica los checks de la cabeza publicada. [Instancia](../evidence/WP-048/instancia.md).

## Archivos permitidos

- work-packages/WP-048-gitleaks-manual.md
- evidence/WP-048/instancia.md
- evidence/WP-048/cost.md
- tests/reanudacion/test_reanudacion.py
- tests/prevencion/test_prevencion.py

## Archivos prohibidos

- work-packages/ACTIVE
- work-packages/_TEMPLATE.md
- .github/**
- .claude/**
- .codex/**
- .agents/**
- .githooks/**
- CLAUDE.md
- AGENTS.md
- CODEOWNERS
- docs/**
- scripts/**
- specs/**
- memoria/**
- fda.lock.json
- .gitleaksignore
- .gitleaks.toml

Quedan fuera las demás rutas, los cambios de gobierno, CI y configuración del escáner, las excepciones de Gitleaks, las supresiones en el código y la reescritura del historial.

## Cambio y pruebas de aceptación

1. Fijar el commit con el contrato, la instancia y el coste de apertura. QA independiente congela antes de autoría el oráculo, su fuente de comparación y sus huellas bajo custodia externa. Sobre la base contractual debe registrar el fallo esperado.
2. En los métodos `test_enlaces_del_entregable` y `test_indice_y_piloto` renombrar exclusivamente la variable local `capitulo` a `archivo`, incluida cada referencia dentro de expresiones interpoladas. Las cadenas de texto, las aserciones y el formato se conservan. El oráculo construye los dos archivos esperados desde la fuente de la base fijada y exige igualdad de bytes en la candidata. Comprueba los tres documentos de apertura, los modos y las rutas cambiadas desde la base original y desde la contractual.
3. Ejecutar Gitleaks 8.24.3 con redacción íntegra y la configuración existente. En la base, reproducir los dos avisos de las pruebas con `-1` y con el rango desde el padre del squash hasta la base. En la candidata, exigir cero hallazgos en cada uno de tres escaneos: último commit con `-1`, rango de la PR desde la base exclusiva hasta la candidata inclusiva y exportación de los cinco archivos cambiados. Escanear además el árbol completo de ambas revisiones exportado sin historial. La base registra tres hallazgos. En la candidata exigir exactamente los de la base menos los dos corregidos. El único aviso restante debe corresponder al SHA de integridad heredado de WP-020, con regla `generic-api-key`, ruta `evidence/WP-020/origen-y-preservacion.json`, línea 9 y archivo idéntico byte a byte al de la base. Conservar código y metadatos censurados de cada ejecución. En una copia temporal fuera de Git, comprobar que el escáner detecta un control positivo sintético con la misma regla. Custodiar solo evidencia censurada.
4. Ejecutar `python3 -IB -m unittest discover -s` por separado para `tests/reanudacion`, `tests/prevencion` y `tests/integracion_manual`, con `FDA_INTEGRADA` apuntando a una copia histórica limpia de `77840e2f09b9fe32a972d169f6535f7ff3473381`. Exigir éxito de cada suite y de Ruff sobre ambos archivos Python. Verificar el alcance con el contrato fijado y comparar objetos y modos Git en los dos tramos.
5. Contrastar las rutas previstas y reales, ejecutar las regresiones seleccionadas y cubrir cada ruta sin selección con una prueba directa identificada. Aplicar prevención WP-043 sobre el OID candidato con consulta de memoria, selección, pruebas y recibo externo de QA. Exigir `apto` y código 0. En el mismo OID obtener revisión técnica y seguridad independientes. Ejecutar el lector de ciclo y el control WP-039 desde las copias fiables de la instancia, ambos conformes y con código 0. Archivar fuera de la candidata las entradas, huellas, ancla, órdenes, salidas, códigos y dictámenes ligados a su OID. Revalidar cada OID nuevo antes de presentar.

## Límites, parada y reversión

Un pase inicial y hasta dos correcciones C1/C2, con apertura previa que identifique OID, hallazgo, alcance y criterio de cierre. Máximo 15 minutos por intervención, suscripción y 0 € adicionales. Pruebas aisladas, datos públicos o sintéticos, red de pruebas denegada. Detenerse ante falta de evidencia, cambio de alcance, acceso a secretos, fallo de aislamiento, sobrecoste o agotamiento de C2. Conservar la evidencia y apartar la rama local para volver a la base limpia. Si la PR ya está abierta, comunicar su estado y reservar la decisión a Iván.
