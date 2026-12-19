# Línea base Excel AST Transportes (medición reproducible)

Fuente: OP AST FEBRERO 2026.xlsx, OP AST MARZO 2026.xlsx (registro operativo interno, versión de trabajo; usar copia anonimizada para entrega).
Generado por: `scripts/measure_excel_baseline.py`

## OP AST FEBRERO 2026.xlsx

- SHA256: `34daf6bc26b8f4836de61c6daed2d4de8453ff8b8890175a0cd8ff0ce016fe05`
- Hojas (7): INTER, MB ACTROS, MB NARANJO, CONS, DIESEL, TARIFAS, NODOS
- DIESEL: 15 registros, 5261.78 L, $ 4,811,411 CLP, costo/L prom $ 914.41
- RUT vacío: 15/15 (100.0%) | folios duplicados: 0
- CONS ingreso total: $ 14,563,370 | CONS diesel real: $ 3,574,014
- Delta (ΣDIESEL.TOTAL - CONS.DIESEL REAL): $ 1,237,397 (34.62%)
- Por equipo:
  - EQ-7D8C: 8 cargas, 3024.79 L, $ 2,770,050
  - EQ-0E1A: 4 cargas, 1560.36 L, $ 1,423,053
  - EQ-A601: 3 cargas, 676.63 L, $ 618,308

## OP AST MARZO 2026.xlsx

- SHA256: `64c0efdc6fbcdc089a8c3f864ef479965e686506859a822b72fd7e48548f2fd1`
- Hojas (8): INTER, MB ACTROS, MB NARANJO, DIESEL, CONS, TARIFAS, NODOS, Resumen Tesoro
- DIESEL: 22 registros, 8291.0 L, $ 8,732,697 CLP, costo/L prom $ 1053.27
- RUT vacío: 22/22 (100.0%) | folios duplicados: 0
- CONS ingreso total: $ 19,785,360 | CONS diesel real: $ 7,554,081
- Delta (ΣDIESEL.TOTAL - CONS.DIESEL REAL): $ 1,178,616 (15.6%)
- Por equipo:
  - EQ-7D8C: 11 cargas, 4043.0 L, $ 4,236,806
  - EQ-0E1A: 8 cargas, 3514.0 L, $ 3,817,264
  - EQ-A601: 2 cargas, 404.0 L, $ 372,369
  - EQ-530B: 1 cargas, 330.0 L, $ 306,258

## Observaciones de calidad (evidencia D2/D6)
- RUT proveedor ausente en 100% registros DIESEL.
- La hoja DIESEL contiene el campo FOLIO; no incluye odómetro ni chofer.
- Diferencia entre suma DIESEL y CONS.DIESEL REAL (Feb 34,62%; Mar 15,60%): requiere regla de negocio/conciliación (no asumir causa).
- CONS de marzo titula "AST TRANSPORTES MARZO 2025" (inconsistencia de periodo).
- No hay hojas de OT mecánica, repuestos/precio real ni viáticos detallados: módulos nuevos se validan con datos semilla + AT.
