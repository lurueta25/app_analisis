# Netflix Analytics App

App Flask que analiza el catálogo de Netflix desde MongoDB Atlas y genera gráficas (matplotlib/seaborn) seleccionables, con panel de análisis de datos.

## Ejecutar en local

```bash
uv sync
uv run python main.py
```

Requiere un archivo `.env` en la raíz:

```env
MONGO_URI="mongodb+srv://<usuario>:<password>@<cluster>/"
DB_NAME="netflix_db"
COLLECTION_NAME="titles"
```

## Desplegar en Render

1. Sube el repo a GitHub (`.env` está ignorado por git; tus credenciales no se suben).
2. En MongoDB Atlas → Network Access, permite conexiones desde `0.0.0.0/0` (Render usa IPs dinámicas).
3. En Render: **New → Blueprint**, apunta al repo. El archivo `render.yaml` define todo lo demás.
4. Cuando Render lo pida, ingresa la variable de entorno `MONGO_URI` (marcada como secreta).

Configuración usada (`render.yaml`):

- Build: `pip install uv && uv sync --frozen`
- Start: `gunicorn main:app --workers 1 --threads 8 --timeout 120`
- Python 3.12

Notas:

- Las imágenes de gráficas se generan en `static/charts/` en tiempo de ejecución; el disco de Render es efímero y se regeneran solas.
- `MPLCONFIGDIR=/tmp/matplotlib` evita problemas de caché de matplotlib en el servidor.
