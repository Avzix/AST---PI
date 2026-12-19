# AST Transportes — Contexto y pendientes de entrega

**Última actualización:** 18 de diciembre de 2026.

**Objetivo:** cerrar el informe PPC y respaldar cada afirmación con evidencia verificable según la [rúbrica v2.1](Criterios/RubricaMD.md).

## Estado verificado

- **MVP publicado:** [AST---PI v1.0.0](https://github.com/Avzix/AST---PI/tree/v1.0.0), commit `82101fc`. Incluye las PWA Trabajador y Administración, una API FastAPI y SQLite. Cubre F1–F6: combustible, gastos, compras, órdenes de trabajo, avance de tareas y aprobación/reportes. `ast_mobile` se usó como referencia funcional.
- **Datos de demostración:** 37 cargas históricas seudonimizadas extraídas de `DIESEL` (15 de febrero y 22 de marzo de 2026) y 123 registros sintéticos (41 gastos, 41 órdenes y 41 tareas). Los Excel originales no forman parte del repositorio de entrega.
- **Validación técnica:** 28/28 pruebas de aceptación, 91,46 % de cobertura de líneas del backend, 12/12 intentos sin permiso denegados y 104/104 eventos de auditoría esperados registrados. Los seis flujos se probaron en Chrome a 360×800 y 1366×768. Ver [resultados y condiciones de prueba](docs/09_resultados_mvp.md).
- **Reproducibilidad:** el [README para el docente](https://github.com/Avzix/AST---PI/blob/v1.0.0/README.md#pruebas-para-el-docente) se comprobó desde un clon limpio. Se verificó el acceso Git a `v1.0.0` sin credenciales.
- **Informe y Gantt:** la Tabla 3.2 del informe distingue el cronometraje informado el 14 de diciembre, los hitos técnicos versionados del 17–18 y la ventana de cierre propuesta del 21–27. No hay fecha oficial de entrega confirmada.

## Comparación Excel–MVP

El piloto T1-01 (**97 s en Excel y 47 s en el MVP**) quedó fuera del cálculo por comparabilidad no confirmada. Se conservó junto a los demás tiempos en el [registro crudo](evidence/baseline_excel/cronometraje_excel_mvp.csv).

El informe analiza **15 pares de tiempos de llenado de campos de combustible** (T1-02 a T1-16): 94,60 s de media en Excel y 44,33 s en la PWA, con una diferencia media pareada de **50,27 s** (IC del 95 %: 48,72 a 51,81 s). La [ficha del ensayo](docs/08_ejecucion_mediciones.md#d-ficha-del-ensayo-realizado) documenta los roles, el uso de los mismos datos y la secuencia Excel en computador → PWA en móvil. Se midió desde los campos vacíos hasta completar el último campo; el guardado y la consulta de totales quedan fuera del OE5.

## Pendientes para aspirar a la calificación máxima

| Prioridad | Pendiente | Evidencia de cierre |
|---|---|---|
| 1 | Reforzar, si hay datos, la justificación del impacto (D2). | Una confirmación del administrador sobre el tiempo o retrabajo del cierre y qué cifra se usa cuando `DIESEL` y `CONS` difieren. El impacto en horas no está cuantificado. |

## Mejora del MVP acordada, aún no implementada

Agregar en **Administración → Reportes** la **Diferencia de conciliación (CLP)**: `Σ DIESEL.TOTAL − CONS.DIESEL REAL`. Es una comparación histórica de flota: las cargas nuevas no alteran la línea base. Diferencias esperadas: **+$1.237.397** en febrero y **+$1.178.616** en marzo de 2026. Mostrar los tres valores y usar «No disponible» al filtrar por vehículo o si no existe una referencia comparable de `CONS`. La diferencia no implica un pago pendiente.

## Dónde retomar

- [Informe principal](Entregable/Informe_PPC_AST_borrador%20version1.0.md)
- [Checklist de la rúbrica](docs/01_rubrica_checklist.md)
- [Matriz de trazabilidad](docs/06_matriz_trazabilidad.md)
- [Bitácora y Gantt](docs/07_metodologia_y_plan.md)
- [Guía de ejecución](docs/RUNBOOK.md)

La [lista de verificación](docs/01_rubrica_checklist.md) reúne las referencias a la evidencia.
