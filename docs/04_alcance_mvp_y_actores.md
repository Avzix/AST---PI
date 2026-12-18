# Alcance MVP y actores (congelado)

## Actores
| ID | Actor | Descripción | Responsabilidades principales |
|---|---|---|---|
| AC-CHO | Chofer | Conduce vehículo de la flota | Registrar carga combustible y viático/gasto; adjuntar comprobante; ver historial propio |
| AC-MEC | Mecánico | Ejecuta mantenimiento/reparación | Ver OT/tareas asignadas; actualizar estado/avance; registrar repuestos usados |
| AC-SUP | Supervisor | Controla operación diaria | Crear/asignar OT/tareas/objetivos; aprobar/rechazar gastos; ver dashboard |
| AC-ADM | Administrador | Administra sistema y maestros | Gestionar usuarios/roles/vehículos/proveedores; configurar reglas; exportar/auditar |

*Nota:* un usuario puede tener un rol primario; permisos se definen por RBAC (RNF-01).

## MVP congelado (M=6 flujos)
| ID | Flujo | Actor(es) | Resultado verificable |
|---|---|---|---|
| F1 | Registrar carga de combustible | AC-CHO, AC-SUP | Registro con vehículo, fecha, litros, $/L, total, odómetro, comprobante/ref; validado y auditable |
| F2 | Registrar viático/gasto | AC-CHO, AC-SUP | Gasto con tipo, monto, motivo, fecha, comprobante/ref; estado pendiente/aprobado/rechazado |
| F3 | Registrar compra/precio real repuesto | AC-ADM/AC-SUP | Compra con proveedor, repuesto, cantidad, precio real, fecha, documento ref; histórico por repuesto |
| F4 | Crear/asignar OT + tarea + objetivo diario | AC-SUP/AC-ADM | OT con vehículo/motivo/prioridad; tareas asignadas; objetivo diario por mecánico |
| F5 | Mecánico actualiza tarea | AC-MEC | Cambio de estado (pendiente/en_curso/bloqueada/hecha), avance, observación, repuestos usados |
| F6 | Aprobar/rechazar y ver dashboard | AC-SUP/AC-ADM | Aprobación/rechazo con motivo; dashboard mensual por vehículo/equipo y exportación CSV |

## Fuera de alcance (declarado)
- GPS/telemetría en tiempo real.
- OCR automático de facturas.
- Integración bancaria/SII/ERP.
- Offline total/sincronización conflictiva compleja.
- App nativa iOS/Android y publicación en tiendas.
- Multiempresa/multisucursal.
- Nómina/liquidaciones.

## Supuesto de datos
- Línea base histórica disponible y medible: combustible/peajes/ingresos (Excel FEB-MAR 2026).
- Sin base histórica estructurada: OT mecánica, repuestos/precio real, viáticos detallados, objetivos diarios. Se implementan en MVP y se validan con datos semilla + AT.
