# Metodología y plan (borrador D4)

## Enfoque
Desarrollo iterativo-incremental liviano inspirado en Scrum (Sutherland & Schwaber, 2020), adaptado a PPC individual. Evidencia: backlog (este repo/docs), sprints con entregables, commits GitHub, bitácora y artefactos de validación.

## Artefactos
- Backlog/MVP: `docs/04_alcance_mvp_y_actores.md`, `docs/05_requisitos.md`.
- Trazabilidad: `docs/06_matriz_trazabilidad.md`.
- Control: `control/work-order.json`.
- Evidencia técnica: `evidence/`, `tests/`, `validation/`.
- Versionado: GitHub `https://github.com/Avzix/AST---PI.git` (commits/tags).

## Sprints propuestos (ajustar fechas reales)
| Sprint | Objetivo | Entregable verificable |
|---|---|---|
| S0 (día 1-2) | Línea base y alcance | Excel anonimizado, métricas baseline, MVP congelado, RF/RNF/AT |
| S1 | Base técnica | repo, BD, auth RBAC, importador Excel, CI local |
| S2 | F1/F2 combustible+viáticos | API+UI+tests+auditoría |
| S3 | F3/F4 compras+OT | API+UI+tests+reglas estado |
| S4 | F5/F6 mecánico+aprobación+dashboard | API+UI+exportación |
| S5 | Validación y cierre | 28 AT, métricas p95/cobertura/K30, capturas, informe final |

## Definición de Terminado (DoD)
- RF implementado con criterio de aceptación cumplido.
- Validaciones y reglas de negocio cubiertas por test.
- Evento crítico auditado.
- Sin error crítico abierto.
- Evidencia (captura/test/log) registrada.
- Commit en repo con mensaje trazable.

## Riesgos y mitigación
| Riesgo | Impacto | Prob. | Mitigación |
|---|---|---|---|
| Alcance mayor a 1 persona | Alto | Alta | MVP F1-F6 congelado; fuera de alcance explícito |
| Falta de datos históricos OT/repuestos | Medio | Alta | Datos semilla + AT; declarar limitación |
| Métricas no medidas | Alto | Media | Fijar K/N/n desde día 1; scripts/plantillas |
| Sin acceso real a usuarios | Medio | Media | Revisión con responsable AST y datos anonimizados |
| Retraso por decisiones admin | Medio | Media | Supuestos explícitos y confirmaciones pendientes |

## Bitácora de cambios (llenar durante ejecución)
| Fecha | Cambio | Motivo | Impacto | Aprobación |
|---|---|---|---|---|
| 2026-12-17 | Creación plan base y medición baseline Excel | Inicio PPC | Define alcance/métricas | Avzix |
| 2026-12-18 | Implementación F1–F6 y validación local de las dos PWA; AT y VR separados | Cerrar el prototipo y verificar trazabilidad | Evidencia en `validation/` y `evidence/capturas/`; cronometraje K=30 y publicación pendientes | Ejecución solicitada por Avzix |
