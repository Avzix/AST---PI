# Matriz de trazabilidad (plantilla D6.2/D8)

## Objetivo -> evidencia
| Objetivo | Entregable/Evidencia | Medición/Prueba | Estado |
|---|---|---|---|
| OE1 Especificar RF/RNF trazados | `docs/05_requisitos.md`, esta matriz, work-order | 18 RF + 8 RNF + 28 AT + 7 VR | Documentado; validación con AST pendiente |
| OE2 Implementar API+2 PWA+BD (6 flujos) | `backend/`, `ui/`, `evidence/capturas/` | F1–F6 ejecutados en navegador | Verificado localmente |
| OE3 Controles RBAC/auditoría/reglas | `validation/pytest.xml`, `validation/technical.json` | AT-SEG/AT-NEG, VR-01, VR-06, VR-07 | Verificado en los casos ensayados |
| OE4 Validar con pruebas y métricas | `validation/` | cobertura ≥70%, p95 <2s, 0 de 12 accesos no autorizados | Verificado localmente; falta commit/tag accesible |
| OE5 Comparar Excel vs sistema | `evidence/baseline_excel/*`, `evidence/comparacion/*` | K=30, media/p50/p95, % reducción | Parcial (base Excel medida; comparación pendiente) |

## RF -> AT (borrador)
| RF | AT | Tipo | Resultado esperado |
|---|---|---|---|
| RF-01 | AT-F1-01 | Funcional | Carga combustible guardada con campos obligatorios |
| RF-02 | AT-F1-02 | Validación | Rechaza inconsistencia $/L > 1% |
| RF-03 | AT-F1-03 | Funcional | Lista/totaliza por vehículo/mes |
| RF-04 | AT-F2-01 | Funcional | Gasto queda pendiente con datos completos |
| RF-05 | AT-F2-02 | Funcional | Comprobante/ref visible en detalle |
| RF-06 | AT-F2-03 | Funcional | Chofer ve estado/motivo |
| RF-07 | AT-F3-01 | Funcional | CRUD repuesto/proveedor |
| RF-08 | AT-F3-02 | Funcional | Compra calcula total y guarda precio real |
| RF-09 | AT-F3-03 | Funcional | Histórico precio min/max/promedio |
| RF-10 | AT-F4-01 | Funcional | OT creada estado abierta |
| RF-11 | AT-F4-02 | Funcional | Tarea/objetivo asignado a mecánico |
| RF-12 | AT-F4-03 | Funcional/RBAC | Mecánico ve solo sus tareas |
| RF-13 | AT-F5-01 | Funcional | Cambio estado tarea registra usuario/fecha |
| RF-14 | AT-F5-02 | Funcional | Avance y repuestos usados guardados |
| RF-15 | AT-F5-03 | Regla | OT no cierra con tareas pendientes |
| RF-16 | AT-F6-01 | Funcional | Aprobar/rechazar con motivo |
| RF-17 | AT-F6-02 | Funcional | Dashboard totales por mes/equipo |
| RF-18 | AT-F6-03 | Funcional | Exportación CSV correcta |

## RNF/Seguridad -> AT
| RNF | AT | Métrica | Estado |
|---|---|---|---|
| RNF-01 | AT-SEG-01..04 | 0 accesos no autorizados / 12 intentos | Verificado en `validation/pytest.xml` |
| RNF-02 | VR-01 | 100% eventos críticos auditados | 104/104 en `validation/technical.json` |
| RNF-03 | AT-NEG-01..06 | Validaciones inválidas rechazadas | 6/6 casos negativos y verificación de reversión |
| RNF-04 | VR-02 | p95 < 2,0 s, 5 ops, 500 registros iniciales, 30 repeticiones | Cumple localmente; tiempos crudos en `validation/technical.json` |
| RNF-05 | VR-03 | restore < 10 min, 0 pérdida | Cumple en `validation/technical.json` |
| RNF-06 | VR-04 | 6 flujos completables en 360x800 y 1366x768 | 6/6 en ambos tamaños, `validation/browser.json` |
| RNF-07 | VR-06 y VR-07 | Precio protegido; estados inválidos bloqueados | Cumple en los casos ensayados, `validation/technical.json` |
| RNF-08 | VR-05 | instalación/ejecución por README en entorno limpio y referencia de entrega | Parcial: ejecución local documentada; falta commit/tag |
