**Universidad de La Frontera**  
Facultad de Ingeniería y Ciencias  
Departamento de Ingeniería Informática

# Sistema PWA para control de gastos operativos y gestión de taller en AST Transportes

Informe de Práctica Profesional Controlada (PPC)  
**Alex Sebastián Sáez Oses**  
2026

---

## Resumen

AST Transportes usa planillas Excel para registrar combustible, peajes e ingresos de su flota. En los libros analizados no se encontraron registros estructurados de viáticos, compras de repuestos ni órdenes de trabajo. La línea base de febrero y marzo de 2026 (AST Transportes, 2026; copia seudonimizada del libro de marzo en el anexo B2) contiene 37 cargas (15 en febrero y 22 en marzo), 13.552,78 L y $13.544.108 CLP en la hoja `DIESEL`. El RUT del proveedor está vacío en las 37 cargas. La hoja registra folios, pero no odómetro ni chofer. La suma de `DIESEL.TOTAL` supera `CONS.DIESEL REAL` en $1.237.397 en febrero (34,62 %) y $1.178.616 en marzo (15,60 %).

El prototipo entrega dos aplicaciones web progresivas (PWA). **Trabajador** permite a los choferes registrar cargas de combustible y gastos, y a los mecánicos actualizar tareas asignadas. **Administración** permite gestionar compras de repuestos, crear órdenes de trabajo, asignar tareas, aprobar o rechazar gastos y consultar reportes. Ambas aplicaciones comparten una API REST y una base de datos SQLite, con control de acceso por rol (RBAC) y auditoría. El alcance cubre los seis flujos F1–F6.

**Resultados (condición):** aprobaron 28/28 AT sobre 160 registros operativos iniciales (37 cargas seudonimizadas y 123 filas sintéticas). La cobertura de líneas del backend fue 91,46 %; se denegaron 12/12 intentos sin permiso y quedaron registrados 104/104 eventos de auditoría esperados. El mayor p95 local fue 220,84 ms (5 operaciones, 30 repeticiones por operación y 500 registros iniciales). Los seis flujos se completaron en Chrome a 360×800 y 1366×768. En 15 pares, el llenado de los campos de una carga de combustible tomó en promedio 50,27 s menos en la PWA en móvil que en Excel en computador (IC del 95 %: 48,72 a 51,81 s). La diferencia observada no aísla el efecto de la herramienta, pues cambiaron el dispositivo y la posición en el orden de ejecución.

---

## Capítulo 1. Introducción

### 1.1 Descripción del problema y contexto
AST Transportes es una empresa de transporte/carga que registra su operación en planillas Excel mensuales por vehículo y consolidado. El proceso actual concentra el control de combustible, peajes/TAG, pagos y costos en hojas separadas (`INTER`, `MB ACTROS`, `MB NARANJO`, `CONS`, `DIESEL`, `TARIFAS`), sin aplicación con roles, validaciones centralizadas ni auditoría.

**Fuente:** registros operativos de febrero y marzo (AST Transportes, 2026). El [archivo de extracción del anexo A](../evidence/baseline_excel/resumen_metricas.csv) identifica los dos libros de origen y las métricas calculadas. La tabla 1.1 resume los indicadores observados en ambos meses.

**Tabla 1.1. Línea base de combustible y conciliación**

| Indicador | Feb 2026 | Mar 2026 | Total/Observación |
|---|---:|---:|---|
| Cargas DIESEL (registros) | 15 | 22 | 37 |
| Litros DIESEL | 5.261,78 | 8.291,00 | 13.552,78 L |
| Total DIESEL (Σ TOTAL) | $4.811.411 | $8.732.697 | $13.544.108 CLP |
| Costo/L promedio | $914,41 | $1.053,27 | calculado |
| RUT proveedor vacío (DIESEL) | 15/15 (100%) | 22/22 (100%) | campo incompleto |
| Folios duplicados (DIESEL) | 0 | 0 | sin duplicados en muestra |
| CONS ingreso total | $14.563.370 | $19.785.360 | consolidado |
| CONS diesel real | $3.574.014 | $7.554.081 | consolidado |
| Δ ΣDIESEL.TOTAL - CONS.DIESEL REAL | +$1.237.397 (+34,62%) | +$1.178.616 (+15,60%) | discrepancia a conciliar |

*Fuente: [resumen_metricas.csv](../evidence/baseline_excel/resumen_metricas.csv) (columnas `rows`, `liters_sum`, `total_clp_sum`, `price_per_liter_avg`, `missing_rut_rows`/`missing_rut_pct`, `folio_duplicate_rows`); conciliación: `cons_diesel_real_clp` vs `total_clp_sum`.*

La tabla muestra que los totales de `DIESEL` no coinciden con `CONS.DIESEL REAL` en los dos meses analizados y que el campo RUT proveedor no aparece registrado en las 37 cargas.

**Actores afectados:** el administrador y el supervisor disponen de un consolidado en Excel, pero deben contrastarlo con el detalle y no cuentan con permisos de operación ni auditoría en un sistema dedicado. Los choferes no cuentan con un formulario validado para registrar combustible y viáticos; los mecánicos no cuentan con un registro estructurado de tareas y objetivos diarios en los libros analizados.  
**Restricción:** la línea base aporta datos históricos de combustible, pero no registros estructurados de órdenes de trabajo, repuestos, viáticos detallados ni objetivos diarios. Los demás flujos se verificaron con datos de demostración.

**Impacto operativo:** el administrador de AST realiza el cierre mensual. Las diferencias entre `DIESEL` y `CONS` en los dos meses analizados muestran que los importes requieren revisión antes de usarse como una cifra única. Tampoco se encontró el RUT del proveedor en ninguna de las 37 cargas analizadas, lo que limita su identificación desde la planilla. El tiempo de conciliación y el costo de retrabajo no se cuantificaron.

### 1.2 Justificación y pertinencia
La operación depende de registros mensuales de combustible, peajes e ingresos. Las diferencias entre hojas y los campos incompletos dificultan revisar esos registros. El MVP incorpora validación, RBAC y auditoría para controlar la captura y facilitar el seguimiento por vehículo y período. Las pruebas de aceptación verifican el funcionamiento del MVP; la comparación de tiempos se limita al llenado de los campos de combustible.

### 1.3 Objetivo general
Implementar y validar las aplicaciones web progresivas Trabajador y Administración para el control de gastos operativos y la gestión de tareas de taller de AST Transportes, mediante pruebas funcionales y métricas operativas. Ambas aplicaciones usan una API REST y una base de datos compartidas.

### 1.4 Objetivos específicos
- **OE1:** Especificar 18 RF y 8 RNF con criterio de aceptación e identificador, trazados a 6 flujos MVP y 4 actores (AC-CHO/AC-MEC/AC-SUP/AC-ADM), documentados en matriz de trazabilidad.
- **OE2:** Implementar Trabajador y Administración para cubrir los seis flujos F1–F6, con persistencia compartida y un conjunto inicial de 160 registros de demostración.
- **OE3:** Implementar controles de RBAC, auditoría y reglas de negocio (cálculo $/L, estados gasto/OT, bloqueo de edición de precio real) verificables por prueba.
- **OE4:** Ejecutar 28 pruebas de aceptación y medir RNF (cobertura ≥70%, p95 < 2,0 s en 5 operaciones/30 repeticiones, 0 accesos no autorizados en 12 pruebas), registrando evidencia.
- **OE5:** Comparar el tiempo de llenado de los campos de una carga de combustible en Excel y en la PWA mediante 15 casos pareados, con el mismo operador, los mismos datos por par y criterios comunes de inicio y fin. Reportar la diferencia media por caso, en segundos, con su intervalo de confianza del 95 %. Limitar las conclusiones al operador y a las condiciones evaluadas.

---

## Capítulo 2. Antecedentes generales

### 2.1 Contexto de gestión de flotas y control operativo
Johnson et al. (2018) describen el uso de planillas para registrar costos de flota y sus limitaciones al analizar datos. Panko (1998) documenta errores de ingreso y de fórmulas en planillas operativas. En AST se detectaron campos incompletos y diferencias entre el detalle de combustible y el consolidado. Esto motivó incorporar controles de entrada y auditoría, sin atribuir las diferencias a una causa no verificada.

### 2.2 Fundamentos técnicos
- **PWA:** una aplicación web progresiva puede instalarse en navegadores compatibles y utilizar *service workers* para controlar la caché (MDN Web Docs, s. f.; World Wide Web Consortium [W3C], 2026). En AST, esta opción permite usar la misma interfaz en móvil y escritorio. El MVP requiere conexión para efectuar las operaciones.
- **RBAC:** el control de acceso basado en roles asigna permisos según las funciones del usuario (Sandhu et al., 1996). Por ejemplo, el chofer registra un gasto y el supervisor puede resolverlo.
- **Calidad de software:** ISO/IEC 25010:2023 aporta categorías como eficiencia de desempeño, seguridad y fiabilidad, utilizadas para formular criterios medibles de latencia, control de acceso y recuperación (International Organization for Standardization [ISO], 2023).
- **Seguridad web:** el ASVS de OWASP orienta la verificación de autenticación, autorización, validación y registro de eventos (OWASP Foundation, s. f.). En el MVP, la API comprueba el rol y valida los datos antes de escribir cambios.

### 2.3 Comparación de alternativas

Se compararon las planillas de AST (febrero–marzo de 2026), la documentación oficial de Odoo Fleet 19.0 y los requisitos de las dos aplicaciones. La revisión de Odoo fue documental; no incluyó una prueba del producto.

La tabla 2.1 compara el registro actual, la alternativa revisada en documentación y el alcance implementado en las PWA, usando criterios observables para los flujos F1–F6.

**Tabla 2.1. Comparación de alternativas para AST**

| Criterio | Excel usado por AST [1] | Odoo Fleet 19.0 [2] | Alcance de las PWA de AST [3] |
|---|---|---|---|
| Registro de combustible | `DIESEL` registra litros, importe y folio; no se identificaron campos de odómetro ni chofer. | Documenta fichas de vehículos y reportes de odómetro. No se verificó un formulario de carga equivalente al de AST. | F1: registrar vehículo, litros, importe, odómetro y folio o referencia de comprobante. |
| Seguimiento del taller | No se identificaron hojas para órdenes de trabajo ni tareas de mecánicos en los libros analizados. | Documenta registros de servicio por vehículo y etapas de seguimiento. No se verificó la equivalencia con el flujo de tareas de AST. | F4–F5: crear órdenes de trabajo, asignar tareas y registrar avances. |
| Permisos por rol | No se identificó un flujo que separe las operaciones de chofer, mecánico, supervisor y administrador. | No se verificó una configuración equivalente a los cuatro roles de AST. | RNF-01: restringir operaciones según el rol asignado. |
| Trazabilidad y reportes | `DIESEL` contiene el detalle de cargas y `CONS` el consolidado; se observaron diferencias en ambos meses. | Documenta registros de servicio y reportes de costos por vehículo y conductor. No se verificó la equivalencia con los eventos de auditoría de AST. | F6 y RNF-02: consultar reportes y registrar eventos críticos de auditoría. |

La comparación muestra que Excel sostiene la línea base, pero no cubre todos los controles y trazas definidos para el MVP.

**Fuentes:** [1] AST Transportes (2026), [línea base](../evidence/baseline_excel/resumen_metricas.md) y análisis de la sección 1.1; [2] Odoo (s. f.), [documentación de Fleet 19.0](https://www.odoo.com/documentation/19.0/applications/hr/fleet.html); [3] [alcance](../docs/04_alcance_mvp_y_actores.md) y [requisitos](../docs/05_requisitos.md) del proyecto.

Excel es la línea base del proceso actual. Odoo Fleet ofrece funciones documentadas para servicios, odómetro y costos, pero su ajuste a los flujos de AST requeriría evaluar la configuración. Se eligieron las PWA para implementar y probar los flujos de la práctica. No se evaluaron precios ni se estableció superioridad general entre alternativas.

### 2.4 Justificación tecnológica

La tabla 2.2 resume las decisiones tecnológicas del MVP, la alternativa descartada y el requisito o criterio que sustenta cada decisión.

**Tabla 2.2. Decisiones tecnológicas y alternativas**

| Decisión | Alternativa descartada | Requisito o criterio |
|---|---|---|
| PWA (React + Vite) | Aplicaciones nativas Android/iOS | Una base de código web adaptable cubre móvil y escritorio (RNF-06); no se requieren funciones nativas como GPS en segundo plano. |
| API REST FastAPI | API con Django REST Framework | La implementación usa esquemas y reglas del servidor para validar litros, montos, fechas y estados (RNF-03). |
| SQLite | PostgreSQL | Facilita reproducir la demostración local sin instalar un servidor de base de datos separado (RNF-08); no se evaluó la concurrencia productiva. |
| JWT + RBAC | Archivo compartido sin roles | RNF-01: acceso por actor y separación de permisos. |
| Auditoría de eventos | Sin registro de eventos | RNF-02: trazabilidad de altas, ediciones y aprobaciones. |
| Git, pruebas y scripts del proyecto | Archivos sin versionar y comprobaciones solo manuales | RNF-08: versión identificada y validación reproducible. |

Estas decisiones priorizan trazabilidad, validación reproducible y un alcance viable para la práctica; la migración a PostgreSQL u operación en terreno queda fuera del MVP.

---

## Capítulo 3. Descripción de actividades realizadas

### 3.1 Enfoque metodológico
Se aplicó un enfoque iterativo e incremental inspirado en Scrum (Schwaber & Sutherland, 2020), adaptado a una práctica individual. Se organizó el trabajo por incrementos verificables: delimitar el alcance F1–F6, definir criterios de aceptación, integrar los flujos y revisar los resultados de las pruebas. Los artefactos de seguimiento fueron el alcance, la matriz de trazabilidad, la bitácora y el historial Git.

**Ejemplo de aplicación:** para F1 (registro de combustible), el requisito RF-01 definió los datos obligatorios; la prueba AT-F1-01 verificó que una carga válida quedara guardada y la prueba de navegador dejó una [captura del flujo](../evidence/capturas/trabajador-360.png). La [matriz](../docs/06_matriz_trazabilidad.md) conecta los requisitos con sus pruebas y la [bitácora](../docs/07_metodologia_y_plan.md) registra cambios y versiones.

### 3.2 Planificación

La tabla 3.1 resume los incrementos planificados y su estado al momento de la versión evaluada.

**Tabla 3.1. Incrementos de trabajo y entregables**

| Sprint | Objetivo | Entregable verificable | Estado |
|---|---|---|---|
| S0 | Línea base y alcance | Métricas Excel, MVP y definición de RF, RNF y AT | Versionado |
| S1 | Base técnica | BD SQLite, autenticación RBAC e importación CSV | Ejecutado localmente |
| S2 | F1/F2 | API, UI y pruebas de combustible y viáticos | Verificado |
| S3 | F3/F4 | API, UI y pruebas de compras y OT | Verificado |
| S4 | F5/F6 | Flujos de mecánico, aprobación y tablero | Verificado |
| S5 | Validación y cierre | 28 AT, p95, cobertura, capturas, comparación de 15 pares e informe | Parcial: tiempos analizados; cierre de entrega pendiente |

Los incrementos S1 a S4 quedaron implementados y verificados localmente; S5 conserva pendiente el cierre formal de entrega.

La tabla 3.2 presenta los hitos documentados y la ventana de cierre propuesta para diciembre de 2026.

**Tabla 3.2. Carta Gantt de hitos y cierre propuesto — diciembre de 2026**

| Actividad | 7–13 dic. | 14–20 dic. | 21–27 dic. |
|---|:---:|---|---|
| Inicio del repositorio | — | ◆ 17 dic. · [`84e09c1`](https://github.com/Avzix/AST---PI/commit/84e09c1) | — |
| Línea base, alcance e implementación | — | ◆ 18 dic. · [Línea base](https://github.com/Avzix/AST---PI/commit/5ed90a5) y [MVP](https://github.com/Avzix/AST---PI/commit/2d3ec9a) | — |
| Validación técnica y publicación | — | ◆ 18 dic. · [Pruebas](https://github.com/Avzix/AST---PI/commit/d28c3f7) y [v1.0.0](https://github.com/Avzix/AST---PI/tree/v1.0.0) | — |
| Revisión del informe y del enlace de entrega | — | — | ▬ Planificado |
| Cronometraje del llenado | — | ◆ 14 dic. · [Ensayo reportado](../docs/08_ejecucion_mediciones.md#d-ficha-del-ensayo-realizado) | — |

◆ Hito documentado · ▬ Actividad planificada · — Sin hito registrado.

Las fechas de los hitos técnicos corresponden a su registro en el repositorio; la del cronometraje corresponde al día reportado del ensayo. Ninguna representa la duración de las actividades. La semana del 7 al 13 no tiene hitos documentados. La del 21 al 27 es una ventana de cierre propuesta; la fecha oficial de entrega no está confirmada. El [registro ampliado de hitos](../docs/07_metodologia_y_plan.md#hitos-documentados) incluye la base técnica y la guía docente. La tabla distingue hitos ya registrados de la actividad de cierre aún planificada.

### 3.3 Riesgos y mitigación

El seguimiento de los riesgos y la coordinación de las medidas de mitigación están a cargo de Alex Sebastián Sáez Oses, autor del proyecto. La tabla 3.3 identifica riesgos del proyecto y la medida de mitigación aplicada o prevista. La tercera columna distingue si el valor corresponde a una probabilidad estimada o a un estado ya observado.

**Tabla 3.3. Riesgos y medidas de mitigación**

| Riesgo | Impacto | Probabilidad o estado | Mitigación |
|---|---|---:|---|
| Alcance excesivo para una práctica individual | Alto | Probabilidad: alta | Limitar el MVP a los flujos F1–F6. |
| Sin datos históricos de órdenes, repuestos y viáticos | Medio | Probabilidad: alta | Usar datos sintéticos en las pruebas y declarar la limitación. |
| Requisitos no funcionales sin medir | Alto | Probabilidad: media | Definir métricas y ejecutarlas con pruebas reproducibles. |
| Datos identificables en Excel | Alto | Probabilidad: media | Compartir copias seudonimizadas y conservar la referencia de origen. |
| Validación funcional limitada a la demostración local | Medio | Estado: observado | Distinguir las pruebas automatizadas del ensayo de llenado con un operador de AST. |
| Dispositivos distintos y orden fijo | Alto | Estado: observado | Limitar la interpretación del tiempo de llenado a las condiciones observadas. |

Los riesgos con estado observado corresponden a limitaciones ya presentes en la validación realizada.

### 3.4 Actores y criterios de aceptación
Actores: chofer (AC-CHO), mecánico (AC-MEC), supervisor (AC-SUP) y administrador (AC-ADM), definidos en el [alcance](../docs/04_alcance_mvp_y_actores.md). Los [requisitos](../docs/05_requisitos.md) especifican sus criterios de aceptación y la [matriz](../docs/06_matriz_trazabilidad.md) enlaza cada criterio con su prueba o verificación.

### 3.5 Seguimiento y definición de terminado (DoD)
La definición de terminado exige aprobar los criterios de aceptación aplicables, verificar las reglas y la auditoría cuando corresponda, registrar evidencia y vincular el cambio a un commit, sin defectos críticos abiertos. La [bitácora](../docs/07_metodologia_y_plan.md#bitácora-de-cambios) registra el motivo y efecto de los cambios. El tag `v1.0.0` identifica la versión técnica y su acceso Git se comprobó sin credenciales.

### 3.6 Requisitos funcionales y no funcionales

Se definieron 18 RF y 8 RNF con identificador, criterio de aceptación/métrica y trazabilidad a flujo/actor (detalle completo en `docs/05_requisitos.md`).

**RF (resumen):** RF-01..RF-03 (F1 combustible: registro, cálculo/validación $/L, listado/total); RF-04..RF-06 (F2 viático: registro, comprobante, estado); RF-07..RF-09 (F3 compra/repuesto: maestro, compra precio real, histórico); RF-10..RF-12 (F4 OT/tarea/objetivo diario); RF-13..RF-15 (F5 ejecución mecánico y cierre de OT); RF-16..RF-18 (F6 aprobación, dashboard, exportación CSV).

Los resultados observados para cada RNF se reportan en la tabla 4.3.

**Reglas de negocio:** el precio por litro se calcula como `total_clp / litros`; si se declara un precio, se comprueba con una tolerancia del 1 %. Un gasto pendiente puede aprobarse o rechazarse; el rechazo exige motivo. Una tarea pendiente puede pasar a `en_curso`, quedar hecha o bloqueada desde ese estado, y retomarse si se bloqueó. La orden de trabajo (OT) pasa de abierta a en curso y solo puede cerrarse desde `en_curso` cuando tiene al menos una tarea y todas sus tareas están resueltas (`hecha` o `cancelada` en la regla de la API). La interfaz de Administración no ofrece cancelación de OT ni de tareas; por ello, en la operación normal del MVP las tareas se resuelven como hechas. Solo el rol AC-ADM puede corregir el precio real de compra, con registro de auditoría.


La tabla 3.4 define el criterio de aceptación y el mecanismo de verificación de cada requisito no funcional.

**Tabla 3.4. Criterios de aceptación de los requisitos no funcionales**

| ID | Categoría | Criterio de aceptación | Verificación |
|---|---|---|---|
| RNF-01 | Seguridad/RBAC | 0 accesos no autorizados en 12 pruebas por rol. | AT-SEG-01..04 |
| RNF-02 | Trazabilidad | 100 % de eventos críticos con usuario, fecha y antes/después. | VR-01 |
| RNF-03 | Validación | 100 % de entradas inválidas probadas rechazadas; 0 registros inválidos. | AT-NEG-* |
| RNF-04 | Rendimiento | p95 < 2,0 s en 5 operaciones, 500 registros, 30 repeticiones. | VR-02 |
| RNF-05 | Recuperación | Respaldo/restauración < 10 min; 0 pérdida. | VR-03 |
| RNF-06 | Usabilidad | 6 flujos completables en 360×800 y 1366×768. | VR-04 |
| RNF-07 | Integridad | Precio real solo AC-ADM; transiciones de estado válidas. | VR-06/VR-07 |
| RNF-08 | Reproducibilidad | Instalación/prueba por pasos desde README/tag `v1.0.0`. | VR-05 |

### 3.6.1 Casos de uso, navegación y trazabilidad

La figura 3.5 resume los casos de uso por actor. La tabla 3.5 detalla objetivo, precondición, flujo principal, excepción y evidencia; el detalle ampliado queda en `docs/05_requisitos.md`.

![Figura 3.5. Casos de uso por actor del MVP AST.](../evidence/figuras/casos-uso.svg)

**Tabla 3.5. Fichas resumidas de casos de uso**

| CU | Actor | RF | Objetivo | Precondición | Flujo principal (resumen) | Excepción principal | Evidencia |
|---|---|---|---|---|---|---|---|
| CU-01 Iniciar sesión | Todos | RNF-01 | Acceder según rol. | Cuenta registrada. | Ingresar credenciales → API valida → habilita el acceso según el rol. | Credenciales inválidas (VAL-07). | AT-SEG-01 |
| CU-02 Registrar combustible | AC-CHO | RF-01/02 | Registrar carga. | Sesión chofer. | Completar formulario → API calcula $/L y valida → guarda. | Campo inválido/tolerancia >1 % (RN-01). | AT-F1-01/02 |
| CU-03 Consultar combustible | AC-CHO/SUP/ADM | RF-03 | Ver historial/total. | Sesión válida. | Abrir listado → filtrar mes/vehículo → ver total. | Sin permiso o filtro inválido. | AT-F1-03 |
| CU-04 Registrar gasto/viático | AC-CHO | RF-04/05 | Registrar gasto pendiente. | Sesión chofer. | Completar gasto+referencia → API guarda `pendiente`. | Monto<=0 o falta referencia (VAL-02). | AT-F2-01/02 |
| CU-05 Consultar gastos | AC-CHO/SUP/ADM | RF-06 | Ver estado y motivo de rechazo. | Sesión válida. | El chofer consulta sus gastos; Administración consulta el listado general. | Rol no autorizado. | AT-F2-03 |
| CU-06 Gestionar catálogos | AC-ADM | RF-07 | Mantener repuestos/proveedores. | Sesión admin. | Crear/listar; API permite editar/eliminar. | Nombre duplicado/rol no ADM. | AT-F3-01 |
| CU-07 Registrar compra | AC-SUP/ADM | RF-08 | Registrar compra real. | Catálogo existe. | Seleccionar proveedor/ítems → API calcula total → guarda. | Ítem inválido/cantidad o precio <=0. | AT-F3-02 |
| CU-08 Consultar precios | AC-SUP/ADM | RF-09 | Ver histórico de precios. | Repuesto existe. | Seleccionar repuesto → ver compras/min/max/prom. | Sin compras previas. | AT-F3-03 |
| CU-09 Crear OT y asignar tarea | AC-SUP/ADM crea; AC-SUP asigna | RF-10/11/12 | Planificar trabajo. | Sesión autorizada. | Crear OT → agregar tarea/objetivo → consultar. | OT no activa o rol no autorizado (VAL-06). | AT-F4-01/02/03 |
| CU-10 Ejecutar tarea | AC-MEC | RF-13/14 | Actualizar avance. | Tarea asignada. | Cambiar estado/agregar nota/repuestos → guardar. | Transición inválida/no asignado (RN-06). | AT-F5-01/02 |
| CU-11 Cerrar OT | AC-SUP | RF-15 | Cerrar OT resuelta. | OT en curso, tareas resueltas. | Solicitar cierre → API valida → registra cierre. | OT no cerrable (RN-03). | AT-F5-03 |
| CU-12 Aprobar/rechazar gasto | AC-SUP/ADM | RF-16 | Resolver gasto pendiente. | Gasto pendiente. | Revisar evidencia → aprobar/rechazar con motivo. | Gasto ya resuelto (RN-02). | AT-F6-01 |
| CU-13 Ver dashboard | AC-SUP/ADM | RF-17 | Revisar resumen mensual. | Sesión admin/sup. | Seleccionar mes/vehículo → ver totales. | Filtro inválido. | AT-F6-02 |
| CU-14 Exportar CSV | AC-SUP/ADM | RF-18 | Exportar operaciones. | Sesión admin/sup. | Aplicar filtros → descargar CSV. | Mes inválido o falta de permisos. | AT-F6-03 |

**Tabla 3.6. Reglas de negocio y validaciones**

| Regla | Descripción | RF/CU | Implementación | Prueba |
|---|---|---|---|---|
| RN-01 | $/L = `total_clp/litros`; discrepancia declarada > 1 % se rechaza. | RF-02/CU-02 | `fuel_create` | AT-F1-02 |
| RN-02 | Gasto `pendiente -> aprobado/rechazado`; rechazo exige motivo; no segunda decisión. | RF-16/CU-12 | `expense_decide` + transacción | AT-F6-01, AT-NEG-05 |
| RN-03 | OT cierra solo desde `en_curso`, con >=1 tarea y todas resueltas. | RF-15/CU-11 | `order_close` | AT-F5-03, AT-NEG-06 |
| RN-04 | Compra conserva precio real por ítem; total calculado. | RF-08/09/CU-07/08 | `purchase_create` | AT-F3-02/03 |
| RN-05 | Precio real corregible solo por AC-ADM con auditoría. | RF-09 | `price_edit` | VR-06 |
| RN-06 | Mecánico solo actualiza tareas asignadas; transiciones válidas. | RF-13/14/CU-10 | `task_update` | AT-F5-01/02 |
| RN-07 | Tablero y CSV filtran por mes/vehículo. Solo el tablero incluye compras, como total mensual global. | RF-17/18/CU-13/14 | `dashboard`/`report` | AT-F6-02/03 |
| VAL-01/02/03 | Campos obligatorios; montos y litros positivos; odómetro no negativo; fecha válida. | RF-01/04/08 | Pydantic/API | AT-NEG-01/02 |
| VAL-04 | Estado válido; comentario opcional y cantidad positiva por repuesto. | RF-14 | API/UI | AT-F5-02 |
| VAL-05 | Rechazo de gasto requiere motivo. | RF-16 | `expense_decide` | AT-F6-01 |
| VAL-06 | Crear OT permite AC-SUP/ADM; asignar tarea y cerrar OT solo AC-SUP. | RF-10/11/15/CU-09/11 | `roles(...)` en endpoints | AT-SEG-03 |
| VAL-07 | Credenciales inválidas no permiten el acceso. | CU-01 | `login` | AT-SEG-01 |

**Tabla 3.7. Trazabilidad funcional (pantalla → API → regla → prueba)**

| RF/CU | Pantalla/módulo | Operación API | Regla/validación | Persistencia | Prueba |
|---|---|---|---|---|---|
| RF-01/02 CU-02 | Trabajador → Combustible | `POST /api/fuel` | RN-01, VAL-01/03 | `fuel`, `audit` | AT-F1-01/02 |
| RF-03 CU-03 | Trabajador/Admin consulta | `GET /api/fuel` | filtro por rol/mes/vehículo | `fuel` | AT-F1-03 |
| RF-04/05 CU-04 | Trabajador → Gasto | `POST /api/expenses` | VAL-02/03 | `expenses`, `audit` | AT-F2-01/02 |
| RF-06 CU-05 | Trabajador/Admin gastos | `GET /api/expenses` | visibilidad por rol | `expenses` | AT-F2-03 |
| RF-07 CU-06 | Admin → Catálogos | `GET /api/catalogs`, `POST /api/catalogs/{table}` | rol ADM para gestionar | `parts/suppliers`, `audit` | AT-F3-01 |
| RF-08 CU-07 | Admin → Compras | `POST /api/purchases` | RN-04 | `purchases`, `items`, `audit` | AT-F3-02 |
| RF-09 CU-08 | Admin → Compras | `GET /api/parts/{id}/prices`, `PATCH /api/items/{id}/price` | RN-05 | `items`, `audit` | AT-F3-03 |
| RF-10/11/12 CU-09 | Admin/Trabajador → Taller | `POST /api/orders`, `POST /api/orders/{id}/tasks`, `GET /api/orders`, `GET /api/tasks` | VAL-06; filtro por responsable para AC-MEC | `orders`, `tasks`, `audit` | AT-F4-01/02/03 |
| RF-13/14 CU-10 | Trabajador → Taller | `PATCH /api/tasks/{id}` | RN-06, VAL-04 | `tasks`, `usage`, `audit` | AT-F5-01/02 |
| RF-15 CU-11 | Admin → Taller | `POST /api/orders/{id}/close` | RN-03 | `orders`, `audit` | AT-F5-03 |
| RF-16 CU-12 | Admin → Gastos | `PATCH /api/expenses/{id}` | RN-02, VAL-05 | `expenses`, `audit` | AT-F6-01 |
| RF-17 CU-13 | Admin → Reportes | `GET /api/dashboard` | RN-07 | `fuel/expenses/orders/purchases` | AT-F6-02 |
| RF-18 CU-14 | Admin → Reportes | `GET /api/report.csv` | filtro mes/vehículo | `fuel/expenses/orders` | AT-F6-03 |

La figura 4.1 muestra el formulario móvil usado por chofer; la figura 4.5 muestra confirmación de guardado en móvil (visibilidad del estado). Las figuras 4.2–4.3 muestran el cambio `pendiente→aprobado` y las 4.4–4.6 el avance/cierre de taller. Estos elementos cubren prevención/visibilidad de errores y consistencia de estados en las interfaces implementadas.

### 3.7 Diseño de la solución y decisiones clave

**Arquitectura implementada:** dos aplicaciones para los usuarios, con infraestructura compartida.
- Capa presentación: PWA Trabajador (`app-trabajador`, AC-CHO/AC-MEC) y PWA Administración (`app-admin`, AC-SUP/AC-ADM), ambas adaptables e instalables.
- Capa negocio: API REST FastAPI, autenticación JWT, RBAC, validación de esquemas, reglas de estado.
- Capa datos: SQLite (`backend/schema.sql`) y carga inicial mediante `backend/seed_demo.py` desde el extracto CSV seudonimizado.
- Evidencia/operación: auditoría transaccional, exportación CSV, suite de aceptación y `scripts/verify_all.py`.

**Modelo de datos:** `backend/schema.sql` implementa usuarios, vehículos, combustible, gastos, proveedores, repuestos, compras, ítems, OT, tareas, consumo de repuestos y auditoría. El rol, la decisión de gasto, el objetivo diario y la referencia textual del comprobante se almacenan como campos de sus respectivos registros. Véase `docs/10_diseno_mvp.md` para los diagramas y el diccionario resumido.

**Decisiones y alternativas:**
- PWA sobre nativa: una base de código web permite cubrir móvil y escritorio; GPS en segundo plano y funcionamiento totalmente sin conexión quedan fuera del MVP.
- SQLite sobre Excel como sistema: el archivo de datos local permite integridad, consultas, auditoría y recuperación reproducible.
- RBAC en backend: evita depender de ocultamiento en UI.
- Git identifica la versión evaluada y conserva el historial; las pruebas de aceptación y los scripts documentan la validación.

La figura 3.1 muestra el entorno local evaluado. Compartir la API permite aplicar las mismas reglas y permisos en el servidor sin depender de los controles visibles en cada interfaz.

![Figura 3.1. Arquitectura local de Trabajador y Administración.](../evidence/figuras/arquitectura.svg)

La figura 3.2 resume las relaciones del esquema SQLite. Las flechas van de la entidad referenciada a la dependiente. El autor de una carga histórica puede no estar disponible; conservar esa referencia como opcional evita atribuir la carga a un usuario ficticio.

![Figura 3.2. Relaciones principales del modelo de datos persistente.](../evidence/figuras/datos.svg)

En gastos, la API registra primero un estado pendiente y solo admite una resolución; exige un motivo al rechazar (figura 3.3). En taller, el supervisor o administrador crea la orden; la asignación de tareas y el cierre quedan a cargo del supervisor. El mecánico asignado registra el avance y puede retomar una tarea bloqueada. La orden solo se cierra desde el estado en curso cuando tiene al menos una tarea y todas sus tareas están resueltas (figura 3.4).

![Figura 3.3. Registro y resolución de gastos (F2 → F6).](../evidence/figuras/gastos.svg)

![Figura 3.4. Asignación, avance y cierre de una orden de taller (F4 → F5).](../evidence/figuras/taller.svg)

El [diseño implementado](../docs/10_diseno_mvp.md) documenta las transiciones y el diccionario de datos.

### 3.7.1 Usabilidad y navegación

La metáfora de navegación es de **consola por módulos**: en Trabajador, un formulario principal por rol con listas de estado inmediato; en Administración, una barra de módulos (`Reportes`, `Gastos`, `Compras`, `Taller`, `Catálogos`) con formularios y tablas en la misma pantalla. Las figuras 3.6 y 3.7 muestran el árbol de navegación por rol.

![Figura 3.6. Árbol de navegación de la PWA Trabajador.](../evidence/figuras/navegacion-trabajador.svg)

![Figura 3.7. Árbol de navegación de la PWA Administración.](../evidence/figuras/navegacion-admin.svg)

Se aplican heurísticas de Nielsen observables en la implementación: visibilidad del estado (`role="status"`/`alert`, mensajes de guardado y tablas de estado), prevención de errores (campos requeridos, validaciones y confirmación por estado), consistencia y estándares (mismo patrón Form/Tabla y nombres de módulos), control y libertad (cambio de módulo, filtros y salida), y reconocimiento antes que recuerdo (catálogos y listas seleccionables). La evidencia visual está en figuras 4.1–4.6 y anexo E.


### 3.8 Implementación e integración

**Estado actual:** dos PWA compiladas y API FastAPI operativa en entorno local. La semilla carga 37 filas históricas de combustible y 123 filas sintéticas (gastos, OT y tareas).

**Implementación (parámetros):**
- Importación: se extrae DIESEL a CSV seudonimizado y se carga con `backend/seed_demo.py`, que conserva fechas, litros y montos sin inventar odómetros ni autores históricos.
- **Precio por litro:** `fuel_create` calcula `total_clp / litros`. Por ejemplo, $10.000 CLP por 10 L equivale a $1.000 CLP/L. Si se declara un precio de $1.020 CLP/L, la diferencia relativa es del 2 % y la API devuelve 422 antes de guardar la carga. El precio declarado es opcional. [AT-F1-02](../tests/test_acceptance.py) verifica el cálculo y el rechazo de una discrepancia.
- Auditoría: se guarda actor, fecha, entidad y valores antes/después. Aprobación/rechazo se registra como actualización de gasto, con estado y motivo.
- **Resolución de gastos:** `expense_decide` inicia una transacción SQLite con `BEGIN IMMEDIATE` antes de leer el estado. Así, otra escritura no puede resolver el mismo gasto entre la lectura y la actualización. Si un supervisor o administrador intenta rechazar un gasto ya aprobado, la API devuelve 409 y conserva la decisión anterior. [AT-NEG-05](../tests/test_acceptance.py) verifica el rechazo de una segunda resolución consecutiva.
- **Reportes y exportación:** el tablero filtra combustible, gastos y órdenes por la fecha registrada y, opcionalmente, por vehículo. Suma gastos de todos los estados y cuenta las órdenes seleccionadas por su estado actual, no por su fecha de cierre. Las compras se totalizan para todo el mes y no cambian al seleccionar un vehículo (AT-F6-02). El CSV UTF-8 exporta únicamente combustible, gastos y órdenes con esos filtros; la columna `type` identifica la clase de registro y no es un filtro.
- **Catálogos:** desde Administración, AC-ADM puede registrar y consultar repuestos y proveedores. La edición y la eliminación se realizan mediante la API con ese mismo rol.

Las reglas se pueden revisar en `backend/main.py`: `fuel_create` (validación), `roles` (RBAC), `expense_decide` y `task_update` (estados), y `change` (auditoría). La gestión de cuentas se limita a la semilla de demostración; la interfaz no incluye administración de usuarios.

### 3.9 Reproducibilidad, control de versiones y autoría

- Repositorio: [AST---PI](https://github.com/Avzix/AST---PI) · [versión del MVP `v1.0.0`](https://github.com/Avzix/AST---PI/tree/v1.0.0), commit `82101fc`. Los comandos de instalación y prueba están en [«Pruebas para el docente»](https://github.com/Avzix/AST---PI/blob/v1.0.0/README.md#pruebas-para-el-docente).
- **Línea base:** las salidas de extracción para revisión están en el anexo A. Con acceso a los libros originales de AST, `scripts/measure_excel_baseline.py` vuelve a generar esas métricas con la biblioteca estándar de Python 3:
  ```bash
  python3 scripts/measure_excel_baseline.py
  ```
- Ejecución documentada en `README.md` y `docs/RUNBOOK.md`; dependencias en `backend/requirements.txt` y `package-lock.json`. La referencia verificable del MVP es el tag `v1.0.0`.

---

## Capítulo 4. Resultados y discusión

### 4.1 Entregable funcional y alcance logrado
**Alcance entregado y verificado localmente:** las PWA Trabajador y Administración comparten una API REST y una base SQLite. La prueba de navegador ejecutó los seis flujos:

- **F1 · Combustible:** el chofer registra una carga y la consulta en su historial.
- **F2 · Gastos:** el chofer registra un viático o gasto con un folio o una referencia textual de comprobante.
- **F3 · Compras:** Administración registra una compra y permite consultar el historial de precios del repuesto.
- **F4 · Órdenes de trabajo:** Administración crea la orden; el supervisor asigna una tarea con un objetivo diario.
- **F5 · Avance de taller:** el mecánico actualiza su tarea y el supervisor cierra la orden cuando se cumplen las condiciones. La creación de la OT y la consulta de tareas también están disponibles para administración.
- **F6 · Aprobación y reportes:** Administración resuelve gastos pendientes y exporta a CSV combustible, gastos y órdenes, por mes y con filtro opcional de vehículo. El tablero muestra las compras como total mensual global.

**Fuera del MVP:** aplicaciones nativas, funcionamiento totalmente sin conexión, GPS en tiempo real, carga de archivos de comprobantes, OCR, integraciones bancarias, tributarias o ERP, y operación multiempresa. Los comprobantes se identifican con un folio o una referencia de texto. Las cuentas de demostración se crean con la semilla; la interfaz no administra cuentas.

El [reporte VR-04](../validation/browser.json) registra la ejecución automatizada en Chrome a 360 × 800 y 1366 × 768 y las capturas por paso. La base de demostración combina 37 cargas históricas seudonimizadas con 123 registros sintéticos.

**Gastos (F2 → F6).** El chofer registra un gasto en Trabajador. En Administración, la misma referencia pasa de `pendiente` a `aprobado` tras la decisión del supervisor (figuras 4.1 a 4.3).

![Figura 4.1. Trabajador: gasto pendiente en el historial del chofer.](../evidence/capturas/f2-gasto-trabajador-1366.png)

![Figura 4.2. Administración: gasto pendiente en el listado de gastos.](../evidence/capturas/f6-gasto-pendiente-1366.png)

![Figura 4.3. Administración: el mismo gasto aparece aprobado.](../evidence/capturas/f6-gasto-aprobado-1366.png)

**Taller (F4 → F5).** El supervisor asigna una tarea y su objetivo diario en Administración. El mecánico actualiza la tarea en Trabajador; después de que la completa, el supervisor cierra la orden (figuras 4.4 a 4.6). La API permite crear órdenes a supervisor y administrador, pero la asignación y el cierre quedan reservados al supervisor.

![Figura 4.4. Administración: tarea asignada y pendiente.](../evidence/capturas/f4-tarea-asignada-1366.png)

![Figura 4.5. Trabajador: confirmación del avance del mecánico en vista móvil.](../evidence/capturas/f5-avance-mecanico-360.png)

![Figura 4.6. Administración: la orden de la demostración aparece cerrada.](../evidence/capturas/f5-orden-cerrada-1366.png)

### 4.2 Cumplimiento de objetivos

La tabla 4.1 resume el estado de cada objetivo específico y la evidencia asociada.

**Tabla 4.1. Cumplimiento de objetivos y evidencias**

| Objetivo | Evidencia | Estado | Observación |
|---|---|---|---|
| OE1 Especificar RF/RNF trazados | [Requisitos y criterios de aceptación](../docs/05_requisitos.md) y [matriz de trazabilidad](../docs/06_matriz_trazabilidad.md), anexo D | Cumplido en la especificación | Se documentaron 18 RF y 8 RNF con criterios de aceptación y trazabilidad a las pruebas. La revisión con personal de AST no está confirmada. |
| OE2 Implementar Trabajador y Administración (F1–F6) | [Prueba de navegador](../validation/browser.json), anexo E | Verificado localmente | 6/6 flujos en ambos tamaños |
| OE3 Control por rol, auditoría y reglas | [Pruebas de aceptación](../validation/pytest.xml) y [verificaciones técnicas](../validation/technical.json), anexo E | Verificado en ensayo | 12/12 intentos denegados; 104/104 eventos esperados |
| OE4 Pruebas y métricas | [Resultados técnicos](../docs/09_resultados_mvp.md) y [guía de reproducción](../README.md) | Verificado | 28/28 AT; 91,46 % de cobertura. Acceso Git a `v1.0.0` comprobado sin credenciales. |
| OE5 Tiempo de llenado de campos: Excel vs. PWA (15 pares) | [Ficha del ensayo](../docs/08_ejecucion_mediciones.md#d-ficha-del-ensayo-realizado) y [tiempos registrados](../evidence/baseline_excel/cronometraje_excel_mvp.csv) | Analizado con limitaciones | Diferencia media: 50,27 s (IC del 95 %: 48,72 a 51,81 s) |

### 4.3 Pruebas, métricas y rigor de evaluación

La tabla 4.2 concentra las métricas extraídas de la línea base de combustible y conciliación.

**Tabla 4.2. Métricas observadas en las planillas de AST**

| Métrica | Resultado | Condición |
|---|---:|---|
| Registros DIESEL analizados | 37 | Feb-Mar 2026, 2 archivos |
| Litros totales | 13.552,78 L | Σ columna LT |
| Total DIESEL | $13.544.108 CLP | Σ columna TOTAL |
| RUT proveedor vacío | 37/37 (100%) | campo C en DIESEL |
| Folios duplicados | 0 | campo FOLIO |
| Δ DIESEL vs CONS.DIESEL REAL | Feb +34,62%; Mar +15,60% | diferencia observada, requiere regla de negocio |

La tabla confirma que la diferencia de conciliación no es puntual de un solo mes y que la completitud del RUT proveedor fue nula en la muestra.

**Resultados del sistema:** se aprobaron [28 de 28 pruebas](../validation/pytest.xml) (18 funcionales, 6 negativas y 4 grupos de seguridad). La [cobertura de líneas del backend](../validation/coverage.json) fue de **91,46 %**, por encima de la meta del 70 % del OE4.

La tabla 4.3 resume el resultado observado para cada RNF y la evidencia que lo respalda.

**Tabla 4.3. Resultados de los requisitos no funcionales**

| RNF | Criterio de aceptación | Resultado observado | Evidencia y estado |
|---|---|---|---|
| RNF-01 · Acceso por rol | 0 accesos no autorizados en 12 intentos | 12 de 12 intentos sin permiso denegados. | [AT-SEG-01 a AT-SEG-04](../validation/pytest.xml). Cumple en los casos ensayados. |
| RNF-02 · Auditoría | 100 % de los eventos críticos esperados registrados con actor, fecha y valores cuando corresponda | 104 de 104 eventos esperados. | [VR-01](../validation/technical.json). Cumple en los casos ensayados. |
| RNF-03 · Validación | Rechazar entradas o acciones inválidas y evitar su persistencia en los casos de prueba | 6 de 6 pruebas negativas aprobadas; se verificó la reversión de una compra inválida. | [AT-NEG-01 a AT-NEG-06](../validation/pytest.xml). Cumple en los casos ensayados. |
| RNF-04 · Rendimiento | p95 < 2 s en cinco operaciones; 500 registros iniciales y 30 repeticiones por operación | p95 en ms: inicio de sesión 220,84; listado 5,34; gasto 7,45; aprobación 7,21; resumen 6,93. | [VR-02](../validation/technical.json). Cumple en TestClient local, sin red. |
| RNF-05 · Recuperación | Restaurar la base en menos de 10 min sin pérdida de registros | Restauración en 0,023 s; 0 registros perdidos. | [VR-03](../validation/technical.json). Cumple en la base ensayada. |
| RNF-06 · Uso móvil y escritorio | Completar F1–F6 a 360 × 800 y 1366 × 768 | 6 de 6 flujos completados en cada tamaño, con descarga CSV. | [VR-04](../validation/browser.json). Cumple en vistas emuladas de Chrome. |
| RNF-07 · Integridad | Restringir la corrección de precio a AC-ADM y aplicar las transiciones permitidas | Corrección por AC-ADM y rechazo por AC-SUP verificados; se comprobaron transiciones inválidas y el cierre con tareas resueltas. | [VR-06 y VR-07](../validation/technical.json). Cumple en los casos ensayados. |
| RNF-08 · Reproducibilidad | Instalar y ejecutar las pruebas desde un clon limpio con instrucciones y versión identificada | Se comprobó el procedimiento para `v1.0.0` (`82101fc`) desde un clon limpio y se consultó el tag sin credenciales. | [VR-05 y guía de ejecución](../docs/09_resultados_mvp.md). Verificado. |

El p95 se calculó tomando la observación de rango 29 al ordenar las 30 repeticiones de cada operación. El ensayo mide el procesamiento local de la API y no estima la latencia de uso en terreno. El tiempo de recuperación corresponde a la restauración desde un volcado ya generado e incluye la comprobación de la integridad de los datos; no incluye la creación del respaldo.

### 4.4 Análisis crítico, limitaciones y amenazas a la validez
- La línea base real cubre combustible/operación; no cubre OT, repuestos ni viáticos detallados. Los módulos nuevos se validaron con datos semilla, lo que limita generalización histórica.
- La discrepancia DIESEL-CONS es observable, pero su causa (regla de negocio, periodo, tipo de costo) no se infiere sin validación del responsable AST.
- La comparación se limita a 15 casos y un operador. Excel se usó primero en computador y la PWA después en móvil. El cambio de dispositivo y el posible efecto de práctica impiden atribuir toda la diferencia a la PWA. El cronometraje terminó al completar el último campo, antes del guardado; no se informó una comprobación posterior de los registros. El intervalo solo refleja la variabilidad de las diferencias observadas.
- PWA no cubre offline total ni hardware nativo avanzado.
- Equipo de 1 persona limita alcance; por eso MVP está congelado.

### 4.5 Comparación medida con la línea base

Se analizaron los [15 pares reportados T1-02 a T1-16](../evidence/baseline_excel/cronometraje_excel_mvp.csv), equivalentes a 30 cronometrajes. Se excluyó el piloto T1-01 porque no se confirmó su comparabilidad con el [protocolo](../docs/08_ejecucion_mediciones.md). La consulta de totales (T2) queda fuera del OE5. Para cada par se restó el tiempo de la PWA al de Excel. Las diferencias variaron entre 47 y 55 s, con una desviación estándar muestral de 2,79 s. El IC del 95 % se calculó a partir de esas diferencias mediante la distribución *t* de Student (14 grados de libertad; National Institute of Standards and Technology [NIST], s. f.). La fórmula se documenta en el anexo C.

El lunes 14 de diciembre de 2026, el mismo operador de AST ingresó los mismos datos de carga en ambas herramientas para cada par, primero en Excel desde un computador y luego en la PWA desde su móvil. Otro administrador anotó los tiempos. En ambos casos, el cronometraje comenzó con los campos vacíos y terminó al completar el último campo. La [ficha del ensayo](../docs/08_ejecucion_mediciones.md#d-ficha-del-ensayo-realizado) no identifica la versión de la PWA utilizada ese día; `v1.0.0` es la referencia de la validación técnica.

La tabla 4.4 resume la comparación pareada de tiempos de llenado del ensayo OE5.

**Tabla 4.4. Comparación pareada del tiempo de llenado**

| Proceso | Pares analizados | Media Excel (s) | Media MVP (s) | Diferencia media (s) | IC del 95 % (s) |
|---|---:|---:|---:|---:|---:|
| Llenar los campos de una carga de combustible | 15 | 94,60 | 44,33 | 50,27 | 48,72 a 51,81 |

La figura 4.7 muestra ambos tiempos por caso: la PWA registró tiempos de llenado menores en los 15 pares analizados. El resultado se refiere al llenado de los campos en estos casos y no estima el ahorro mensual de AST; la tabla 4.4 entrega el resumen numérico pareado.

![Figura 4.7. Tiempos pareados del OE5, desde los campos vacíos hasta completar el último campo, sin incluir el guardado.](../evidence/figuras/tiempos-oe5.svg)

---

## Capítulo 5. Conclusiones

### 5.1 Síntesis de logros
- Las planillas de febrero y marzo de 2026 permitieron identificar problemas de completitud y conciliación de combustible en AST Transportes.
- Se implementaron los seis flujos del prototipo. La validación local respaldó los flujos y las reglas en los casos ensayados.
- En los 15 pares analizados, el llenado en la PWA en móvil tomó en promedio 50,27 s menos que en Excel en computador (IC del 95 %: 48,72 a 51,81 s). La comparación se limita a las condiciones del ensayo.

### 5.2 Aprendizajes de la práctica
- Contrastar el detalle de combustible con el consolidado permitió detectar diferencias entre hojas. Sin conocer la regla de cierre de AST, esa diferencia puede informarse, pero no permite identificar cuál importe es el oficial.
- Vincular requisitos y pruebas permitió verificar reglas que una captura no demuestra por sí sola. La prueba de doble resolución de un gasto, por ejemplo, comprueba que la API rechaza la segunda decisión.
- El ensayo mostró la importancia de delimitar qué se cronometra. Medir hasta el último campo permite comparar el llenado; para estimar el proceso completo habría que incluir el guardado y controlar el dispositivo y el orden de uso.

### 5.3 Trabajo futuro
1. En un ensayo posterior, medir también el guardado y usar el mismo dispositivo con orden alternado para distinguir mejor el efecto de la herramienta.
2. Incorporar carga de comprobantes y validación asistida (OCR) con revisión humana.  
3. Agregar sincronización offline parcial y alertas de mantenimiento por odómetro/horas.

---

## Nomenclatura
**Siglas e identificadores.** AC: actor; API: interfaz de programación de aplicaciones; AT: prueba de aceptación; BD: base de datos; CONS: hoja de consolidación; CSV: valores separados por coma; DoD: definición de terminado; F: flujo del MVP; IC: intervalo de confianza; JWT: JSON Web Token; MVP: producto mínimo viable; OE: objetivo específico; OG: objetivo general; OT: orden de trabajo; PPC: Práctica Profesional Controlada; PWA: aplicación web progresiva; RBAC: control de acceso basado en roles; RF: requisito funcional; RNF: requisito no funcional; VR: verificación técnica.

**Símbolos y unidades.** Σ: suma de valores; Δ: diferencia entre valores; p95: percentil 95; CLP: peso chileno; L: litro; CLP/L: pesos chilenos por litro; s: segundo; ms: milisegundo.

## Bibliografía
- AST Transportes. (2026). *Registros operativos de febrero y marzo de 2026* [Planillas internas; extractos seudonimizados en los anexos A y B].
- International Organization for Standardization. (2023). [*Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — Product quality model* (ISO/IEC 25010:2023)](https://www.iso.org/standard/78176.html).
- Johnson, A., Kurth, J., Kuehl, R., & Marti, M. (2018). [*Fleet management tools for local agencies* (MN/RC 2017RIC01)](https://rosap.ntl.bts.gov/view/dot/36421/dot_36421_DS1.pdf). Minnesota Local Road Research Board.
- MDN Web Docs. (s. f.). [*Progressive web apps*](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps).
- National Institute of Standards and Technology. (s. f.). [*Analysis of paired observations*](https://www.itl.nist.gov/div898/handbook/prc/section3/prc311.htm). *NIST/SEMATECH e-Handbook of Statistical Methods*, §7.3.1.1.
- Odoo. (s. f.). [*Fleet*](https://www.odoo.com/documentation/19.0/applications/hr/fleet.html). Documentación de Odoo 19.0.
- OWASP Foundation. (s. f.). [*OWASP Application Security Verification Standard*](https://owasp.org/www-project-application-security-verification-standard/).
- Panko, R. R. (1998). [What we know about spreadsheet errors](https://doi.org/10.4018/joeuc.1998040102). *Journal of End User Computing, 10*(2), 15–21.
- Sandhu, R. S., Coyne, E. J., Feinstein, H. L., & Youman, C. E. (1996). [Role-based access control models](https://doi.org/10.1109/2.485845). *Computer, 29*(2), 38–47.
- Schwaber, K., & Sutherland, J. (2020). [*The Scrum Guide*](https://scrumguides.org/scrum-guide.html).
- World Wide Web Consortium. (2026, 11 de diciembre). [*Service Workers*](https://www.w3.org/TR/2026/CRD-service-workers-20261211/) [Borrador de recomendación candidata].

## Anexos

Los archivos complementarios se incluyen en `Anexos_PPC_AST.zip`. Las rutas que se indican a continuación se cuentan desde la raíz del ZIP.

- **A. Línea base:** [resumen de métricas](../evidence/baseline_excel/resumen_metricas.md) y [tabla de extracción](../evidence/baseline_excel/resumen_metricas.csv) (`evidence/baseline_excel/`).
- **B. Datos de combustible:** [extracto DIESEL seudonimizado](../evidence/baseline_excel/diesel_anonimizado.csv) (`evidence/baseline_excel/diesel_anonimizado.csv`).
- **B2. Libro de marzo:** [planilla seudonimizada](../evidence/baseline_excel/OP_AST_MARZO_2026_ANONIMIZADO.xlsx) (`evidence/baseline_excel/OP_AST_MARZO_2026_ANONIMIZADO.xlsx`).
- **C. Ensayo de llenado:** [tiempos crudos y selección de los 15 pares](../evidence/baseline_excel/cronometraje_excel_mvp.csv) (`evidence/baseline_excel/cronometraje_excel_mvp.csv`) y [ficha del ensayo y protocolo](../docs/08_ejecucion_mediciones.md#d-ficha-del-ensayo-realizado) (`docs/08_ejecucion_mediciones.md`).
- **D. Especificación y trazabilidad:** [requisitos](../docs/05_requisitos.md) y [matriz RF/RNF/AT](../docs/06_matriz_trazabilidad.md) (`docs/`).
- **E. Evidencia funcional:** [catálogo de capturas](../evidence/capturas/README.md) (`evidence/capturas/README.md`), [reporte de navegador](../validation/browser.json), [pruebas de aceptación](../validation/pytest.xml), [cobertura](../validation/coverage.json) y [verificaciones técnicas](../validation/technical.json) (`validation/`).

### Anexo E. Vistas generales de las aplicaciones

Las figuras E.1 a E.4 permiten comparar la presentación de Trabajador y Administración en las dos resoluciones de la prueba de navegador. El catálogo del anexo incluye también las capturas por paso de combustible, gastos, compras, taller y reportes.

![Figura E.1. Trabajador en vista móvil de 360 × 800.](../evidence/capturas/trabajador-360.png)

![Figura E.2. Trabajador en vista de escritorio de 1366 × 768.](../evidence/capturas/trabajador-1366.png)

![Figura E.3. Administración en vista móvil de 360 × 800.](../evidence/capturas/admin-360.png)

![Figura E.4. Administración en vista de escritorio de 1366 × 768.](../evidence/capturas/admin-1366.png)
