# Guía para Estudiantes: Cómo se revisa y califica tu informe

**Rúbrica v2.1 para informes finales, prácticas y proyectos de Ingeniería Civil Informática:** qué se mide, cuánto pesa cada parte, qué limita tu puntaje y cómo recuperar puntos.

* **Institución:** Universidad de La Frontera (Temuco, Chile) — *Itinerarium Mentis ad Veritatem*
* **Unidad:** Departamento de Ciencias de la Computación e Informática, Facultad de Ingeniería y Ciencias
* **Autor:** Mg. Jorge Díaz Villegas, DCI-UFRO
* **Fecha:** Temuco, octubre de 2026 (Rúbrica v2.1)

---

## Contenido

1. [Cómo se revisa y se calcula la nota](#1-cómo-se-revisa-y-se-calcula-la-nota)
2. [Qué se mide (D1 a D4)](#2-qué-se-mide-1-de-2-problema-fundamentos-y-método)
3. [Qué se mide (D5 a D8)](#3-qué-se-mide-2-de-2-desarrollo-resultados-y-consistencia)
4. [Qué limita tu puntaje: topes y penalizaciones](#4-qué-limita-tu-puntaje-topes-y-penalizaciones)
5. [Antes de entregar](#5-antes-de-entregar)

### Resumen de estructura y ponderación
* **31** subcriterios en 8 dimensiones, puntuados de 0 a 100 sobre un total de 100 puntos.
* **54%** del puntaje está en el desarrollo técnico (D5) y en los resultados validados (D6).
* **8 puntos** es el castigo máximo por integridad de fuentes (5 pts) y forma (3 pts).

---

## 1. Cómo se revisa y se calcula la nota

**Se califica lo que tu informe demuestra.** La revisión no premia la extensión ni el formato: busca en el documento la evidencia de cada subcriterio. Lo que no está escrito, no se puede verificar o no tiene respaldo, no suma. Cada descuento llega con la acción concreta para recuperarlo.

* **100** puntos repartidos en 31 subcriterios; no hay normalización.
* **54** puntos en desarrollo técnico (D5) y resultados validados (D6).
* **8** puntos de castigo como máximo: integridad 5 y forma 3.
* **5** prioridades de mejora con los puntos que recupera cada una.

### 1.1 El proceso de revisión

1. **Lectura completa** del informe antes de puntuar, para que las primeras páginas no fijen la nota.
2. **Barrido automático** de texto duplicado, citas sin entrada en la bibliografía, entradas nunca citadas, texto cortado en el margen y erratas. Cada hallazgo se confirma a mano antes de usarse.
3. **Revisión de figuras** impresas a tamaño real: lo que no se lee no cuenta.
4. **Verificación de referencias** por título, autores e identificador (DOI, arXiv, sitio oficial).
5. **Puntuación de cada subcriterio** de 0 a 100, en pasos de 5, citando el pasaje y la página que la justifican.
6. **Penalizaciones y cálculo de la nota**; la revisión es una propuesta y la nota la fija el docente.

### 1.2 Cómo se calcula

**Fórmulas:**
* $\text{Puntos del subcriterio} = \frac{\text{peso} \times \text{puntuación}}{100}$
* $\text{Puntaje técnico} = \sum \text{puntos de los 31 subcriterios}$
* $\text{Puntaje final} = \text{Puntaje técnico} - \text{penalizaciones (máximo 8)}$

**Cálculo de nota (escala de referencia con exigencia 60%, provisional hasta su confirmación por la unidad académica):**
* Si $\text{Puntaje final} < 60$:
  $$\text{Nota} = 1,0 + 3,0 \times \frac{\text{Puntaje final}}{60}$$
* Si $\text{Puntaje final} \ge 60$:
  $$\text{Nota} = 4,0 + 3,0 \times \frac{\text{Puntaje final} - 60}{40}$$

#### Tabla 1. Qué significa cada puntuación de un subcriterio

| Puntuación | Evidencia que se exige |
| :--- | :--- |
| **95–100** | Explícita, verificable, completa, sin observaciones. Referente para el curso. |
| **85–90** | Sólida: cumple lo exigido con una observación menor. |
| **75–80** | Competente con vacíos puntuales: falta un respaldo o un elemento secundario. |
| **60–70** | Cumple a medias: el núcleo está, pero con trazabilidad o verificación limitadas. |
| **40–55** | Débil, superficial o mayormente declarativa. |
| **20–35** | Mención mínima con soporte muy pobre. |
| **5–15** | Residual, incorrecta o inutilizable. |
| **0** | No se evidencia o no puede verificarse. |

> **Qué recibes:** Un informe de evaluación con la tabla de calificación, el detalle de cada subcriterio (evidencia citada, justificación y qué hacer para subir), las penalizaciones con su ubicación, la verificación de tus referencias y cinco prioridades de mejora con los puntos que recupera cada una.

---

## 2. Qué se mide (1 de 2): Problema, fundamentos y método

Cada fila es un subcriterio. La columna *Qué revisamos para puntaje alto* indica qué se busca; la de la derecha, el error que más puntos cuesta en esa parte del informe.

### D1. Resumen ejecutivo (4 puntos)

| # | Subcriterio | Peso | Qué revisamos para puntaje alto | Qué baja el puntaje con más frecuencia |
| :--- | :--- | :---: | :--- | :--- |
| **1.1** | Problema, contexto y aporte | 1,5 | Problema concreto, contexto, afectados y aporte principal, sin generalidades. | Describir la tecnología en vez del problema, o no decir a quién afecta. |
| **1.2** | Enfoque, artefacto y tecnologías clave | 1 | Qué se construyó o evaluó, con qué enfoque y con qué tecnologías principales. | No decir qué se construyó ni con qué tecnologías principales. |
| **1.3** | Resultados verificables y conclusión | 1,5 | Cifras de resultado con su condición ($n$, tipo de datos) y una conclusión que no excede la evidencia. | Dar el resultado sin su condición (cuántos casos, datos reales o sintéticos) o concluir más de lo medido. |

### D2. Introducción, problema y objetivos (10 puntos)

| # | Subcriterio | Peso | Qué revisamos para puntaje alto | Qué baja el puntaje con más frecuencia |
| :--- | :--- | :---: | :--- | :--- |
| **2.1** | Planteamiento y magnitud del problema | 3 | Problema delimitado, actores, alcance y restricciones, con al menos un dato de magnitud con fuente. | Plantear el problema sin una sola cifra con fuente; no delimitar alcance ni restricciones. |
| **2.2** | Justificación y pertinencia | 1 | Por qué importa resolverlo ahora y por qué con esta solución, con respaldo. | Afirmar que el problema es importante sin mostrar qué cuesta no resolverlo. |
| **2.3** | Objetivo general | 2 | Resultado concreto y verificable que cubre todo lo que el trabajo construye. | Escribirlo como frase nominal («Diseño y desarrollo de...») o dejar fuera parte de lo que se construyó. |
| **2.4** | Objetivos específicos medibles y trazables | 4 | Cada objetivo con verbo de resultado e indicador o entregable que permita comprobarlo. | Objetivos que son actividades («investigar», «documentar») y sin indicador de logro. |

### D3. Estado del arte y fundamento técnico (10 puntos)

| # | Subcriterio | Peso | Qué revisamos para puntaje alto | Qué baja el puntaje con más frecuencia |
| :--- | :--- | :---: | :--- | :--- |
| **3.1** | Calidad, actualidad y pertinencia de fuentes | 2 | Fuentes arbitradas y oficiales pertinentes al problema, no solo a las herramientas. | Citar solo documentación de herramientas y ninguna fuente sobre el problema. |
| **3.2** | Comparación de alternativas con criterios explícitos | 2 | Criterios técnicos explícitos y respaldados; el propio sistema no se autocalifica como meta cumplida. | Tabla comparativa donde tu sistema cumple todo y los «No» de la competencia no tienen respaldo. |
| **3.3** | Fundamentos teóricos y técnicos | 3 | Conceptos necesarios explicados con precisión y conectados con el proyecto. | Definiciones genéricas que no se conectan con tu proyecto. |
| **3.4** | Justificación de tecnologías frente a alternativas | 2 | Cada elección relevante comparada con al menos una alternativa y ligada a un requisito. | Listar tecnologías sin la alternativa descartada ni el requisito que justifica la elección. |
| **3.5** | Atribución y elaboración propia en el cuerpo | 1 | Toda afirmación ajena citada; síntesis propia, no paráfrasis encadenada ni texto pegado. | Mencionar productos, cifras o métodos sin cita. |

### D4. Metodología y plan de trabajo (10 puntos)

| # | Subcriterio | Peso | Qué revisamos para puntaje alto | Qué baja el puntaje con más frecuencia |
| :--- | :--- | :---: | :--- | :--- |
| **4.1** | Enfoque metodológico con fuente y evidencia de aplicación | 3 | Método citado y evidencia de cómo se aplicó (artefactos, fechas, decisiones), no solo nombrado. | Nombrar la metodología sin fuente y sin mostrar cómo se aplicó (fechas, artefactos, decisiones). |
| **4.2** | Planificación, hitos y gestión de riesgos | 3 | Cronograma legible con fechas, hitos verificables y riesgos con mitigación. | Carta Gantt sin fechas o ilegible impresa; riesgos escritos al final, todos «mitigados». |
| **4.3** | Actores, requisitos y criterios de aceptación | 2 | Actores definidos y criterios de aceptación verificables para lo que se entrega. | Usar códigos de actor (AC-01) que nunca se definen; requisitos sin criterio de aceptación. |
| **4.4** | Seguimiento, control de cambios y definición de terminado | 2 | Registro de cambios de alcance, decisiones correctivas y condición de término verificable. | Decir que «los cambios se incorporaron» sin mostrar ninguno. |

---

## 3. Qué se mide (2 de 2): Desarrollo, resultados y consistencia

Aquí está más de la mitad del puntaje. Lo que construiste debe poder verificarse y lo que afirmas debe estar medido.

### D5. Desarrollo técnico y ejecución (28 puntos)

| # | Subcriterio | Peso | Qué revisamos para puntaje alto | Qué baja el puntaje con más frecuencia |
| :--- | :--- | :---: | :--- | :--- |
| **5.1** | Requisitos funcionales y no funcionales verificables | 5 | Requisitos con métrica o criterio de aceptación y sin contradicciones de seguridad o diseño. | Requisitos no funcionales sin métrica, o requisitos que se contradicen entre sí. |
| **5.2** | Diseño de la solución y decisiones clave | 8 | Arquitectura, datos y flujos con decisiones justificadas y compromisos explícitos. | Diagramas sin decisiones: no se dice qué alternativa se descartó ni por qué. |
| **5.3** | Implementación e integración con análisis | 9 | Cómo se construyó: parámetros, algoritmos, configuración y su análisis, no solo la lista de pasos. | Enumerar pasos sin parámetros, configuración ni fragmentos de código comentados. |
| **5.4** | Reproducibilidad, control de versiones y autoría verificable | 6 | Repositorio accesible, versión o commit, dependencias e instrucciones que permitan reproducir. | Sin URL del repositorio, versión o commit, ni instrucciones para ejecutar y probar. |

### D6. Resultados, validación y discusión (26 puntos)

| # | Subcriterio | Peso | Qué revisamos para puntaje alto | Qué baja el puntaje con más frecuencia |
| :--- | :--- | :---: | :--- | :--- |
| **6.1** | Entregable funcional y alcance logrado | 8 | Evidencia funcional concreta y alcance cubierto y excluido. | Capturas sin datos reales; no declarar qué quedó fuera del alcance. |
| **6.2** | Cumplimiento de objetivos con evidencia | 5 | Tabla $\text{objetivo} \rightarrow \text{evidencia} \rightarrow \text{estado}$ sin declarar logrado lo que no se midió. | Declarar «logrado» un objetivo que no se midió. |
| **6.3** | Pruebas, métricas y rigor de evaluación | 7 | Toda métrica declarada en requisitos se mide; muestras, intervalos y validez del evaluador. | Requisitos con métrica que nunca se miden; métricas sobre pocos casos sin intervalo; el mismo modelo evalúa y es evaluado. |
| **6.4** | Análisis crítico, limitaciones y amenazas a la validez | 3 | Limitaciones reales con su efecto sobre las conclusiones. | Limitaciones de cortesía que no dicen cómo afectan las conclusiones. |
| **6.5** | Comparación medida con la línea base | 3 | Mejora cuantificada frente a la situación inicial, no solo capacidades enumeradas. | Enumerar capacidades nuevas en vez de medir la mejora frente a la situación inicial. |

### D7. Conclusiones y proyección (5 puntos)

| # | Subcriterio | Peso | Qué revisamos para puntaje alto | Qué baja el puntaje con más frecuencia |
| :--- | :--- | :---: | :--- | :--- |
| **7.1** | Síntesis de logros sin sobreafirmación | 2 | Logros ligados al problema y a los objetivos, en la medida exacta de la evidencia. | Repetir «se cumplieron todos los objetivos» sin las salvedades de los resultados. |
| **7.2** | Reflexión crítica y aprendizajes | 2 | Aprendizajes técnicos o metodológicos propios, con límites reconocidos. | Aprendizajes genéricos o generalizaciones a partir de un solo caso. |
| **7.3** | Trabajo futuro priorizado | 1 | Mejoras concretas, justificadas y ordenadas por prioridad. | Lista de deseos sin orden de prioridad ni justificación. |

### D8. Consistencia interna y rigor argumental (7 puntos)

| # | Subcriterio | Peso | Qué revisamos para puntaje alto | Qué baja el puntaje con más frecuencia |
| :--- | :--- | :---: | :--- | :--- |
| **8.1** | Consistencia de datos, cifras y terminología entre secciones | 3 | Lo que dice una sección no contradice a otra (actores, cifras, proveedores, requisitos). | Una sección (o una captura) contradice a otra: actores, cifras, proveedores, requisitos. |
| **8.2** | Correspondencia $\text{afirmación} \leftrightarrow \text{evidencia}$ | 3 | Toda capacidad o resultado afirmado tiene implementación o prueba que lo respalda. | Prometer capacidades que no aparecen implementadas ni probadas. |
| **8.3** | Precisión técnica | 1 | Conceptos, métricas y términos usados correctamente. | Usar mal una métrica, un término o un concepto técnico. |

---

## 4. Qué limita tu puntaje: topes y penalizaciones

Un tope fija el máximo de un subcriterio cuando falta algo verificable. Las penalizaciones se restan al final, nunca suman más de **8 puntos** y un mismo defecto se castiga una sola vez.

#### Tabla 2. Topes duros

| Código | Si en tu informe... | Máximo | Cómo evitarlo |
| :--- | :--- | :---: | :--- |
| **T1** | No se evidencia en el documento. | 0 | Si no está escrito en el informe, no existe para la revisión: inclúyelo. |
| **T2** | Solo texto declarativo, sin soporte verificable. | 45 | Acompaña cada afirmación con algo comprobable: dato, captura, prueba o cita. |
| **T3** | Sin prueba, métrica o evidencia operativa cuando corresponde. | 65 | Si el subcriterio pide prueba o métrica, preséntala con sus resultados. |
| **T4** | Afirmación factual central sin fuente. | 65 | Cita la fuente de toda cifra o afirmación central del argumento. |
| **T5** | El propio sistema se autocalifica en la tabla comparativa. | 75 | No pongas tu sistema como ganador en la tabla; márcalo como meta o quítalo. |
| **T6a** | Un requisito con métrica de aceptación declarada no se mide en resultados. | 80 | Mide cada requisito al que le declaraste métrica, o no le declares métrica. |
| **T6b** | Dos o más requisitos con métrica declarada no se miden en resultados. | 70 | Agrega una tabla $\text{requisito} \rightarrow \text{medición} \rightarrow \text{cumple}$ en resultados. |
| **T7** | Código o repositorio no accesible al evaluador (sin URL, commit ni anexo verificable). | 60 | Incluye la URL del repositorio (con acceso para la comisión si es privado), el commit y los comandos. |
| **T8** | Métricas sobre muestra pequeña ($n < 30$) sin intervalo, prueba estadística ni réplica. | 80 | Con menos de 30 casos, reporta intervalo de confianza o repite la medición. |
| **T9** | Metodología central nombrada sin fuente. | 80 | Cita la fuente del método que dices seguir. |
| **T10** | Hay al menos una observación: no corresponde 95 o más. | 90 | Para 95 o más el subcriterio no debe tener ninguna observación. |

#### Tabla 3. Penalizaciones (se restan del puntaje técnico)

| Código | Defecto | Cuánto descuenta | Máximo |
| :--- | :--- | :--- | :---: |
| **Bloque I** | **Integridad de fuentes y elaboración propia** | | **5 puntos** |
| **I1** | Contenido ajeno sin atribución (texto, figura, tabla o dato) | 1 por instancia verificada (fuente identificada o coincidencia literal comprobada). | 3 |
| **I2** | Copia sin edición y residuos de pegado | 0,5 por residuo menor; 1 por bloque de 5 o más líneas duplicado o pegado entre secciones. | 2 |
| **I3** | Citas sin respaldo bibliográfico | 0,5 por cita en el cuerpo sin entrada, por referencia no localizada o que no respalda lo afirmado. | 1,5 |
| **Bloque F** | **Forma y presentación** | | **3 puntos** |
| **F1** | Normativa de citación y bibliografía | 0 sin problemas; 0,5 inconsistencias menores; 1 incumplimiento repetido o sistemático. | 1 |
| **F2** | Ortografía, puntuación y redacción | Por densidad: 0 sin errores; 0,5 hasta 1 por cada 10 páginas; 1 más que eso. | 1 |
| **F3** | Figuras, tablas y diagramas | 0 legibles y explicados; 0,5 fallas menores; 1 ilegibles impresos o sin explicación; 1,5 ausentes cuando son necesarios o técnicamente erróneos. | 1,5 |

> **Integridad de fuentes:** Contenido ajeno sin atribución que abarque más de una página o una sección: no se emite nota y el caso pasa al docente.

> **Uso de IA:** No se juzga si usaste IA, sino el texto sin revisar. Con indicios medios o altos se sugiere una breve defensa oral.

---

## 5. Antes de entregar

### Lista de verificación

Estos catorce puntos concentran los descuentos más frecuentes. Revisarlos antes de entregar es la forma más rápida de subir la nota:

- [ ] El problema tiene al menos una cifra con fuente y dice a quién afecta.
- [ ] El objetivo general cubre todo lo que construiste; cada objetivo específico tiene un indicador.
- [ ] En las tablas comparativas tu sistema no se califica a sí mismo.
- [ ] Cada tecnología relevante se justifica frente a una alternativa.
- [ ] La metodología tiene fuente y evidencia de aplicación (fechas, versiones, cambios).
- [ ] El repositorio tiene URL, commit y comandos para ejecutar y probar.
- [ ] Cada requisito con métrica aparece medido en resultados.
- [ ] Toda cifra, producto o método mencionado tiene cita, y toda cita tiene su entrada en la bibliografía.
- [ ] La bibliografía no tiene entradas repetidas ni entradas que nunca se citan.
- [ ] Las métricas indican cuántos casos se usaron y si los datos son reales o sintéticos.
- [ ] La mejora frente a la situación inicial está medida, no solo descrita.
- [ ] Diagramas y carta Gantt se leen impresos y cada figura se comenta en el texto.
- [ ] Ninguna sección contradice a otra ni a las capturas.
- [ ] Releíste el informe completo de una vez: sin bloques pegados, frases repetidas ni erratas.

### Cómo usar la retroalimentación

Cada subcriterio trae tres partes: la evidencia que se encontró en tu informe (con página), la justificación de la puntuación y una acción para mejorar. Al inicio vienen cinco prioridades ordenadas por impacto, cada una con los puntos que recupera si se corrige por completo, y el puntaje al que podrías llegar si atiendes todas.

> **Ejemplo de prioridad:** «Medir lo que se prometió medir: agregar una tabla $\text{requisito} \rightarrow \text{medición} \rightarrow \text{cumple}$ para los requisitos no funcionales con métrica declarada (hasta +3,1 puntos en 6.3, 6.2)». La acción es concreta, dice qué subcriterios mejora y cuánto vale.

> **Si no estás de acuerdo:** Cada puntuación cita el pasaje del informe que la respalda. Para pedir revisión, indica el subcriterio y la página donde está la evidencia que no se consideró.