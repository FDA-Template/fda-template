# WP-035 — Paquete Python de primer nivel por decisión explícita

estado: in_review
prioridad: P1
base_git: 5518b5b31f1631c53d73f91d07293b5a52bc92f1
agente_responsable: gpt-6.2-astra
agente_revisor: gpt-6.3-astra independiente en lectura y seguridad
requisitos: instancia de operación local del 21 de diciembre de 2026
adr: ADR-001 I1 a I4, DEC-010 y DEC-018 con decisión de instancia en evidence/WP-035/instancia.md
presupuesto_max_eur: 0
max_ciclos_correccion: 2

## Objetivo y contexto

Admitir en los tres lectores exactamente una raíz adicional, solo mediante la opción de coordinación --paquete NOMBRE al FINAL de los argumentos, después de las raíces. Conservar llamadas existentes y huellas sin opción. El valor debe corresponder a una raíz simple de primer nivel solicitada de forma literal, identificador ASCII Python no reservado, no sensible, no oculto ni coincidente por mayúsculas con una raíz histórica. Nada leído del árbol puede conceder ese permiso. Mantener todos los límites, exclusiones y la prohibición de enlaces. Vincular el permiso y las raíces a la huella de reutilización. La copia ficticia paquete_demo ha de analizarse sin moverla bajo src, servir al plan de reutilización y permitir ver la copia entre dos revisiones de Git. Rechazar omisión, opción repetida, componentes peligrosos, solapamientos, alias de mayúsculas y sustitución de un padre por enlace en cualquier revisión. Usar validar_raices de descubrir, preparar de reutilizacion y fuentes de duplicaciones. Por la cobertura fijada, añadir pruebas en una carpeta nueva. En el manual explicar también que un ejemplo de reutilización con huella antigua requiere preparar de nuevo y cotejar referencias, nunca cambiarla sin revisar.

### Decisión de reutilización antes de programar

Consultar buscar.json y memoria.json del expediente. Riesgo alto por entrada no fiable. Partir de un positivo y variar solo una propiedad según ERR-001. Contrastar la alternativa de mantener el límite actual y verificar los consumidores. Las 53 regresiones del control de dependencias no cubren por sí solas el cambio nuevo.

## Alcance (incluido / fuera de alcance)

Solo el objetivo anterior en una copia íntegra de la base. El plan P0 y las pruebas QA0 se fijan antes de A0. Ningún cambio en terceros, producto, agentes, políticas, permisos, CI o pruebas históricas. Solo datos sintéticos o de la propia fábrica.

## Archivos permitidos

- docs/manual/ejemplos/reutilizacion-fda.json
- work-packages/WP-035-raices.md
- evidence/WP-035/**
- scripts/descubrir.py
- scripts/reutilizacion.py
- scripts/duplicaciones.py
- docs/manual/17-descubrimiento.md
- docs/manual/18-reutilizacion.md
- docs/manual/19-duplicaciones.md
- tests/raices/test_raices.py

## Archivos prohibidos

- work-packages/ACTIVE
- .github/**
- .claude/**
- .codex/**
- .agents/**
- CLAUDE.md
- AGENTS.md
- CODEOWNERS
- specs/**

## Contratos técnicos

Preservar las interfaces por defecto. Rechazar errores en lugar de declarar éxito parcial. Ninguna entrada puede ordenar la ejecución de código. Verificar entradas adversas en QA y conservar el cambio mínimo.

## Entorno autorizado

Python 3.11 estándar, Git y bash en copias aisladas sin red, sin credenciales ni datos de usuario. La llamada de modelo se realiza separadamente en lectura con material seleccionado. Autoría solo propone contenido para rutas técnicas y documentación. Las pruebas fijas y la aceptación pertenecen a coordinación y QA.

El plan de aceptación fijado en evidence/WP-035/plan.md y evidence/WP-035/criterios.md forma parte del contrato. Oráculo externo de QA congelado con SHA-256 09160dd3437a657089fc84a4a527722d1e64383a690bccbd2b38c3e85f66b188.

Enmienda humana incorporada antes de C1 en evidence/WP-035/enmienda.md. Solo renovar la huella comprobada del ejemplo.

## Verificación

```bash
bash tests/governance/check-active.sh
python3 -IB evidence/WP-000/checks/check-manual.py
python3 -IB -m unittest discover -s tests/raices -v
python3 -IB -m unittest discover -s tests/descubrimiento -v
python3 -IB -m unittest discover -s tests/reutilizacion -v
python3 -IB -m unittest discover -s tests/duplicaciones -v
python3 -IB scripts/regresiones_auto.py WP-035 ejecutar < evidence/WP-035/impacto.json
python3 -IB scripts/duplicaciones.py WP-035 5518b5b31f1631c53d73f91d07293b5a52bc92f1 HEAD scripts tests/raices
python3 scripts/check_scope.py WP-035 "${CONTRACT_BASE:?}...HEAD"
```

Deben pasar los casos acordados y sus negativos, las suites relevantes, las regresiones de dependencias y el alcance. Una prueba ausente invalida la aceptación.

## Evidencias exigidas

P0 planificación, QA0 aceptación, A0 propuesta, QA1 contraste y R0 supervisión independiente, con recibos de uso, revisión candidata, resultados y lagunas. Cuota no atribuible, sin cierre económico. No hay integración automática.

## Condiciones de parada específicas

Manual 05. Dos correcciones como máximo tras apertura versionada. Detener ante desvíos de alcance, seguridad o coste.

## Migración / rollback

Conservar la evidencia y desechar la rama provisional para mantener intacta la base.
