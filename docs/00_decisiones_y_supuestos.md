# Decisiones y supuestos (congelados para PPC)

- **Modalidad:** Práctica Profesional Controlada (PPC). Equipo: 1 persona. Plazos: por definir.
- **Confirmaciones administrativas pendientes (no asumir en informe):** profesor guía/co-guía, comisión, fechas/entrega, formato de citación exigido.
- **Producto:** prototipo funcional de control operativo para AST Transportes (uso interno).
- **Alcance congelado (MVP, M=6 flujos):** F1 registrar carga combustible; F2 registrar viático/gasto; F3 registrar compra/precio real repuesto; F4 crear/asignar OT+tarea+objetivo diario; F5 mecánico actualiza estado/avance; F6 supervisor aprueba/rechaza y visualiza dashboard/exportación.
- **Fuera de alcance:** GPS tiempo real, OCR facturas, integración bancaria/SII/ERP, offline total, app nativa iOS/Android, multiempresa, nómina.
- **Arquitectura:** 2 PWA por rol (Trabajador: chofer/mecánico; Administración: supervisor/admin) + API REST + BD.
- **Datos:** base real FEB-MAR 2026 (DIESEL/CONS/servicios). Módulos sin base histórica (OT/repuestos/viáticos/objetivos) se justifican por dolor reportado y se validan con datos semilla/AT; no se afirma mejora histórica donde no hay línea base.
- **Privacidad:** publicar/reportar solo versión anonimizada (sin RUT, nombres, patentes/IDs directos). Fuente: “Registro operativo interno AST Transportes, OP AST FEB-MAR 2026, versión anonimizada”.
- **Libro anonimizado:** `evidence/baseline_excel/OP_AST_MARZO_2026_ANONIMIZADO.xlsx` generado por `scripts/anonymize_excel_march.py`; seudónimos deterministas, sin mapa original en la entrega.
- **Repositorio:** https://github.com/Avzix/AST---PI.git (evidencia de autoría/versión por commits/tags).
