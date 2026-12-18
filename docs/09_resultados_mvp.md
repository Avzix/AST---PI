# Resultados de la validación local del MVP

El prototipo implementa los seis flujos en dos PWA React/Vite y una API FastAPI sobre SQLite. `ast_mobile` fue referencia funcional; la implementación está en `backend/` y `ui/`. Las cuentas de demostración se crean por semilla. Los comprobantes se registran por referencia textual, el objetivo diario se guarda con la tarea y las compras se reportan globalmente por mes (sin asignación a un vehículo).

## Resultados y condición de prueba

| Evidencia | Resultado observado |
|---|---|
| `validation/pytest.xml` | 28/28 pruebas de aceptación: 18 funcionales, 6 negativas y 4 grupos de seguridad con 12 intentos denegados. Base inicial: 37 cargas seudonimizadas y 123 filas de operación sintéticas. |
| `validation/coverage.json` | 91,77% de cobertura de líneas de `backend`. |
| VR-01 · `validation/technical.json` | 104/104 eventos críticos esperados con actor, instante y valores antes/después en los casos ensayados. |
| VR-02 · `validation/technical.json` | p95 en ms: login 220,84; listar cargas 5,34; registrar gasto 7,45; aprobar 7,21; resumen 6,93. TestClient local sin red, 500 registros operativos iniciales y 30 repeticiones por operación. |
| VR-03 · `validation/technical.json` | Restauración de volcado SQL en 0,023 s; sin pérdida de registros en la base ensayada e integridad SQLite correcta. |
| VR-04 · `validation/browser.json`, `evidence/capturas/` | F1–F6 en Chrome a 360×800 y 1366×768. Incluye descarga CSV. Es una prueba funcional en viewports emulados, no una evaluación con usuarios de AST. |
| VR-05 · `README.md`, `docs/RUNBOOK.md` | La versión de referencia para repetir la instalación, compilación y pruebas es `v1.0.0`. La comisión debe tener acceso al repositorio. |
| VR-06 / VR-07 · `validation/technical.json` | Corrección de precio restringida a ADM y transiciones verificadas en los escenarios ejecutados. |

## Comparación operativa: pendiente

La línea base estática de marzo se reproduce en el prototipo: 22 cargas, 8.291 L y $8.732.697 en registros DIESEL. Eso no mide una mejora de tiempo. Falta ejecutar K=30 en ambas herramientas con el mismo operador, datos y criterio de corrección. Para T2, use un costo definido de antemano (por ejemplo, suma de `TOTAL` de `DIESEL` por vehículo y mes) y el mismo criterio en ambas herramientas. Si se exige comparar con el costo `REAL` de `CONS`, documente antes la regla con AST: no se debe equiparar esa cifra a la suma de `TOTAL`.

Para el informe final también quedan el acta de AST, la documentación formal y la confirmación del acceso de la comisión. La validación actual es local y no evidencia un despliegue productivo ni uso de WEBFORGE_12P durante la ejecución de las pruebas.
