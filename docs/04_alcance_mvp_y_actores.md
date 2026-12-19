# Alcance MVP y actores (congelado)

## Aplicaciones entregadas

- **Trabajador (`app-trabajador`):** choferes registran combustible y gastos; mecánicos consultan sus tareas y registran avances.
- **Administración (`app-admin`):** supervisores y administradores gestionan compras, órdenes de trabajo y asignaciones, revisan gastos y consultan reportes según su rol.

La API REST FastAPI y SQLite son infraestructura compartida de las dos aplicaciones. El MVP cubre los seis flujos F1–F6.

## Actores
| ID | Actor | Descripción | Responsabilidades principales |
|---|---|---|---|
| AC-CHO | Chofer | Conduce vehículo de la flota | Registrar combustible y viáticos/gastos, indicar una referencia de comprobante y ver el historial propio |
| AC-MEC | Mecánico | Ejecuta mantenimiento y reparación | Consultar sus tareas y las órdenes asociadas; registrar estado, avance y repuestos usados |
| AC-SUP | Supervisor | Controla la operación diaria | Crear órdenes, asignar tareas y cerrar órdenes con tareas resueltas; registrar compras, resolver gastos y consultar o exportar reportes (la creación de OT también está disponible para AC-ADM) |
| AC-ADM | Administrador | Supervisa operaciones y datos maestros | Crear órdenes, registrar compras, corregir precios, resolver gastos y consultar o exportar reportes. Crear y listar entradas de catálogo en la PWA; editar y eliminar por API |

*Nota:* un usuario puede tener un rol primario; permisos se definen por RBAC (RNF-01).

## MVP congelado (M=6 flujos)
| ID | Flujo | Actor(es) | Resultado verificable |
|---|---|---|---|
| F1 | Registrar carga de combustible | AC-CHO | Registro validado y auditable con vehículo, fecha, litros, total, odómetro y folio o referencia textual; precio por litro calculado |
| F2 | Registrar viático/gasto | AC-CHO | Gasto con tipo, monto, motivo, fecha y folio o referencia textual; estado inicial pendiente |
| F3 | Registrar compra/precio real repuesto | AC-ADM/AC-SUP | Compra con proveedor, repuesto, cantidad, precio real, fecha, documento ref; histórico por repuesto |
| F4 | Crear OT y asignar tareas | AC-SUP/AC-ADM (creación), AC-SUP (asignación) | OT con vehículo, descripción y prioridad; tarea asignada a un mecánico con objetivo diario |
| F5 | Mecánico actualiza tarea | AC-MEC | Cambio de estado (pendiente/en_curso/bloqueada/hecha), avance, observación, repuestos usados |
| F6 | Aprobar/rechazar y consultar reportes | AC-SUP/AC-ADM | Resolución del gasto (motivo obligatorio al rechazar); tablero y CSV con filtros de mes y vehículo para combustible, gastos y OT. Las compras figuran como total mensual global en el tablero |

## Fuera de alcance (declarado)
- GPS/telemetría en tiempo real.
- OCR automático de facturas.
- Carga de archivos de comprobantes; el MVP guarda referencias textuales.
- Integración bancaria/SII/ERP.
- Offline total/sincronización conflictiva compleja.
- App nativa iOS/Android y publicación en tiendas.
- Multiempresa/multisucursal.
- Nómina/liquidaciones.

## Supuesto de datos
- Línea base histórica disponible y medible: combustible/peajes/ingresos (Excel FEB-MAR 2026).
- Sin base histórica estructurada: OT mecánica, repuestos/precio real, viáticos detallados, objetivos diarios. Se implementan en MVP y se validan con datos semilla + AT.
