# Resultados de la validación local del MVP

El prototipo implementa los seis flujos en dos PWA React/Vite y una API FastAPI sobre SQLite. `ast_mobile` fue una referencia funcional. Las cuentas de demostración se crean con la semilla. El comprobante es un folio o una referencia de texto y el objetivo diario se guarda con la tarea. El tablero muestra un total global de compras por mes; el CSV solo contiene combustible, gastos y órdenes, filtrables por mes y vehículo.

## Resultados y condición de prueba

| Evidencia | Resultado observado |
|---|---|
| `validation/pytest.xml` | 28/28 pruebas de aceptación: 18 funcionales, 6 negativas y 4 grupos de seguridad con 12 intentos denegados. Base inicial: 37 cargas seudonimizadas y 123 filas de operación sintéticas. |
| `validation/coverage.json` | 91,46 % de cobertura de líneas de `backend` (289 de 316). |
| VR-01 · `validation/technical.json` | 104/104 eventos críticos esperados con actor, instante y valores antes/después en los casos ensayados. |
| VR-02 · `validation/technical.json` | p95 en ms: login 220,84; listar cargas 5,34; registrar gasto 7,45; aprobar 7,21; resumen 6,93. TestClient local sin red, 500 registros operativos iniciales y 30 repeticiones por operación. |
| VR-03 · `validation/technical.json` | Restauración de volcado SQL en 0,023 s; sin pérdida de registros en la base ensayada e integridad SQLite correcta. |
| VR-04 · `validation/browser.json`, `evidence/capturas/` | F1–F6 en Chrome a 360×800 y 1366×768. Incluye descarga CSV. Es una prueba funcional en viewports emulados, no una evaluación con usuarios de AST. |
| VR-05 · `README.md`, `docs/RUNBOOK.md` | Se verificaron las instrucciones desde un clon limpio de `v1.0.0` (`82101fc`) y se consultó el tag por HTTPS sin credenciales de Git. |
| VR-06 / VR-07 · `validation/technical.json` | Corrección de precio restringida a ADM y transiciones verificadas en los escenarios ejecutados. |

## Comparación del tiempo de llenado

La línea base estática de marzo se reproduce en el prototipo: 22 cargas, 8.291 L y $8.732.697 en registros DIESEL.

La comparación del tiempo de llenado usa los [15 pares reportados T1-02 a T1-16](../evidence/baseline_excel/cronometraje_excel_mvp.csv): media de 94,60 s en Excel y 44,33 s en la PWA; diferencia media pareada de 50,27 s (IC del 95 %: 48,72 a 51,81 s, t de Student). El piloto T1-01 se excluyó por comparabilidad no confirmada. La consulta de totales queda fuera del OE5. Según la [ficha del ensayo](08_ejecucion_mediciones.md#d-ficha-del-ensayo-realizado), el mismo operador ingresó los mismos datos por par, primero en Excel en computador y después en la PWA en móvil; otro administrador anotó los tiempos. Se midió desde que los campos estaban vacíos hasta completar el último campo. La estimación no aísla el efecto de la herramienta.

Las evidencias de Trabajador y Administración corresponden a una validación local con las pruebas y scripts del proyecto.
