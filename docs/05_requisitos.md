# Requisitos (borrador D5.1) — IDs congelados

## Requisitos funcionales (18)
| ID | Flujo | Requisito | Criterio de aceptación (verificable) | Actor |
|---|---|---|---|---|
| RF-01 | F1 | Registrar carga de combustible | Formulario guarda vehículo, fecha, litros>0, total>0, $/L, odómetro, proveedor/folio; rechaza campos obligatorios faltantes | AC-CHO |
| RF-02 | F1 | Calcular/validar precio por litro | Sistema calcula total/litros o valida diferencia <=1%; muestra error si inconsistente | AC-CHO |
| RF-03 | F1 | Listar/filtrar cargas | Lista por vehículo/mes muestra registros y totaliza litros/$ | AC-CHO/SUP |
| RF-04 | F2 | Registrar viático/gasto | Guarda tipo, monto>0, fecha, motivo, vehículo opcional, comprobante/ref; estado inicial "pendiente" | AC-CHO |
| RF-05 | F2 | Adjuntar referencia de comprobante | Permite subir/registrar ref (imagen/pdf/ref) y verla en detalle | AC-CHO/SUP |
| RF-06 | F2 | Ver estado de gasto | Chofer ve sus gastos con estado pendiente/aprobado/rechazado y motivo rechazo | AC-CHO |
| RF-07 | F3 | Registrar repuesto/proveedor | CRUD básico de repuesto y proveedor con nombre único | AC-ADM |
| RF-08 | F3 | Registrar compra con precio real | Compra registra proveedor, fecha, ítems (repuesto, cantidad, precio unitario real); total calculado | AC-ADM/SUP |
| RF-09 | F3 | Consultar histórico de precio real | Vista por repuesto muestra últimas compras, min/max/promedio | AC-SUP/ADM |
| RF-10 | F4 | Crear OT | Crea OT con vehículo, descripción, prioridad, fecha, estado inicial "abierta" | AC-SUP/ADM |
| RF-11 | F4 | Asignar tareas/objetivo diario | OT permite tareas con responsable, fecha objetivo y estado inicial "pendiente" | AC-SUP |
| RF-12 | F4 | Listar OTs/tareas por responsable | Mecánico ve solo sus tareas; supervisor ve todas con filtro estado/fecha | AC-MEC/SUP |
| RF-13 | F5 | Cambiar estado de tarea | Mecánico cambia pendiente/en_curso/bloqueada/hecha; sistema registra timestamp y usuario | AC-MEC |
| RF-14 | F5 | Registrar avance y repuestos usados | Tarea acepta comentario de avance y repuestos usados (cantidad) | AC-MEC |
| RF-15 | F5 | Cerrar OT | OT pasa a "cerrada" solo si todas las tareas están hechas/canceladas; queda fecha cierre | AC-SUP |
| RF-16 | F6 | Aprobar/rechazar gasto | Supervisor aprueba/rechaza gasto pendiente con comentario obligatorio al rechazar; cambia estado | AC-SUP/ADM |
| RF-17 | F6 | Dashboard mensual | Muestra totales por vehículo/mes: combustible, viáticos, compras, OT abiertas/cerradas | AC-SUP/ADM |
| RF-18 | F6 | Exportar reporte | Exporta CSV de combustible/gastos/OT del período filtrado | AC-SUP/ADM |

## Requisitos no funcionales (8) — TODOS deben medirse (T6)
| ID | Categoría (ISO 25010) | Requisito | Métrica/criterio | Método de verificación |
|---|---|---|---|---|
| RNF-01 | Seguridad | Control de acceso por rol (RBAC) | 0 accesos no autorizados en 12 pruebas (AC-CHO/MEC/SUP/ADM) | AT-SEG-01..04 / pytest |
| RNF-02 | Trazabilidad/Seguridad | Auditoría de eventos críticos | 100% eventos críticos (login, alta/edición, aprobación/rechazo, cambio estado) generan registro con usuario/fecha/antes-después | VR-01 / consulta log |
| RNF-03 | Adecuación/Fiabilidad | Validación de datos de entrada | 100% campos obligatorios/reglas (monto>0, litros>0, fechas válidas, estado permitido) rechazados si inválidos; 0 registros inválidos en pruebas | AT-NEG-* / pytest |
| RNF-04 | Rendimiento | Tiempo de respuesta operaciones clave | p95 < 2,0 s en 5 operaciones (login, listar cargas, registrar gasto, aprobar, dashboard) con 500 registros iniciales, 30 repeticiones | VR-02 / TestClient local |
| RNF-05 | Fiabilidad/Disponibilidad | Recuperación de datos local | Respaldo/restore de BD permite recuperar registros de prueba en < 10 min; 0 pérdida en prueba | VR-03 |
| RNF-06 | Usabilidad/Interacción | Uso móvil y escritorio | 6 flujos MVP completables en viewport móvil (360x800) y escritorio (1366x768) sin bloqueo; checklist 100% | VR-04 |
| RNF-07 | Integridad/Trazabilidad | Precio real y estados no adulterables | Precio real de compra no editable sin permiso AC-ADM; cambios de estado válidos según máquina de estados (100% pruebas) | VR-06 y VR-07 |
| RNF-08 | Portabilidad/Mantenibilidad | Reproducibilidad | Instalación desde README en entorno limpio ejecuta sistema y tests con 1 comando por paso; commit/tag público | VR-05 (ejecución local; publicación pendiente) |

## Reglas de negocio (parametrizar en D5.3)
- Cálculo $/L = total_clp / litros; tolerancia validación 1%.
- Estados gasto: `pendiente -> aprobado|rechazado` (rechazo requiere motivo).
- Estados tarea: `pendiente -> en_curso -> hecha|bloqueada` (bloqueada puede volver a en_curso).
- Estados OT: `abierta -> en_curso -> cerrada|cancelada`.
- Precio real compra: editable solo por AC-ADM con evento de auditoría.
- Campos mínimos DIESEL: vehículo, fecha, litros, total, proveedor/folio o comprobante.
