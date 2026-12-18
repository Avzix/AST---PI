# Fuentes y justificación tecnológica (borrador D3)

## Fuentes base (verificar cita final / formato exigido)

### Problema y contexto (gestión flota, Excel, control operativo)
1. Tavares, F. M. B. (2020). *Design and Implementation of Fleet Management Control and Performance Measurement System* (Master’s dissertation, Universidade do Porto). https://repositorio-aberto.up.pt/bitstream/10216/132683/2/410623.pdf  
   - Uso en informe: evidencia de uso de planillas Excel para control de flota/costos, proceso manual y necesidad de control de mantenimiento/combustible/costos.
2. Minnesota Local Technical Assistance Program / MnDOT (2018). *Fleet Management Tools for Local Agencies*. https://rosap.ntl.bts.gov/view/dot/36421/dot_36421_DS1.pdf  
   - Uso: Excel común en flotas pequeñas; limitaciones (errores, escalabilidad, trazabilidad) y necesidad de control de combustible/mantenimiento/costos ciclo de vida.
3. PlanSmith (2026). *Fleet management in Excel... where it breaks...* https://plansmith.io/blog/fleet-management-in-excel  
   - Uso (fuente práctica, complementar con 1-2): riesgos de planillas (datos tardíos, errores, costos dispersos). Preferir también fuente académica/técnica equivalente.
4. Registro operativo interno AST Transportes (2026). *OP AST FEBRERO 2026.xlsx; OP AST MARZO 2026.xlsx* (versión anonimizada).  
   - Uso: línea base cuantitativa del caso (cargas, litros, totales, discrepancias de conciliación).

### Calidad de software y requisitos
5. ISO/IEC 25010:2023. *Systems and software engineering — SQuaRE — Product quality model*. ISO. https://www.iso.org/standard/78176.html  
   - Uso: marco de RNF (adecuación funcional, rendimiento, seguridad, mantenibilidad, fiabilidad, usabilidad/interacción).
6. ISO/IEC/IEEE 29148:2018. *Requirements engineering*. https://www.iso.org/standard/72089.html  
   - Uso: especificación verificable de RF/RNF y criterios de aceptación.

### Seguridad y control de acceso
7. Sandhu, R., Coyne, E. J., Feinstein, H. L., & Youman, C. E. (1996). Role-Based Access Control Models. *IEEE Computer, 29*(2), 38-47. https://doi.org/10.1109/2.485845 (ref. NIST RBAC: https://csrc.nist.gov/projects/role-based-access-control)  
   - Uso: fundamento RBAC (AC-CHO/MEC/SUP/ADM).
8. OWASP Foundation. *OWASP ASVS*. https://owasp.org/www-project-application-security-verification-standard/  
   - Uso: controles de validación, autenticación, control de acceso, logging/auditoría (nivel apropiado al alcance).
9. OWASP Foundation. *OWASP Top 10*. https://owasp.org/www-project-top-ten/  
   - Uso: riesgos web a mitigar en API/PWA.

### Tecnología PWA / web
10. W3C (2022). *Service Workers*. https://www.w3.org/TR/service-workers/  
11. MDN Web Docs. *Progressive web apps*. https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps  
12. web.dev. *Progressive Web Apps*. https://web.dev/explore/progressive-web-apps  
   - Uso: justificar PWA instalable/offline parcial, alcance móvil sin app nativa.

### Implementación (docs oficiales; complementar con fuentes académicas en D3)
13. FastAPI. https://fastapi.tiangolo.com/
14. PostgreSQL. https://www.postgresql.org/docs/
15. React. https://react.dev/
16. Python sqlite3. https://docs.python.org/3/library/sqlite3.html

### Metodología
17. Schwaber, K., & Sutherland, J. (2020). *The Scrum Guide*. https://scrumguides.org/  
   - Uso: marco iterativo liviano (sprints, backlog, revisión, incremento) adaptado a PPC individual.

## Matriz comparativa (borrador, NO autocalificar solución)

| Criterio | Excel actual (base) | ERP/Flota comercial | App nativa a medida | Propuesta (PWA+API+BD) |
|---|---|---|---|---|
| Costo/licencia inicial | Bajo (ya disponible) | Medio/alto (licencia/suscripción) [citar] | Alto (2 plataformas) [citar] | Bajo/medio (desarrollo propio) |
| Ajuste a proceso AST | Medio (manual) | Variable, requiere parametrización [citar] | Alto | Alto (diseñado para F1–F6) |
| Control por rol (RBAC) | Bajo (archivo compartido) | Alto [citar] | Alto | **Meta:** RBAC por AC-CHO/MEC/SUP/ADM (validar AT) |
| Trazabilidad/auditoría | Baja (edición libre) | Alta [citar] | Alta | **Meta:** auditoría de eventos críticos (validar AT) |
| Registro móvil en terreno | Bajo | Medio/alto | Alto | **Meta:** PWA responsive instalable (validar) |
| Tiempo de despliegue PPC (1 persona) | N/A | Depende adquisición | Alto | **Meta:** viable por MVP congelado |
| Offline total / hardware | No | Depende | Sí | Limitado (PWA; fuera de alcance offline total) |
| Fuente | datos locales AST | ficha proveedor | literatura/práctica | especificación del proyecto |

*Regla D3.2/T5:* la columna “Propuesta” debe quedar como meta/alcance a verificar, no como ventaja comprobada sin medición. Cada celda con afirmación externa requiere cita.

## Justificación tecnológica (decisión + alternativa + requisito)

| Decisión | Alternativa descartada | Requisito que la justifica |
|---|---|---|
| PWA (React + Vite) | App nativa (Kotlin/Swift) / Flutter | RNF-06 usabilidad móvil+PC, 1 codebase, despliegue rápido; MVP no requiere GPS background/offline total/push nativa |
| API REST (FastAPI) | Django monolítico; Node/Nest | RF/RNF-03 validación y contratos claros; rapidez de implementación/pruebas en PPC |
| SQLite para el prototipo | PostgreSQL (servidor separado); Excel como sistema | Integridad transaccional y reportes F1–F6; entorno local reproducible sin servidor de BD independiente. No se evaluó concurrencia productiva. |
| JWT + RBAC | Usuario único/planilla compartida | RNF-01 control de acceso por rol; dolor de control por perfiles |
| Auditoría de eventos | Sin log | RNF-02 trazabilidad de cambios/aprobaciones |
| OpenAPI + pytest + scripts | Pruebas manuales ad-hoc | D5.4/D6.3 reproducibilidad y evidencia de aceptación |
| GitHub + WEBFORGE_12P artefactos | Carpeta sin versiones | T7 autoría/versionado; D4 trazabilidad de decisiones/evidencia |
