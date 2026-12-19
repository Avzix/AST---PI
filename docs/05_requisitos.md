# Requisitos del MVP

## Requisitos funcionales (18)
| ID | Flujo | Requisito | Criterio de aceptación (verificable) | Actor |
|---|---|---|---|---|
| RF-01 | F1 | Registrar carga de combustible | Guarda vehículo, fecha, litros>0, total>0, odómetro y folio o referencia textual. Calcula el precio por litro y rechaza cargas con campos obligatorios faltantes | AC-CHO |
| RF-02 | F1 | Calcular y validar precio por litro | La API calcula `total / litros`. Si recibe un precio declarado opcional, rechaza la carga cuando su diferencia relativa supera el 1 %. El formulario no solicita ese precio | AC-CHO |
| RF-03 | F1 | Listar y filtrar cargas | Trabajador lista y totaliza las cargas propias del chofer, con filtros opcionales de vehículo y mes. La API permite a AC-SUP y AC-ADM consultar el conjunto de cargas | AC-CHO/SUP/ADM |
| RF-04 | F2 | Registrar viático o gasto | Guarda tipo, monto mayor que cero, fecha, motivo y referencia textual obligatoria; el vehículo es opcional. El gasto queda pendiente | AC-CHO |
| RF-05 | F2 | Registrar referencia de comprobante | El chofer ingresa un folio o una referencia textual, visible en el historial del chofer y en el listado de Administración. No se cargan archivos | AC-CHO/SUP/ADM |
| RF-06 | F2 | Ver estado de gasto | Chofer ve sus gastos con estado pendiente/aprobado/rechazado y motivo rechazo | AC-CHO |
| RF-07 | F3 | Gestionar catálogos de repuestos y proveedores | Administración permite a AC-ADM crear y listar repuestos y proveedores con nombres únicos. La API permite además editar y eliminar registros con el mismo rol | AC-ADM |
| RF-08 | F3 | Registrar compra con precio real | Compra registra proveedor, fecha, ítems (repuesto, cantidad, precio unitario real); total calculado | AC-ADM/SUP |
| RF-09 | F3 | Consultar histórico de precio real | Vista por repuesto muestra últimas compras, min/max/promedio | AC-SUP/ADM |
| RF-10 | F4 | Crear OT | Crea OT con vehículo, descripción, prioridad, fecha, estado inicial "abierta" | AC-SUP/ADM |
| RF-11 | F4 | Asignar tareas/objetivo diario | OT permite tareas con responsable, fecha objetivo y estado inicial "pendiente" | AC-SUP |
| RF-12 | F4 | Consultar órdenes y tareas | Trabajador muestra al mecánico solo sus tareas. Administración muestra las órdenes y permite filtrar las tareas por estado y fecha | AC-MEC/SUP/ADM |
| RF-13 | F5 | Cambiar estado de tarea | Mecánico cambia pendiente/en_curso/bloqueada/hecha; sistema registra timestamp y usuario | AC-MEC |
| RF-14 | F5 | Registrar avance y repuestos usados | Tarea acepta comentario de avance y repuestos usados (cantidad) | AC-MEC |
| RF-15 | F5 | Cerrar OT | Una OT en curso se cierra si tiene al menos una tarea y todas están resueltas; se registra la fecha de cierre. Solo AC-SUP puede cerrar la OT; AC-ADM puede crearla y consultarla. La API admite tareas hechas o canceladas para esta comprobación, aunque el MVP no ofrece una acción de cancelación. | AC-SUP |
| RF-16 | F6 | Aprobar o rechazar gasto | AC-SUP o AC-ADM resuelve un gasto pendiente. El rechazo exige un motivo y un gasto resuelto no admite una segunda decisión | AC-SUP/ADM |
| RF-17 | F6 | Resumen mensual | Totaliza combustible y gastos de cualquier estado, y cuenta las OT por su estado actual. Selecciona registros por el mes de su fecha y, opcionalmente, por vehículo. El total de compras es global para ese mes y no depende del filtro de vehículo | AC-SUP/ADM |
| RF-18 | F6 | Exportar reporte | Exporta únicamente combustible, gastos y OT del mes seleccionado y, si se indica, del vehículo elegido. La columna `type` identifica cada fila | AC-SUP/ADM |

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
| RNF-08 | Portabilidad/Mantenibilidad | Reproducibilidad | Instalación desde README en entorno limpio ejecuta sistema y tests con 1 comando por paso; commit/tag público | VR-05 (clon limpio y acceso Git sin credenciales) |

## Reglas de negocio (parametrizar en D5.3)
- Cálculo $/L = total_clp / litros; tolerancia validación 1%.
- Estados gasto: `pendiente -> aprobado|rechazado` (rechazo requiere motivo).
- Estados tarea: `pendiente -> en_curso -> hecha|bloqueada` (bloqueada puede volver a en_curso).
- Estados OT: `abierta -> en_curso -> cerrada`. La cancelación de OT no está disponible.
- Precio real compra: editable solo por AC-ADM con evento de auditoría.
- Campos obligatorios para una carga nueva: vehículo, fecha, litros, total, odómetro y folio o referencia textual.
