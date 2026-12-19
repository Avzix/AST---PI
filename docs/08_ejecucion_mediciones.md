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

## B. Protocolo de referencia para un ensayo pareado

Este diseño contempla medir hasta el guardado. La ficha de la sección D describe las condiciones efectivas del ensayo y es la referencia para interpretar los resultados del informe.
1. Preparar 15 cargas distintas con datos equivalentes y seudonimizados. Usar una copia de trabajo del Excel y una base de prueba del MVP. Preparar odómetro y referencia ficticios donde sean obligatorios y documentar qué campos exige solo una herramienta.
2. Usar el mismo operador y dispositivo para ambos registros de cada caso. Alternar el orden Excel–MVP y MVP–Excel entre casos para reducir el efecto de práctica; anotar el orden real. Mantener el libro abierto en `DIESEL` y la sesión del MVP ya iniciada en combustible. Entregar al operador la misma ficha antes de cada ejecución.
3. **Inicio:** al iniciar el ingreso en la fila nueva o el formulario vacío, ya abiertos. **Fin:** al guardar el registro o recibir la confirmación de guardado. El tiempo incluye correcciones hechas antes de guardar y excluye el inicio de sesión y la navegación previa.
4. Usar una fila por caso en la [plantilla de 15 pares](../evidence/baseline_excel/plantilla_comparacion_k15.csv). Anotar ambos tiempos en segundos y verificar después si el registro guardado coincide con los datos de la ficha en los campos compartidos. Registrar errores, interrupciones o intentos sin guardado en observaciones. Conservar los datos crudos; documentar los pares incompletos por separado y no imputar tiempos ni descartar casos por su duración.
5. Contar el piloto entre los 15 solo si se puede documentar que cumple el protocolo de comparabilidad; de lo contrario, dejarlo como antecedente y medir los 15 casos. La consulta de totales queda fuera del ensayo.

## C. Análisis e informe
- Calcular por par `d = segundos_excel − segundos_mvp`. Reportar el número efectivo de pares completos, la media de cada herramienta y la media de `d` en segundos. Una diferencia positiva indica menor tiempo en el MVP.
- Reportar el IC del 95 % de la diferencia media mediante t de Student para datos pareados ([NIST, §7.3.1.1](https://www.itl.nist.gov/div898/handbook/prc/section3/prc311.htm)): `media(d) ± t(0,975; n−1) × s(d)/√n`, donde `s(d)` es la desviación estándar muestral de las diferencias. Para los 15 pares incluidos, el valor crítico es 2,1448 y `s(d)` es 2,7894 s. Revisar si hay asimetría marcada o valores extremos y aclarar su efecto. Si se comprobó el guardado, informar por separado los registros incorrectos por herramienta. Si el intervalo incluye cero, no afirmar una reducción concluyente.
- Limitar la interpretación al operador y a las condiciones ensayadas. El p95 técnico de RNF-04 (30 repeticiones × 5 operaciones, `validation/technical.json`) es independiente del cronometraje humano.

## D. Ficha del ensayo realizado

| Campo | Registro |
|---|---|
| Fecha | Lunes 14 de diciembre de 2026 |
| Versión de la PWA | No registrada en el cronometraje; `v1.0.0` identifica la versión de referencia para la validación técnica |
| Operador | El mismo operador de AST en ambas herramientas |
| Registro de tiempos | Otro administrador anotó los tiempos |
| Orden y dispositivos | Primero Excel en un computador, luego la PWA desde su móvil |
| Datos de entrada | Los mismos datos de carga en ambas herramientas para cada par |
| Alcance | 15 pares de registro de combustible (T1-02 a T1-16); [tiempos crudos y exclusiones](../evidence/baseline_excel/cronometraje_excel_mvp.csv) |
| Inicio y fin efectivos del cronometraje | En ambas herramientas, comenzó con los campos de carga vacíos y terminó al completar el último campo, antes del guardado |
| Verificación de los registros guardados | No informada |

El ensayo se apartó del diseño previsto en la sección B: los dispositivos fueron distintos, el orden fue fijo y se midió el llenado hasta completar el último campo. La diferencia observada corresponde al tiempo de llenado en la combinación de herramienta, dispositivo y orden; no permite aislar el efecto de la PWA. El intervalo de confianza cuantifica la variabilidad de las diferencias registradas, pero no corrige esas limitaciones.
