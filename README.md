# AST - Sistema de control operativo (PPC)

Prototipo PPC (1 persona) para AST Transportes: control de gastos de combustible/viáticos, compras/repuestos y gestión de OT/tareas de taller.
El MVP entrega dos PWA: **Trabajador** y **Administración**. Ambas comparten una API REST FastAPI y una base de datos SQLite. El [alcance](docs/04_alcance_mvp_y_actores.md) define los seis flujos F1–F6.

## Estado
- Plan y documentación base: `docs/`
- Línea base Excel medida (FEB-MAR 2026): `evidence/baseline_excel/`
- Libro MARZO 2026 anonimizado: `evidence/baseline_excel/OP_AST_MARZO_2026_ANONIMIZADO.xlsx`
- MVP ejecutable: FastAPI, SQLite y dos PWA React/Vite. Ver [guía de ejecución](docs/RUNBOOK.md) y [resultados](docs/09_resultados_mvp.md).

## Pruebas para el docente

Use Bash en Linux, Git, Python 3.12 con `venv`, Node.js 22 y npm. Google Chrome solo es necesario para la prueba de navegador. Clone el [repositorio de entrega](https://github.com/Avzix/AST---PI) con una cuenta que tenga acceso y ejecute:

```bash
git clone --branch v1.0.0 https://github.com/Avzix/AST---PI.git
cd AST---PI
git rev-parse HEAD
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
```

### Aceptación, cobertura y verificaciones técnicas

No necesitan que el servidor esté iniciado ni acceso a los Excel originales:

```bash
python -m pytest -q tests/test_acceptance.py --junitxml=validation/pytest.xml --cov=backend --cov-report=json:validation/coverage.json
python -m scripts.verify_all
```

Se esperan **28 pruebas aprobadas**. Los reportes quedan en `validation/pytest.xml`, `validation/coverage.json` y `validation/technical.json`. La verificación técnica incluye auditoría, latencia local, restauración e integridad. Los tiempos dependen del equipo; las condiciones y los resultados de referencia están en [Resultados del MVP](docs/09_resultados_mvp.md).

### Prueba de navegador de las dos PWA

Use una base temporal: la prueba crea registros. Desde la raíz y con `.venv` activa, en la **primera terminal**:

```bash
npm ci
npm run build
export AST_SECRET="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export AST_DB="$(mktemp --suffix=.sqlite)"
read -rs -p 'Contraseña de demostración (mínimo 12 caracteres): ' AST_DEMO_PASSWORD
export AST_DEMO_PASSWORD
python -m backend.seed_demo && python -m uvicorn backend.main:factory --factory --host 127.0.0.1 --port 8765
```

En una **segunda terminal**, desde la misma raíz, ingrese la misma contraseña:

```bash
read -rs -p 'Misma contraseña de demostración: ' AST_DEMO_PASSWORD
export AST_DEMO_PASSWORD
AST_URL=http://127.0.0.1:8765 CHROME_PATH=/usr/bin/google-chrome npm run test:browser
```

Si Chrome está en otra ruta, ajuste `CHROME_PATH`. La prueba ejecuta F1–F6 a 360×800 y 1366×768, verifica la descarga CSV y genera `validation/browser.json` y las imágenes del [catálogo de capturas](evidence/capturas/README.md). Los comandos actualizan los reportes y las capturas de ese clon.

Para revisión manual, abra [Trabajador](http://127.0.0.1:8765/app-trabajador/) (`cho@demo.test`, `mec@demo.test`) o [Administración](http://127.0.0.1:8765/app-admin/) (`sup@demo.test`, `adm@demo.test`) con la contraseña de demo. Detenga el servidor con `Ctrl+C` al terminar. El cronometraje humano de 15 pares de registro de combustible es una [medición aparte](docs/08_ejecucion_mediciones.md).

## Reproducir medición de línea base (Excel)
Requiere Python 3 (stdlib, sin dependencias) y acceso autorizado a las planillas originales, que no forman parte del repositorio. No es un requisito para las pruebas del MVP.

```bash
python3 scripts/measure_excel_baseline.py
python3 scripts/anonymize_excel_march.py
```

Salidas:
- `evidence/baseline_excel/resumen_metricas.json|csv|md`
- `evidence/baseline_excel/diesel_anonimizado.csv`
- `evidence/baseline_excel/OP_AST_MARZO_2026_ANONIMIZADO.xlsx`
- `evidence/baseline_excel/anonimizacion_marzo.md`

El [registro de cronometraje](evidence/baseline_excel/cronometraje_excel_mvp.csv) contiene los tiempos reportados y la selección de pares para el OE5. La [plantilla de captura](evidence/baseline_excel/plantilla_comparacion_k15.csv) incluye los campos para documentar las condiciones de medición.

## Estructura
- `docs/` decisiones, rúbrica checklist, fuentes, RF/RNF, matriz trazabilidad, metodología.
- `control/` ficha de control (`work-order.json`).
- `scripts/` medición y verificación.
- `evidence/` evidencia baseline/resultados.
- `backend/`, `app-trabajador/`, `app-admin/`, `ui/`, `tests/`, `validation/`: código, pruebas y resultados reproducibles.

## Datos
Los Excel originales son de uso interno. Para entrega usar versión anonimizada; el script genera extracto anonimizado.
