# Matriz de trazabilidad

## Objetivo -> evidencia
| Objetivo | Entregable/Evidencia | Medición/Prueba | Estado |
|---|---|---|---|
| OE1 Especificar RF/RNF trazados | [Requisitos](05_requisitos.md) y esta matriz (anexo D) | 18 RF y 8 RNF con criterios de aceptación y trazabilidad a las pruebas | Cumplido en la especificación. La revisión con personal de AST no está confirmada. |
| OE2 Implementar API+2 PWA+BD (6 flujos) | `backend/`, `ui/`, `evidence/capturas/` | F1–F6 ejecutados en navegador | Verificado localmente |
| OE3 Controles RBAC/auditoría/reglas | `validation/pytest.xml`, `validation/technical.json` | AT-SEG/AT-NEG, VR-01, VR-06, VR-07 | Verificado en los casos ensayados |
| OE4 Validar con pruebas y métricas | `validation/` | cobertura ≥70%, p95 <2s, 0 de 12 accesos no autorizados | Verificado; acceso Git a `v1.0.0` comprobado sin credenciales |
| OE5 Comparar el tiempo de llenado de campos de combustible en Excel y en la PWA | [Ficha del ensayo](08_ejecucion_mediciones.md#d-ficha-del-ensayo-realizado) y [tiempos crudos](../evidence/baseline_excel/cronometraje_excel_mvp.csv) | 15 pares; diferencia media de 50,27 s (IC del 95 %: 48,72 a 51,81 s) | Analizado con limitaciones: dispositivos distintos, orden fijo y guardado fuera del cronometraje |

## Requisitos funcionales y evidencia
| RF | AT | Tipo | Resultado esperado |
|---|---|---|---|
| RF-01 | AT-F1-01 | Funcional | Carga combustible guardada con campos obligatorios |
| RF-02 | AT-F1-02 | API | Devuelve el precio calculado cuando la discrepancia está dentro de la tolerancia y rechaza un precio declarado cuya discrepancia supera el 1 % |
| RF-03 | AT-F1-03 | Funcional | Lista/totaliza por vehículo/mes |
| RF-04 | AT-F2-01 | Funcional | Gasto queda pendiente con datos completos |
| RF-05 | AT-F2-02 y VR-04 | API y navegador | La API devuelve la referencia textual; VR-04 comprueba que figura en las tablas de Trabajador y Administración |
| RF-06 | AT-F2-03 | Funcional | Chofer ve estado/motivo |
| RF-07 | AT-F3-01 | API | Verifica alta, consulta, nombre único, edición y eliminación. Administración ofrece el alta y la consulta; esta prueba no verifica la interfaz de catálogos |
| RF-08 | AT-F3-02 | Funcional | Compra calcula total y guarda precio real |
| RF-09 | AT-F3-03 | Funcional | Histórico precio min/max/promedio |
| RF-10 | AT-F4-01 | Funcional | OT creada estado abierta |
| RF-11 | AT-F4-02 | Funcional | Tarea/objetivo asignado a mecánico |
| RF-12 | AT-F4-03 y VR-04 | API y navegador | AT-F4-03 verifica que el mecánico ve solo sus tareas; VR-04 verifica la consulta de la tarea asignada en Administración con filtro por fecha |
| RF-13 | AT-F5-01 | Funcional | Cambio estado tarea registra usuario/fecha |
| RF-14 | AT-F5-02 | Funcional | Avance y repuestos usados guardados |
| RF-15 | AT-F5-03 | Regla | OT no cierra con tareas pendientes; cierre reservado a AC-SUP |
| RF-16 | AT-F6-01 y AT-NEG-05 | API | El supervisor aprueba un gasto pendiente; el rechazo exige motivo y una segunda decisión se rechaza |
| RF-17 | AT-F6-02 y VR-04 | API y navegador | AT-F6-02 verifica totales mensuales y comprueba que `purchases_global` no cambia al filtrar por vehículo; VR-04 verifica el filtro de vehículo en interfaz |
| RF-18 | AT-F6-03 y VR-04 | API y navegador | AT-F6-03 comprueba que las filas respetan mes y vehículo y que aparece el gasto creado; VR-04 verifica la descarga |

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
| RNF-08 | VR-05 | instalación/ejecución por README en entorno limpio y referencia de entrega | Verificado desde un clon limpio de `v1.0.0` (`82101fc`); tag consultado sin credenciales |
