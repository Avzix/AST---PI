# Metodología y plan (D4)

## Enfoque
Desarrollo iterativo e incremental inspirado en la [Guía de Scrum](https://scrumguides.org/) (Schwaber & Sutherland, 2020), adaptado a una práctica individual. Se definieron los flujos F1–F6 y sus criterios de aceptación antes de verificar el prototipo. Por ejemplo, el requisito RF-01 del registro de combustible se vincula con AT-F1-01 en la [matriz](06_matriz_trazabilidad.md), y el recorrido por navegador tiene una [captura](../evidence/capturas/trabajador-360.png).

## Artefactos
- Backlog/MVP: `docs/04_alcance_mvp_y_actores.md`, `docs/05_requisitos.md`.
- Trazabilidad: `docs/06_matriz_trazabilidad.md`.
- Control: `control/work-order.json`.
- Evidencia técnica: `evidence/`, `tests/`, `validation/`.
- Versionado: GitHub `https://github.com/Avzix/AST---PI.git` (commits/tags).

## Plan por incrementos (S0–S5)
| Sprint | Objetivo | Entregable verificable |
|---|---|---|
| S0 | Línea base y alcance | Excel anonimizado, métricas de línea base, alcance F1–F6 y RF/RNF/AT |
| S1 | Base técnica | Repositorio, SQLite, autenticación, RBAC y carga desde CSV seudonimizado |
| S2 | F1/F2 combustible+viáticos | API+UI+tests+auditoría |
| S3 | F3/F4 compras+OT | API+UI+tests+reglas estado |
| S4 | F5/F6 mecánico+aprobación+dashboard | API+UI+exportación |
| S5 | Validación y cierre | 28 AT, p95, cobertura, capturas, versión de entrega y comparación de 15 pares de tiempos de llenado (analizada) |

## Hitos documentados

| Fecha de registro | Hito | Evidencia |
|---|---|---|
| 17 dic. 2026 | Inicio del repositorio | [Commit inicial `84e09c1`](https://github.com/Avzix/AST---PI/commit/84e09c1) |
| 18 dic. 2026 | Línea base y alcance versionados (S0) | [`5ed90a5`](https://github.com/Avzix/AST---PI/commit/5ed90a5) |
| 18 dic. 2026 | API, SQLite y semilla de demostración (S1) | [`9de3742`](https://github.com/Avzix/AST---PI/commit/9de3742) |
| 18 dic. 2026 | PWA Trabajador y Administración, F1–F6 (S2–S4) | [`2d3ec9a`](https://github.com/Avzix/AST---PI/commit/2d3ec9a) |
| 18 dic. 2026 | Validación técnica, guía docente y publicación (S5) | [Pruebas `d28c3f7`](https://github.com/Avzix/AST---PI/commit/d28c3f7), [guía `fa4b24e`](https://github.com/Avzix/AST---PI/commit/fa4b24e) y [tag `v1.0.0`](https://github.com/Avzix/AST---PI/tree/v1.0.0) (`82101fc`) |

La [carta Gantt del capítulo 3](../Entregable/Informe_PPC_AST_borrador%20version1.0.md#32-planificación) se inicia el 7 de diciembre de 2026. Del 7 al 13 no hay hitos documentados. El [cronometraje](08_ejecucion_mediciones.md#d-ficha-del-ensayo-realizado) se reportó para el 14 de diciembre, sin registrar la versión de la PWA utilizada. Los hitos técnicos del 17 y 18 corresponden al trabajo versionado. Del 21 al 27 se propone revisar el informe y comprobar el acceso al repositorio.

## Definición de Terminado (DoD)
- RF implementado con criterio de aceptación cumplido.
- Validaciones y reglas de negocio cubiertas por test.
- Evento crítico auditado.
- Sin error crítico abierto.
- Evidencia (captura/test/log) registrada.
- Commit en repo con mensaje trazable.

## Riesgos y mitigación
| Riesgo | Impacto | Prob. o estado | Mitigación |
|---|---|---|---|
| Alcance mayor a 1 persona | Alto | Alta | MVP F1-F6 congelado; fuera de alcance explícito |
| Falta de datos históricos OT/repuestos | Medio | Alta | Datos semilla + AT; declarar limitación |
| Métricas no medidas | Alto | Media | Fijar K/N/n desde día 1; scripts/plantillas |
| Dispositivos distintos y orden fijo | Alto | Observado | Limitar la interpretación del tiempo de llenado a las condiciones observadas |
| Retraso por decisiones admin | Medio | Media | Supuestos explícitos y confirmaciones pendientes |

## Bitácora de cambios
| Fecha | Cambio | Motivo | Impacto | Aprobación |
|---|---|---|---|---|
| 2026-12-17 | Creación plan base y medición baseline Excel | Inicio PPC | Define alcance/métricas | Avzix |
| 2026-12-18 | Implementación F1–F6 y validación local de las dos PWA; AT y VR separados | Cerrar el prototipo y verificar trazabilidad | Evidencia técnica en `validation/` y `evidence/capturas/` | Ejecución solicitada por Avzix |
| 2026-12-18 | Se acotó OE5 al registro de combustible | Hacer viable el cronometraje con el operador | Protocolo de 15 casos pareados e IC del 95 % para la diferencia media; la consulta de totales queda fuera | Cambio solicitado por Avzix |
| 2026-12-18 | Se incorporaron los tiempos reportados, su análisis pareado y las condiciones informadas | Cuantificar la diferencia de tiempo para el OE5 | [Registro crudo](../evidence/baseline_excel/cronometraje_excel_mvp.csv) y [ficha del ensayo del 14 de diciembre](08_ejecucion_mediciones.md#d-ficha-del-ensayo-realizado) | Se midió desde los campos vacíos hasta completar el último campo |
| 2026-12-18 | Publicación del MVP con el tag [`v1.0.0`](https://github.com/Avzix/AST---PI/tree/v1.0.0) | Fijar la versión reproducible para la revisión docente | Guía de pruebas verificada desde un clon limpio; tag consultado sin credenciales | Publicación solicitada por Avzix |
