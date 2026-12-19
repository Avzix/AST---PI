# Diseño implementado

El informe integra las figuras de [arquitectura](../evidence/figuras/arquitectura.svg), [datos](../evidence/figuras/datos.svg), [gastos](../evidence/figuras/gastos.svg) y [taller](../evidence/figuras/taller.svg). Para regenerarlas junto con el gráfico del OE5, ejecute `python3 scripts/render_figures.py` desde la raíz con Graphviz (`dot`) disponible.

```mermaid
flowchart LR
  C[Chofer / Mecánico] --> T[PWA Trabajador]
  S[Supervisor / Administrador] --> A[PWA Administración]
  T -->|HTTPS y JWT en despliegue| API[FastAPI: validación y permisos]
  A -->|HTTPS y JWT en despliegue| API
  CSV[Extracto DIESEL seudonimizado] --> SD[Semilla e importación]
  SD --> BD[(SQLite)]
  API -->|Operación y auditoría en transacción| BD
```

```mermaid
erDiagram
  VEHICLES ||--o{ FUEL : recibe
  VEHICLES o|--o{ EXPENSES : referencia
  VEHICLES ||--o{ ORDERS : requiere
  USERS o|--o{ FUEL : registra
  USERS ||--o{ EXPENSES : registra
  USERS ||--o{ TASKS : ejecuta
  USERS ||--o{ AUDIT : origina
  SUPPLIERS ||--o{ PURCHASES : provee
  PURCHASES ||--|{ ITEMS : contiene
  PARTS ||--o{ ITEMS : se_compra
  ORDERS ||--o{ TASKS : agrupa
  TASKS ||--o{ USAGE : consume
  PARTS ||--o{ USAGE : se_usa
```

| Concepto | Implementación y decisión |
|---|---|
| Usuario y rol | `users.role` restringido a CHO/MEC/SUP/ADM, consultado por el servidor en cada petición protegida. Las cuentas de la demo se provisionan con la semilla. |
| Comprobante | `fuel.reference` y `expenses.reference` guardan referencias de texto para evitar almacenar documentos en el prototipo. |
| Aprobación | `expenses.status` y `expenses.decision` preservan el estado y el motivo; la auditoría conserva quién lo cambió y cuándo. Solo AC-SUP/AC-ADM pueden resolver gastos. |
| Objetivo diario | `tasks.goal` y `tasks.day` asocian el objetivo directamente con la tarea y su responsable. |
| Precio real | `items.price` registra el precio unitario de la compra; modificarlo exige rol ADM y deja antes/después. No se atribuye el costo de compra a vehículos. |
| Repuestos usados | `usage` registra cantidad por par tarea/repuesto. |

**Transiciones ejecutables:** gasto `pendiente → aprobado | rechazado` (rechazo con motivo); tarea `pendiente → en_curso → hecha | bloqueada` (una tarea bloqueada puede volver a `en_curso`, que permite actualizar avance); OT `abierta → en_curso → cerrada` (cierre solo por AC-SUP, con al menos una tarea y todas resueltas; la API admite `hecha` o `cancelada` al validar, pero la UI no expone cancelación). AC-SUP/ADM pueden crear OT y consultar tareas; AC-SUP asigna tareas.
