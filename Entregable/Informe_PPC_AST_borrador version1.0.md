# Informe borrador (v0.1) — PPC AST Transportes

> Borrador generado con secciones de mayor puntaje rubricario desarrolladas primero (D5=28 pts, D6=26 pts; soporte D2/D3/D4/D8).  
> Prototipo validado localmente. Pendientes: cronometraje K=30, acceso de la comisión a la versión de entrega, acta de AST y cierre administrativo.

---

## Portada (plantilla UFRO A4 — completar)
- Universidad de La Frontera, Facultad de Ingeniería y Ciencias, Departamento de Ingeniería Informática.
- Título tentativo: “Sistema PWA para control de gastos operativos y gestión de taller en AST Transportes”.
- Modalidad: Práctica Profesional Controlada (PPC). Título a optar: Ingeniero Civil Informático. **[PENDIENTE confirmar]**
- Profesor guía / co-guía / comisión: **[PENDIENTE administrativo]**.
- Estudiante: **[PENDIENTE nombre completo]**. Año: 2026.

---

## Resumen (D1)

AST Transportes gestiona gastos operativos de su flota y taller (combustible, peajes/viáticos, compras de repuestos y coordinación de trabajos mecánicos) mediante planillas Excel. Esto limita a administradores y supervisores (AC-ADM/AC-SUP) para ingresar, controlar y analizar información por vehículo, chofer (AC-CHO) y mecánico (AC-MEC), generando conciliaciones manuales, campos incompletos y baja trazabilidad. La línea base de febrero–marzo 2026 (Registro operativo interno AST Transportes, “OP AST FEBRERO 2026.xlsx” y “OP AST MARZO 2026.xlsx”, versión de trabajo; entrega con copia anonimizada, Anexo B2) contabiliza 37 cargas de combustible (15 en febrero + 22 en marzo), 13.553,78 L y $13.544.108 CLP en DIESEL; además evidencia 100% de RUT proveedor vacío en DIESEL (37/37), ausencia de campos de comprobante/odómetro/chofer y diferencias de conciliación ΣDIESEL.TOTAL vs CONS.DIESEL REAL (febrero: Δ +$1.237.397, +34,62% sobre CONS; marzo: Δ +$1.178.616, +15,60%).

Se construyó como aporte un prototipo interno compuesto por dos aplicaciones web progresivas (PWA) por rol (Trabajador: chofer/mecánico; Administración: supervisor/admin) y una API REST con base de datos relacional, para registrar, aprobar y reportar operaciones con control de acceso por rol (RBAC) y auditoría. El MVP congelado cubre 6 flujos: F1 carga combustible, F2 viático/gasto, F3 compra/precio real repuesto, F4 OT/tarea/objetivo diario, F5 actualización de tarea por mecánico y F6 aprobación/rechazo con dashboard.

**Resultados (condición):** aprobaron 28/28 AT sobre 160 registros operativos iniciales (37 cargas seudonimizadas y 123 filas sintéticas). La cobertura de líneas del backend fue 91,77%; se denegaron 12/12 intentos sin permiso y quedaron registrados 104/104 eventos de auditoría esperados. El mayor p95 local fue 220,84 ms (5 operaciones, 30 repeticiones por operación y 500 registros iniciales). Los seis flujos se completaron en Chrome a 360×800 y 1366×768. La comparación K=30 con Excel sigue pendiente; no se afirma mejora operativa.

---

## Capítulo 1. Introducción (D2)

### 1.1 Descripción del problema y contexto
AST Transportes es una empresa de transporte/carga que registra su operación en planillas Excel mensuales por vehículo y consolidado. El proceso actual concentra el control de combustible, peajes/TAG, pagos y costos en hojas separadas (`INTER`, `MB ACTROS`, `MB NARANJO`, `CONS`, `DIESEL`, `TARIFAS`), sin aplicación con roles, validaciones centralizadas ni auditoría.

**Evidencia de magnitud (fuente: OP AST FEB-MAR 2026, versión de trabajo; tabla de extracción en `evidence/baseline_excel/resumen_metricas.csv`, generada por `scripts/measure_excel_baseline.py`):**

| Indicador | Feb 2026 | Mar 2026 | Total/Observación |
|---|---:|---:|---|
| Cargas DIESEL (registros) | 15 | 22 | 37 |
| Litros DIESEL | 5.261,78 | 8.291,00 | 13.553,78 L |
| Total DIESEL (Σ TOTAL) | $4.811.411 | $8.732.697 | $13.544.108 CLP |
| Costo/L promedio | $914,41 | $1.053,27 | calculado |
| RUT proveedor vacío (DIESEL) | 15/15 (100%) | 22/22 (100%) | campo incompleto |
| Folios duplicados (DIESEL) | 0 | 0 | sin duplicados en muestra |
| CONS ingreso total | $14.563.370 | $19.785.360 | consolidado |
| CONS diesel real | $3.574.014 | $7.554.081 | consolidado |
| Δ ΣDIESEL.TOTAL - CONS.DIESEL REAL | +$1.237.397 (+34,62%) | +$1.178.616 (+15,60%) | discrepancia a conciliar |

**Actores afectados:** AC-ADM/AC-SUP (no disponen de vista consolidada, control por rol ni trazabilidad), AC-CHO (registra combustible/viáticos sin flujo validado), AC-MEC (no registra OT/objetivos diarios en sistema; proceso no estructurado en Excel).  
**Restricción:** no existen hojas para OT mecánica, repuestos/precio real, viáticos detallados ni objetivos diarios; estos controles se incorporan en el MVP y se validan con datos semilla/AT.

**Costo de no resolver (impacto):** conciliación manual entre hojas, riesgo de errores de digitación/campos faltantes (RUT 100% ausente), dificultad para atribuir costos por equipo/período, ausencia de trazabilidad de aprobaciones y estados de trabajo de taller. **[PENDIENTE]** cuantificar horas/mes de conciliación y costo de retrabajo con entrevista responsable AST (acta fechada).

### 1.2 Justificación y pertinencia
La operación depende de evidencia mensual (combustible/peajes/ingresos) que ya muestra señales de baja calidad y conciliación manual. Un sistema con validación, RBAC y auditoría reduce captura incompleta y facilita control por vehículo/período. La literatura de gestión de flotas reporta que planillas Excel son comunes en flotas pequeñas pero presentan limitaciones de escalabilidad, errores y trazabilidad (Tavares, 2020; MnDOT/LTAP, 2018). La justificación se acota al alcance MVP y se validará con K=30 operaciones y AT.

### 1.3 Objetivo general
Implementar y validar un prototipo de sistema basado en dos aplicaciones web progresivas (PWA) y una API REST para el control de gastos operativos y gestión de tareas de taller de AST Transportes, verificando su funcionamiento mediante pruebas funcionales y métricas operativas sobre datos anonimizados.

### 1.4 Objetivos específicos
- **OE1:** Especificar 18 RF y 8 RNF con criterio de aceptación e identificador, trazados a 6 flujos MVP y 4 actores (AC-CHO/AC-MEC/AC-SUP/AC-ADM), documentados en matriz de trazabilidad.
- **OE2:** Implementar la API REST y las 2 PWA por rol que cubran los 6 flujos MVP (F1–F6), con persistencia en base de datos y carga/importación del dataset de 160 registros.
- **OE3:** Implementar controles de RBAC, auditoría y reglas de negocio (cálculo $/L, estados gasto/OT, bloqueo de edición de precio real) verificables por prueba.
- **OE4:** Ejecutar 28 pruebas de aceptación y medir RNF (cobertura ≥70%, p95 < 2,0 s en 5 operaciones/30 repeticiones, 0 accesos no autorizados en 12 pruebas), registrando evidencia.
- **OE5:** Comparar el proceso base en Excel vs sistema en K=30 operaciones cronometradas, reportando media, p50/p95 y porcentaje de reducción/errores.

---

## Capítulo 2. Antecedentes generales (D3 — borrador)

### 2.1 Contexto de gestión de flotas y control operativo
La gestión de flotas pequeñas suele iniciar con planillas por su bajo costo, pero enfrenta problemas de actualización manual, duplicidad, falta de control de acceso y dificultad para consolidar costos de combustible/mantención (Tavares, 2020; MnDOT/LTAP, 2018). En AST, la evidencia de Feb-Mar 2026 muestra control de combustible y consolidado en Excel, con campos incompletos y discrepancias de conciliación, lo que motiva un sistema con validaciones y trazabilidad.

### 2.2 Fundamentos técnicos
- **PWA:** aplicación web instalable y responsive que puede operar con capacidades de caché/service worker según soporte del navegador; adecuada para uso móvil/PC con un solo codebase (W3C, 2022; MDN; web.dev). Limitación: no equivale a acceso nativo completo (offline total, background GPS, Bluetooth/NFC) (MDN/web.dev).
- **RBAC:** modelo de control de acceso basado en roles que restringe operaciones según permisos asignados a roles (Sandhu et al., 1996; NIST).
- **Calidad de software:** ISO/IEC 25010:2023 define características de calidad (adecuación funcional, eficiencia de desempeño, seguridad, fiabilidad, mantenibilidad, etc.) usadas para formular RNF medibles.
- **Seguridad web:** OWASP ASVS/Top 10 orientan controles de autenticación, autorización, validación y registro de eventos.

### 2.3 Comparación de alternativas (no autocalifica propuesta)

| Criterio | Excel actual (base) | ERP/Flota comercial | App nativa a medida | Propuesta (PWA+API+BD) |
|---|---|---|---|---|
| Costo inicial | Bajo (existente) | Medio/alto, licencia/suscripción (Tavares, 2020) | Alto, 2 plataformas | Bajo/medio (desarrollo PPC) |
| Ajuste a F1-F6 AST | Medio, manual | Variable, parametrización | Alto | **Meta:** alto, diseño específico (a validar) |
| RBAC por rol | Bajo (archivo compartido) | Alto (según producto) | Alto | **Meta:** RBAC AC-CHO/MEC/SUP/ADM (AT-SEG) |
| Trazabilidad/auditoría | Baja | Media/alta | Alta | **Meta:** 100% eventos críticos auditados (VR-01) |
| Uso móvil en terreno | Bajo | Medio/alto | Alto | **Meta:** PWA responsive instalable (VR-04 verifica flujos en navegador) |
| Tiempo implementación PPC 1 persona | N/A | Depende adquisición | Alto | **Meta:** viable con MVP congelado |
| Offline total/hardware | No | Depende | Sí | Limitado (fuera de MVP) |

*La columna “Propuesta” expresa metas verificables, no resultados cumplidos.*

### 2.4 Justificación tecnológica

| Decisión | Alternativa descartada | Requisito/criterio |
|---|---|---|
| PWA (React + Vite) | Nativa Android/iOS; Flutter | RNF-06 uso móvil/PC, un codebase, 1 persona; no requiere GPS background/offline total/push nativa |
| API REST FastAPI | Django monolítico; Node/Nest | Validación esquemas (RNF-03), desarrollo rápido, OpenAPI/pytest (D5.4) |
| SQLite | PostgreSQL; mantener Excel como sistema | Integridad transaccional y reportes F1–F6 sin servidor de BD independiente; Excel queda como fuente de importación |
| JWT + RBAC | Archivo compartido sin roles | RNF-01 acceso por actor; minimiza exposición de datos |
| Auditoría de eventos | Sin log | RNF-02 trazabilidad de aprobaciones/cambios |
| GitHub + artefactos WEBFORGE_12P | Carpeta sin versiones | T7 reproducibilidad/autoría; trazabilidad de work-order/validación/evidencia |

---

## Capítulo 3. Metodología y plan de trabajo (D4 — borrador)

### 3.1 Enfoque metodológico
Se utiliza un enfoque iterativo-incremental liviano inspirado en Scrum (Schwaber & Sutherland, 2020), adaptado a PPC individual: backlog priorizado, incrementos por flujo MVP, revisión con evidencia y bitácora de cambios. La adaptación se justifica por alcance de una persona y necesidad de entregas verificables.

**Evidencia de aplicación (a completar):** commits GitHub (`https://github.com/Avzix/AST---PI.git`), `control/work-order.json`, bitácora `docs/07_metodologia_y_plan.md`, capturas/AT por sprint. **[PENDIENTE]** registrar fechas reales y enlaces a commits/tags.

### 3.2 Planificación
| Sprint | Objetivo | Entregable verificable | Estado |
|---|---|---|---|
| S0 | Línea base y alcance | métricas Excel, MVP, RF/RNF/AT | En ejecución |
| S1 | Base técnica | BD SQLite, auth RBAC, importación CSV | Ejecutado localmente |
| S2 | F1/F2 | API+UI+tests combustible/viáticos | Verificado |
| S3 | F3/F4 | API+UI+tests compras/OT | Verificado |
| S4 | F5/F6 | mecánico/aprobación/dashboard | Verificado |
| S5 | Validación/cierre | 28 AT, p95, cobertura, capturas, K=30 e informe | Parcial: K=30 y cierre pendientes |

**[PENDIENTE]** Gantt con fechas calendario legible (exportar imagen/tabla).

### 3.3 Riesgos y mitigación
| Riesgo | Impacto | Prob. | Mitigación | Responsable |
|---|---|---:|---|---|
| Alcance > capacidad 1 persona | Alto | Alta | Congelar MVP F1-F6; excluir fuera de alcance | Avzix |
| Sin datos históricos OT/repuestos/viáticos | Medio | Alta | Datos semilla + AT; declarar limitación | Avzix |
| RNF no medidas | Alto | Media | Fijar métricas día 1; script/perf tests | Avzix |
| Datos sensibles en Excel | Alto | Media | Anonimizar antes de publicar; hash/fuente | Avzix |
| Sin validación de usuario real | Medio | Media | Revisión con responsable AST (acta pendiente) | Avzix |

### 3.4 Actores y criterios de aceptación
Actores: AC-CHO, AC-MEC, AC-SUP, AC-ADM (definidos en `docs/04_alcance_mvp_y_actores.md`). Criterios de aceptación por RF en `docs/05_requisitos.md` y matriz `docs/06_matriz_trazabilidad.md`.

### 3.5 Seguimiento y definición de terminado (DoD)
DoD: RF con criterio de aceptación aprobado, validación/regla cubierta por test, evento crítico auditado, sin defecto crítico abierto, evidencia registrada, commit trazable. Cambios de alcance se registran en bitácora (`docs/07_metodologia_y_plan.md`).

---

## Capítulo 4. Desarrollo técnico y ejecución (D5 — foco alto puntaje)

### 4.1 Requisitos funcionales y no funcionales (D5.1)

Se definieron 18 RF y 8 RNF con identificador, criterio de aceptación/métrica y trazabilidad a flujo/actor (detalle completo en `docs/05_requisitos.md`).

**RF (resumen):** RF-01..RF-03 (F1 combustible: registro, cálculo/validación $/L, listado/total); RF-04..RF-06 (F2 viático: registro, comprobante, estado); RF-07..RF-09 (F3 compra/repuesto: maestro, compra precio real, histórico); RF-10..RF-12 (F4 OT/tarea/objetivo); RF-13..RF-15 (F5 ejecución mecánico/cierre OT); RF-16..RF-18 (F6 aprobación, dashboard, exportación CSV).

**RNF (medibles, todos a verificar):**

| ID | Requisito | Métrica/criterio | Verificación |
|---|---|---|---|
| RNF-01 | RBAC por rol | 0 accesos no autorizados en 12 pruebas | AT-SEG-01..04 |
| RNF-02 | Auditoría eventos críticos | 100% eventos críticos con usuario/fecha/antes-después | VR-01 |
| RNF-03 | Validación de datos | 100% reglas inválidas rechazadas; 0 registros inválidos en pruebas | AT-NEG-* |
| RNF-04 | Rendimiento | p95 < 2,0 s, 5 operaciones, 500 registros iniciales, 30 repeticiones | VR-02 |
| RNF-05 | Recuperación | Restore BD < 10 min, 0 pérdida en prueba | VR-03 |
| RNF-06 | Usabilidad responsive | 6 flujos completables en 360x800 y 1366x768 | VR-04 |
| RNF-07 | Integridad precio/estados | 0 ediciones no autorizadas de precio real; transiciones según reglas | VR-06/VR-07 |
| RNF-08 | Reproducibilidad | Instalación/ejecución con README en entorno limpio; commit/tag | VR-05 (parcial) |

**Reglas de negocio (parámetros):** `$L = total_clp/litros` (tolerancia 1%); gasto `pendiente→aprobado|rechazado` (rechazo con motivo); tarea `pendiente→en_curso→hecha|bloqueada` (bloqueada→en_curso); OT `abierta→en_curso→cerrada|cancelada`; precio real compra editable solo por AC-ADM con auditoría.

### 4.2 Diseño de la solución y decisiones clave (D5.2)

**Arquitectura implementada:**
- Capa presentación: 2 PWA (React+Vite) — `app-trabajador` (AC-CHO/AC-MEC) y `app-admin` (AC-SUP/AC-ADM), responsive, instalable.
- Capa negocio: API REST FastAPI, autenticación JWT, RBAC, validación de esquemas, reglas de estado.
- Capa datos: SQLite (`backend/schema.sql`) y carga inicial mediante `backend/seed_demo.py` desde el extracto CSV seudonimizado.
- Evidencia/operación: auditoría transaccional, exportación CSV, suite de aceptación y `scripts/verify_all.py`.

**Modelo de datos:** `backend/schema.sql` implementa usuarios, vehículos, combustible, gastos, proveedores, repuestos, compras, ítems, OT, tareas, consumo de repuestos y auditoría. El rol, la decisión de gasto, el objetivo diario y el comprobante se almacenan como campos del registro correspondiente. Véase `docs/10_diseno_mvp.md` para los diagramas y el diccionario resumido.

**Decisiones y alternativas:**
- PWA sobre nativa: reduce costo/mantención para 1 desarrollador y cubre móvil/PC; nativa descartada por no requerir GPS background/offline total/push nativa en MVP.
- SQLite sobre Excel como sistema: el archivo de datos local permite integridad, consultas, auditoría y recuperación reproducible.
- RBAC en backend: evita depender de ocultamiento en UI.
- WEBFORGE_12P como marco de gobernanza (work-order, validación, evidencia) y no como generador automático de producto.

Los diagramas de arquitectura y datos, y las transiciones implementadas, se documentan en `docs/10_diseno_mvp.md`. El despliegue evaluado es local, con las dos PWA servidas desde la misma API.

### 4.3 Implementación e integración (D5.3)

**Estado actual:** dos PWA compiladas y API FastAPI operativa en entorno local. La semilla carga 37 filas históricas de combustible y 123 filas sintéticas (gastos, OT y tareas).

**Implementación (parámetros):**
- Importación: se extrae DIESEL a CSV seudonimizado y se carga con `backend/seed_demo.py`, que conserva fechas, litros y montos sin inventar odómetros ni autores históricos.
- Cálculo combustible: `costo_litro = total_clp/litros`; si `abs(costo_litro - precio_declarado) / costo_litro > 0.01`, se rechaza la carga.
- Auditoría: se guarda actor, fecha, entidad y valores antes/después. Aprobación/rechazo se registra como actualización de gasto, con estado y motivo.
- Estados: máquina de estados aplicada en servicio de dominio (no solo en UI).
- Exportación: CSV UTF-8 con filtros periodo/equipo/tipo.

Las reglas se pueden revisar en `backend/main.py`: `fuel_create` (validación), `roles` (RBAC), `expense_decide` y `task_update` (estados), y `change` (auditoría). La gestión de cuentas se limita a la semilla de demostración; la interfaz no incluye administración de usuarios.

### 4.4 Reproducibilidad, control de versiones y autoría (D5.4)

- Repositorio: [AST---PI](https://github.com/Avzix/AST---PI) · [versión del MVP `v1.0.0`](https://github.com/Avzix/AST---PI/tree/v1.0.0). Los comandos de instalación y prueba están en la sección «Pruebas para el docente» del `README.md`. Confirmar acceso de la comisión si el repositorio es privado.
- Versión base de línea base: scripts y evidencia en `scripts/measure_excel_baseline.py`, `evidence/baseline_excel/`.
- Ejecución actual reproducible (stdlib Python 3):
  ```bash
  python3 scripts/measure_excel_baseline.py
  ```
- Ejecución documentada en `README.md` y `docs/RUNBOOK.md`; dependencias en `backend/requirements.txt` y `package-lock.json`. La referencia verificable del MVP es el tag `v1.0.0`.

---

## Capítulo 5. Resultados, validación y discusión (D6 — foco alto puntaje)

### 5.1 Entregable funcional y alcance logrado (D6.1)
**Logrado (evidencia actual):**
- Línea base Excel medida y reproducible (Feb-Mar 2026): 37 registros DIESEL, 13.553,78 L, $13.544.108 CLP; evidencias de calidad/conciliación (`evidence/baseline_excel/`).
- Dataset anonimizado de DIESEL generado (`diesel_anonimizado.csv`).
- Plan técnico rubricable: RF/RNF, matriz de trazabilidad, actores, metodología, checklist rúbrica.

- Prototipo F1–F6 ejecutado con API, dos PWA y SQLite. Capturas en `evidence/capturas/`; reportes de pruebas en `validation/`. Pendiente medición comparativa K=30 con operador.

### 5.2 Cumplimiento de objetivos (D6.2)

| Objetivo | Evidencia | Estado | Observación |
|---|---|---|---|
| OE1 Especificar RF/RNF trazados | `docs/05_requisitos.md`, `docs/06_matriz_trazabilidad.md`, `control/work-order.json` | Parcial | RF/RNF definidos; falta validar con usuario y cerrar versión final |
| OE2 Implementar API+2 PWA+BD (F1-F6) | `backend/`, `ui/`, `validation/browser.json` | Verificado localmente | 6/6 flujos en ambos tamaños |
| OE3 Controles RBAC/auditoría/reglas | `validation/pytest.xml`, `validation/technical.json` | Verificado en ensayo | 12/12 intentos denegados; 104/104 eventos esperados |
| OE4 Pruebas y métricas | `validation/`, `README.md` | Parcial | 28/28 AT; 91,77% de cobertura; VR-05 con versión etiquetada, sujeto al acceso de la comisión |
| OE5 Comparación Excel vs sistema K=30 | Baseline Excel medida; `plantilla_medicion_k30.csv` | Parcial | falta cronometraje Excel y comparación con sistema |

### 5.3 Pruebas, métricas y rigor de evaluación (D6.3)

**Métricas base medidas (reales):**

| Métrica | Resultado | Condición |
|---|---:|---|
| Registros DIESEL analizados | 37 | Feb-Mar 2026, 2 archivos |
| Litros totales | 13.553,78 L | Σ columna LT |
| Total DIESEL | $13.544.108 CLP | Σ columna TOTAL |
| RUT proveedor vacío | 37/37 (100%) | campo C en DIESEL |
| Folios duplicados | 0 | campo FOLIO |
| Δ DIESEL vs CONS.DIESEL REAL | Feb +34,62%; Mar +15,60% | diferencia observada, requiere regla de negocio |

**Métricas del sistema:** AT 28/28 y cobertura 91,77%; p95 local por operación (ms): login 220,84, listar cargas 5,34, registrar gasto 7,45, aprobar 7,21 y resumen 6,93. Restauración de la base ensayada en 0,023 s sin pérdida; 6/6 flujos en ambas dimensiones de pantalla. El detalle de las siete VR y las evidencias se documentan en `docs/09_resultados_mvp.md`. El benchmark usa TestClient sin red y no estima la latencia en terreno.

### 5.4 Análisis crítico, limitaciones y amenazas a validez (D6.4)
- La línea base real cubre combustible/operación; no cubre OT, repuestos ni viáticos detallados. Los módulos nuevos se validaron con datos semilla, lo que limita generalización histórica.
- La discrepancia DIESEL-CONS es observable, pero su causa (regla de negocio, periodo, tipo de costo) no se infiere sin validación del responsable AST.
- Mediciones de tiempo aún no ejecutadas (K=30 pendiente); no se puede afirmar mejora operativa.
- PWA no cubre offline total ni hardware nativo avanzado.
- Equipo de 1 persona limita alcance; por eso MVP está congelado.

### 5.5 Comparación medida con la línea base (D6.5)

| Proceso | Excel (base) | Sistema (PWA+API) | Delta |
|---|---|---|---|
| Registrar carga combustible (T1, n=15) | **[PENDIENTE K=30]** | **[PENDIENTE]** | **[PENDIENTE]** |
| Consolidar combustible mensual (T2, n=15; CLP o litros según caso) | **[PENDIENTE K=30]** | **[PENDIENTE]** | **[PENDIENTE]** |
| Completitud campos críticos DIESEL | RUT ausente 100% (37/37); sin comprobante/odómetro/chofer | **Meta:** 100% campos obligatorios validados | **[PENDIENTE]** |
| Conciliación DIESEL vs CONS | Diferencia observada (34,62%/15,60%) | **Meta:** regla explícita + reporte trazable | **[PENDIENTE]** |

---

## Capítulo 6. Conclusiones (D7 — borrador)

### 6.1 Síntesis de logros
Se delimitó un problema real de AST Transportes desde las planillas de febrero y marzo de 2026 y se implementaron los seis flujos del prototipo. La validación local respaldó los flujos y las reglas ensayadas. Sigue pendiente medir el efecto sobre tiempos y errores del proceso de AST mediante K=30 y confirmar la reproducibilidad desde la versión publicada.

### 6.2 Aprendizajes (propuestos)
- Acotar el alcance a un MVP congelado permite evidencia completa en una PPC individual.
- La medición de la fuente real (Excel) evita sobreafirmar: parte del problema es medible (combustible/conciliación) y parte requiere nuevos datos (OT/repuestos).
- Definir RF/RNF/AT antes de codificar facilita trazabilidad y control del puntaje de rúbrica.

### 6.3 Trabajo futuro
1. Completar K=30 con el responsable de AST y publicar la versión de entrega.  
2. Incorporar carga de comprobantes y validación asistida (OCR) con revisión humana.  
3. Agregar sincronización offline parcial y alertas de mantenimiento por odómetro/horas.

---

## Nomenclatura (D8/plantilla)
AC: Actor · API: Interfaz de Programación de Aplicaciones · AT: Prueba de Aceptación · BD: Base de Datos · CLP: Peso chileno · CONS: Hoja consolidado · CSV: Valores separados por coma · DoD: Definición de Terminado · F: Flujo MVP · KPI: Indicador clave · MVP: Producto Mínimo Viable · OE: Objetivo Específico · OG: Objetivo General · OT: Orden de Trabajo · p50/p95: Percentil 50/95 · PPC: Práctica Profesional Controlada · PWA: Aplicación Web Progresiva · RBAC: Control de Acceso Basado en Roles · RF: Requisito Funcional · RNF: Requisito No Funcional.

## Bibliografía (borrador — normalizar formato final)
- International Organization for Standardization. (2023). *ISO/IEC 25010:2023 Systems and software engineering — SQuaRE — Product quality model*. ISO. https://www.iso.org/standard/78176.html
- Minnesota Department of Transportation / LTAP. (2018). *Fleet Management Tools for Local Agencies*. https://rosap.ntl.bts.gov/view/dot/36421/dot_36421_DS1.pdf
- Mozilla Developer Network. (s.f.). *Progressive web apps*. MDN Web Docs. https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps
- OWASP Foundation. (s.f.). *OWASP Application Security Verification Standard*. https://owasp.org/www-project-application-security-verification-standard/
- OWASP Foundation. (s.f.). *OWASP Top 10*. https://owasp.org/www-project-top-ten/
- Sandhu, R. S., Coyne, E. J., Feinstein, H. L., & Youman, C. E. (1996). Role-based access control models. *Computer, 29*(2), 38–47. https://doi.org/10.1109/2.485845
- Schwaber, K., & Sutherland, J. (2020). *The Scrum Guide*. https://scrumguides.org/
- Tavares, F. M. B. (2020). *Design and implementation of fleet management control and performance measurement system* (Master’s dissertation, Universidade do Porto). https://repositorio-aberto.up.pt/bitstream/10216/132683/2/410623.pdf
- W3C. (2022). *Service Workers*. https://www.w3.org/TR/service-workers/
- web.dev. (s.f.). *Progressive Web Apps*. https://web.dev/explore/progressive-web-apps

## Anexos (previstos)
- A. Resumen métricas baseline (`evidence/baseline_excel/resumen_metricas.md`).
- B. Extracto DIESEL anonimizado (`evidence/baseline_excel/diesel_anonimizado.csv`).
- B2. Libro MARZO 2026 anonimizado (`evidence/baseline_excel/OP_AST_MARZO_2026_ANONIMIZADO.xlsx`).
- C. Plantilla medición K=30 (`evidence/baseline_excel/plantilla_medicion_k30.csv`).
- D. Matriz RF/RNF/AT (`docs/05_requisitos.md`, `docs/06_matriz_trazabilidad.md`).
- E. Capturas (`evidence/capturas/`), 28 AT (`validation/pytest.xml`), cobertura y verificaciones técnicas (`validation/`, `docs/09_resultados_mvp.md`).
