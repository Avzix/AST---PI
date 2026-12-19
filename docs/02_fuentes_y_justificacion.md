# Fuentes y justificación tecnológica

## Fuentes utilizadas en el informe

Las referencias completas están en la [bibliografía del informe](../Entregable/Informe_PPC_AST_borrador%20version1.0.md#bibliografía).

| Sección | Fuente y uso |
|---|---|
| §§1.1 y 2.1 | Las planillas de AST respaldan la línea base; los anexos A–B2 contienen las métricas y los extractos seudonimizados. Johnson et al. (2018) aportan contexto sobre registro de costos de flota y Panko (1998) documenta el riesgo general de errores en planillas. Ninguna de estas fuentes establece la causa de las diferencias observadas en AST. |
| §2.2 | MDN Web Docs y W3C explican las PWA y los *service workers*. La instalación depende del navegador y el prototipo requiere conexión para operar. Sandhu et al. (1996) fundamentan el modelo de roles. ISO/IEC 25010:2023 y OWASP ASVS orientan la descripción de calidad y controles; el proyecto no se presenta como certificado bajo esos marcos. |
| §2.3 | La documentación de Odoo Fleet 19.0 se usa para la comparación de funcionalidades. |
| §3.1 | La Guía de Scrum (Schwaber y Sutherland, 2020) respalda el enfoque iterativo adaptado a la práctica individual. |
| §4.5 y anexo C | NIST, *Analysis of paired observations*, respalda el tratamiento estadístico por diferencias pareadas. Los números provienen del cronometraje reportado en el anexo C. |

## Comparación de alternativas (D3.2)

La matriz de referencia está en la [sección 2.3 del informe](../Entregable/Informe_PPC_AST_borrador%20version1.0.md#23-comparación-de-alternativas). Compara registro de combustible, seguimiento del taller, permisos y trazabilidad a partir de la [línea base de Excel](../evidence/baseline_excel/resumen_metricas.md), la [documentación de Odoo Fleet 19.0](https://www.odoo.com/documentation/19.0/applications/hr/fleet.html) y los [requisitos del MVP](05_requisitos.md). La comparación con aplicaciones nativas se trata como decisión de arquitectura (§2.4). No se estimaron precios ni se probó Odoo.

## Justificación tecnológica (decisión + alternativa + requisito)

| Decisión | Alternativa descartada | Requisito que la justifica |
|---|---|---|
| PWA (React + Vite) | App nativa (Kotlin/Swift) / Flutter | RNF-06 usabilidad móvil+PC, 1 codebase, despliegue rápido; MVP no requiere GPS background/offline total/push nativa |
| API REST (FastAPI) | API con Django REST Framework | Validación de entradas con esquemas y reglas del servidor (RNF-03). |
| SQLite para el prototipo | PostgreSQL (servidor separado) | Entorno local reproducible sin servidor de BD independiente (RNF-08). No se evaluó concurrencia productiva. |
| JWT + RBAC | Usuario único/planilla compartida | RNF-01 control de acceso por rol; dolor de control por perfiles |
| Auditoría de eventos | Sin log | RNF-02 trazabilidad de cambios/aprobaciones |
| OpenAPI + pytest + scripts | Pruebas manuales ad-hoc | D5.4/D6.3 reproducibilidad y evidencia de aceptación |
| Git, pruebas y scripts del proyecto | Archivos sin versionar y comprobaciones solo manuales | Tag de la versión evaluada e instrucciones de validación reproducibles (RNF-08, D5.4). |
