# Resumen ejecutivo

**Problema y contexto.** AST Transportes registra combustible, peajes e ingresos de su flota en Excel. Los libros analizados no incluyen registros estructurados de viáticos, compras de repuestos ni órdenes de trabajo. La línea base de febrero y marzo de 2026 contiene 37 cargas de combustible (13.552,78 L y $13.544.108 CLP). La hoja `DIESEL` registra folios, pero no odómetro ni chofer, y las 37 cargas tienen el RUT del proveedor vacío. Frente a `CONS.DIESEL REAL`, la suma de `DIESEL.TOTAL` es superior en $1.237.397 en febrero (34,62 %) y $1.178.616 en marzo (15,60 %).

**Afectados.** Administrador/supervisor de flota y taller (control y análisis), choferes (registro de combustible/viáticos) y mecánicos (registro/seguimiento de OT y objetivos diarios).

**Aporte / artefacto.** Prototipo interno con dos PWA por rol (Trabajador: chofer/mecánico; Administración: supervisor/admin) y una API REST. Cubre F1 combustible, F2 viáticos, F3 compras, F4 OT y asignación, F5 avance de taller y F6 aprobación y reportes. Tecnologías: React/Vite, FastAPI, SQLite, JWT con control por rol y pytest.

**Resultados verificables (condición).** 28/28 pruebas aprobadas sobre 160 registros operativos iniciales (37 cargas seudonimizadas y 123 filas sintéticas), con 91,46 % de cobertura de líneas en backend. Se denegaron 12/12 intentos de acceso sin permiso; se verificaron 104/104 eventos de auditoría esperados. F1–F6 se completaron en navegador en 360×800 y 1366×768. En los 15 pares, el llenado de los campos de combustible tomó en promedio 50,27 s menos en la PWA en móvil que en Excel en computador (IC del 95 %: 48,72 a 51,81 s). El cambio de dispositivo y el orden fijo impiden aislar el efecto de la herramienta. Véase [resultados](09_resultados_mvp.md).

**Conclusión (acotada).** El prototipo demuestra viabilidad técnica para centralizar registro, control por rol y trazabilidad de gastos/OT en el alcance MVP definido; los resultados no se generalizan fuera del dataset y condiciones de prueba descritas.
