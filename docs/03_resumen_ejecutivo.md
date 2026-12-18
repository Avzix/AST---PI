# Resumen ejecutivo (borrador D1 — completar cifras finales al cerrar medición/AT)

**Problema y contexto.** AST Transportes gestiona gastos operativos de su flota y taller (combustible, peajes/viáticos, compras de repuestos y coordinación de trabajos mecánicos) mediante planillas Excel. Esto limita a administradores y supervisores para ingresar, controlar y analizar información por vehículo, chofer y período, generando conciliaciones manuales, campos incompletos y baja trazabilidad. La línea base de febrero–marzo 2026 (registro operativo interno AST, versión anonimizada) contabiliza 37 cargas de combustible (13.553,78 L; $13.544.108 CLP) y evidencia 100% de RUT proveedor vacío en DIESEL y diferencias de conciliación DIESEL vs CONS.DIESEL REAL (Δ +$1.237.397, +34,62% feb; Δ +$1.178.616, +15,60% mar; base CONS), además de ausencia de campos de comprobante/odómetro/chofer.

**Afectados.** Administrador/supervisor de flota y taller (control y análisis), choferes (registro de combustible/viáticos) y mecánicos (registro/seguimiento de OT y objetivos diarios).

**Aporte / artefacto.** Prototipo interno con dos PWA por rol (Trabajador: chofer/mecánico; Administración: supervisor/admin) y una API REST. Cubre F1 combustible, F2 viáticos, F3 compras, F4 OT y asignación, F5 avance de taller y F6 aprobación y reportes. Tecnologías: React/Vite, FastAPI, SQLite, JWT con control por rol y pytest.

**Resultados verificables (condición).** 28/28 pruebas aprobadas sobre 160 registros operativos iniciales (37 cargas seudonimizadas y 123 filas sintéticas), con 91,77% de cobertura de líneas en backend. Se denegaron 12/12 intentos de acceso sin permiso; se verificaron 104/104 eventos de auditoría esperados. F1–F6 se completaron en navegador en 360×800 y 1366×768. Pendiente cronometraje comparativo K=30; aún no se concluye mejora operativa. Véase `docs/09_resultados_mvp.md`.

**Conclusión (acotada).** El prototipo demuestra viabilidad técnica para centralizar registro, control por rol y trazabilidad de gastos/OT en el alcance MVP definido; los resultados no se generalizan fuera del dataset y condiciones de prueba descritas.
