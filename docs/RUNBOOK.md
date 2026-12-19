# Ejecutar el prototipo AST

Desde la raíz del proyecto, con Python 3.12 y Node 22:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
npm ci
npm run build
export AST_SECRET="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export AST_DB="$(mktemp --suffix=.sqlite)"
read -rs -p 'Contraseña de demostración (mínimo 12 caracteres): ' AST_DEMO_PASSWORD
export AST_DEMO_PASSWORD
python -m backend.seed_demo
uvicorn backend.main:factory --factory
```

- Trabajador: <http://127.0.0.1:8000/app-trabajador/>. Usuarios `cho@demo.test` y `mec@demo.test`.
- Administración: <http://127.0.0.1:8000/app-admin/>. Usuarios `sup@demo.test` y `adm@demo.test`.
- API: <http://127.0.0.1:8000/docs>. Las cuatro cuentas sintéticas usan la contraseña elegida para la demostración. Utilice únicamente datos de prueba y HTTPS para acceso remoto.
- Seleccione **marzo de 2026** en reportes para ver las 22 cargas históricas del mes; el historial de chofer muestra únicamente sus propios registros nuevos. Las cargas históricas no tienen autor ni odómetro disponibles en la fuente.

El sembrado requiere una base vacía. Para repetirlo, seleccione una nueva ruta en `AST_DB`. Usa el CSV seudonimizado, importa 37 cargas e incorpora 123 registros operativos sintéticos (41 gastos, 41 OT y 41 tareas). Los catálogos, cuentas y otros registros auxiliares no se cuentan en esos 160.

## Verificación

```bash
python -m pytest -q tests/test_acceptance.py --junitxml=validation/pytest.xml --cov=backend --cov-report=json:validation/coverage.json
python -m scripts.verify_all
```

Para VR-04, arranque el servidor con una base de demostración **descartable** y ejecute desde otra terminal `npm run test:browser` con `AST_DEMO_PASSWORD` y, si cambian, `AST_URL` y `CHROME_PATH`. La prueba crea registros, guarda las [capturas por paso](../evidence/capturas/README.md) y escribe `validation/browser.json`.

## Recuperación

Use la API de respaldo de SQLite o detenga el servidor antes de copiar el archivo. Para el procedimiento de exportación SQL y restauración, ejecute `python -m scripts.verify_all`: compara el contenido restaurado con el original y verifica las claves foráneas. No se usan datos reales sin seudonimizar.
