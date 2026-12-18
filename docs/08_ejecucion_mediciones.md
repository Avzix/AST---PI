# Cómo ejecutar mediciones (base y comparación)

## A. Ya ejecutado (línea base estática)
```bash
python3 scripts/measure_excel_baseline.py
```
Genera:
- `evidence/baseline_excel/resumen_metricas.json` (máquina)
- `evidence/baseline_excel/resumen_metricas.csv` (tabla)
- `evidence/baseline_excel/resumen_metricas.md` (informe)
- `evidence/baseline_excel/diesel_anonimizado.csv` (dataset anonimizado DIESEL)

## B. Medición operativa Excel (pendiente, tú la ejecutas)
1. Abrir `evidence/baseline_excel/plantilla_medicion_k30.csv`.
2. Cronometrar K=30:
   - T1 (15): registrar carga combustible en Excel (inicio=abrir fila/formulario, fin=total guardado).
   - T2 (15): consolidar combustible mensual. Inicio: libro abierto, hoja inicial fija, caso visible y filtros borrados. Fin: anotar el resultado en CLP (`TOTAL`) o litros (`LT`) según el caso. En el sistema: sesión de supervisor iniciada, módulo Reportes abierto y filtros iniciales fijos.
3. Registrar segundos, errores, campos faltantes, retrabajo.
4. Calcular media/p50/p95 por tarea y global.

## C. Medición en sistema (MVP disponible)
- Repetir las mismas K=30 operaciones con el conjunto importado según `docs/RUNBOOK.md`. Usar bases iniciales separadas para T1 y T2; las altas de T1 no deben cambiar los totales de T2.
- Para T1, preparar de antemano datos equivalentes con odómetro y referencia ficticios; distinguir los campos que cada herramienta no admite. Para T2, usar el mismo criterio en el XLSX y el tablero: suma de las cargas en la hoja `DIESEL`. No mezclar `CONS.DIESEL REAL` ni TAG. Preparar los resultados esperados antes del ensayo, sin mostrarlos al operador.
- Usar `evidence/baseline_excel/plantilla_comparacion_k30.csv` (duplicar filas por medio).
- El p95 técnico de RNF-04 ya se midió con 30 repeticiones × 5 operaciones (`validation/technical.json`). Es independiente del cronometraje humano.

## D. Reglas de validez
- Misma definición inicio/fin antes y después.
- Mismo operador y datos equivalentes.
- Anonimizar datos reales.
- No borrar mediciones crudas; agregar resumen aparte.
- Para `n=15` por tarea, registrar una réplica o reportar un intervalo de confianza y explicar el método.
