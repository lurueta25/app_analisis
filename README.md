# 🎬 Netflix Analytics App

> Aplicación web de análisis de datos construida con **Flask**, **MongoDB Atlas**, **Matplotlib** y **Seaborn**.  
> Permite explorar el catálogo de Netflix de forma interactiva: KPIs en tiempo real, gráficas configurables, panel de análisis multisección y búsqueda paginada de títulos.

---

## 📑 Tabla de Contenidos

1. [Descripción General](#descripción-general)
2. [Stack Tecnológico](#stack-tecnológico)
3. [Estructura del Proyecto](#estructura-del-proyecto)
4. [Arquitectura y Patrones de Diseño](#arquitectura-y-patrones-de-diseño)
5. [Módulos y Código Explicado](#módulos-y-código-explicado)
   - [config/](#config)
   - [models/](#models)
   - [charts/](#charts)
   - [controllers/](#controllers)
   - [templates/](#templates)
   - [static/](#static)
6. [API REST — Referencia de Endpoints](#api-rest--referencia-de-endpoints)
7. [Ejecutar en Local](#ejecutar-en-local)
8. [Desplegar en Render](#desplegar-en-render)
9. [Variables de Entorno](#variables-de-entorno)
10. [Agregar una Nueva Gráfica](#agregar-una-nueva-gráfica)

---

## Descripción General

Esta aplicación consume una colección de títulos de Netflix almacenada en **MongoDB Atlas** y expone dos modos de uso:

| Modo                  | Descripción                                                                                        |
| --------------------- | -------------------------------------------------------------------------------------------------- |
| **Web clásico (SSR)** | Formulario HTML → Flask genera las gráficas PNG → Jinja2 renderiza la vista                        |
| **SPA-like (AJAX)**   | El frontend JS llama a la API REST `/api/*`, recibe JSON y actualiza el DOM sin recargar la página |

Ambos modos comparten exactamente la misma capa de modelo y de generación de gráficas, garantizando consistencia total.

---

## Stack Tecnológico

| Capa               | Tecnología                            | Versión mínima  |
| ------------------ | ------------------------------------- | --------------- |
| Lenguaje           | Python                                | 3.12            |
| Web framework      | Flask                                 | 3.1.3           |
| Base de datos      | MongoDB Atlas (PyMongo)               | 4.17.0          |
| Visualización      | Matplotlib + Seaborn                  | 3.11.1 / 0.13.2 |
| Servidor WSGI      | Gunicorn                              | 23.0.0          |
| Gestor de paquetes | [uv](https://github.com/astral-sh/uv) | latest          |
| Hosting            | Render (plan gratuito)                | —               |
| TLS                | certifi                               | 2026.7.22       |
| Config             | python-dotenv                         | 1.0.0           |

---

## Estructura del Proyecto

```
analytics_app/
│
├── main.py                     # Punto de entrada: crea la app Flask y registra blueprints
│
├── config/
│   └── config.py               # Clase Config: lee variables de entorno (MONGO_URI, DB_NAME…)
│
├── models/
│   └── netflix_model.py        # Value Object FilterCriteria + Repositorio NetflixRepository
│
├── charts/
│   ├── __init__.py             # Exporta BaseChart, CHARTS, ChartRegistry, ChartService
│   ├── base.py                 # Clase abstracta BaseChart (patrón Strategy + Template Method)
│   ├── catalog.py              # (auxiliar de registro)
│   ├── factory.py              # ChartRegistry: patrón Registry/Factory
│   ├── generators.py           # 10 clases concretas de gráficas
│   ├── service.py              # ChartService: orquesta render + guardado de PNG
│   └── styles.py               # Paleta de colores y helpers de estilo Matplotlib
│
├── controllers/
│   ├── __init__.py             # Re-exporta api_bp y web_bp
│   ├── web_controller.py       # Blueprint Flask para rutas HTML (SSR)
│   ├── api_controller.py       # Blueprint Flask para rutas JSON REST (/api/*)
│   └── helpers.py              # Utilidades: int_arg, leer_filtros, to_int
│
├── templates/
│   ├── base.html               # Layout base con bloque {% block content %}
│   ├── index.html              # Página principal: incluye todos los componentes
│   └── components/             # Parciales Jinja2 (un archivo por sección)
│       ├── _hero.html
│       ├── _kpis.html
│       ├── _sections_nav.html
│       ├── _sec_overview.html
│       ├── _sec_timeline.html
│       ├── _sec_genres.html
│       ├── _sec_geo.html
│       ├── _sec_runtime_ratings.html
│       ├── _sec_search.html
│       ├── _sec_chart_builder.html
│       ├── _analytics_panel.html
│       ├── _chart_cards.html
│       └── _gallery.html
│
├── static/
│   ├── css/styles.css          # Hoja de estilos principal (dark theme)
│   ├── js/main.js              # Lógica AJAX: fetch API, renderizado dinámico, búsqueda
│   └── charts/                 # PNG generadas en runtime (efímero en Render)
│
├── .env                        # Variables locales (NO se sube a git)
├── .gitignore
├── pyproject.toml              # Metadatos del proyecto y dependencias
├── Procfile                    # (legado / referencia)
└── render.yaml                 # Blueprint de despliegue en Render
```

---

## Arquitectura y Patrones de Diseño

El proyecto aplica varios patrones de diseño orientados a objetos de forma explícita:

### 1. Repository Pattern — `NetflixRepository`

Toda la comunicación con MongoDB queda encapsulada en `NetflixRepository`. Los controladores nunca escriben queries directamente; solo llaman a métodos del repositorio.

```
Controller ──► NetflixRepository ──► MongoDB Atlas
```

Esto desacopla la capa de presentación de la de acceso a datos.

### 2. Value Object — `FilterCriteria`

`FilterCriteria` es un dataclass inmutable que:

- Valida y tipifica los filtros recibidos (form, query params o JSON).
- Expone el método `to_mongo_match()` que convierte los filtros en la etapa `$match` de una pipeline de MongoDB.

```python
# Construir desde cualquier fuente de datos
filtros = FilterCriteria.from_dict(request.form)
# Convertir a query MongoDB
match = filtros.to_mongo_match()
# → {"type": "Movie", "release_year": {"$gte": 2010, "$lte": 2019}}
```

### 3. Strategy + Template Method — `BaseChart`

Cada tipo de gráfica es una clase concreta que hereda de `BaseChart`:

```
BaseChart (ABC)
├── fetch_data(repository, filtros, **params)  ← abstracto
├── draw(ax, data, **params)                   ← abstracto
└── render(repository, ax, filtros, **params)  ← Template Method: llama fetch_data → draw
```

Añadir un nuevo tipo de gráfica = crear una clase que implemente `fetch_data` y `draw`, sin modificar nada más.

### 4. Registry / Factory — `ChartRegistry`

`ChartRegistry` actúa como un catálogo centralizado:

```python
chart_registry = ChartRegistry()          # registra las 10 clases al instanciarse
CHARTS = chart_registry.get_catalog_dict() # dict listo para Jinja2
```

Los controladores simplemente consultan `CHARTS[chart_id]` para obtener título, schema de parámetros e instancia.

### 5. Service Layer — `ChartService`

`ChartService` orquesta el proceso completo de generación:

```
ChartService.generar_grafica(chart_id, params, filtros)
├── Obtiene la estrategia de ChartRegistry
├── Crea figure/axes Matplotlib
├── Llama chart.render(repository, ax, filtros, **params)
├── Guarda PNG con nombre único (uuid4)
└── Devuelve la ruta relativa "static/charts/<nombre>.png"
```

---

## Módulos y Código Explicado

### `config/`

#### `config/config.py`

```python
class Config:
    MONGO_URI = os.environ["MONGO_URI"]          # Obligatorio: falla en arranque si falta
    DB_NAME = os.environ.get("DB_NAME", "netflix_db")
    COLLECTION_NAME = os.environ.get("COLLECTION_NAME", "titles")
    TLS_CA_FILE = certifi.where()                # CA bundle para TLS en Atlas
```

`certifi.where()` devuelve la ruta del bundle de certificados TLS que PyMongo usa para verificar la conexión segura con MongoDB Atlas.

---

### `models/`

#### `models/netflix_model.py`

##### `FilterCriteria` — Value Object

```python
@dataclass
class FilterCriteria:
    type: Optional[str] = None          # "Movie" | "TV Show"
    pais: Optional[str] = None          # Ej: "United States"
    min_year: Optional[int] = None      # Año mínimo de estreno
    max_year: Optional[int] = None      # Año máximo de estreno
    exact_year: Optional[int] = None    # Año exacto (alternativa a rango)
    genre: Optional[str] = None         # Ej: "Documentaries"
```

El método `to_mongo_match()` construye el diccionario de filtro dinámicamente:

```python
def to_mongo_match(self) -> dict:
    match = {}
    if self.type: match["type"] = self.type
    if self.pais: match["country"] = self.pais
    if self.genre: match["listed_in"] = self.genre
    # Rango de años vs año exacto
    if self.exact_year is not None:
        match["release_year"] = self.exact_year
    elif self.min_year or self.max_year:
        match["release_year"] = {}
        if self.min_year: match["release_year"]["$gte"] = self.min_year
        if self.max_year: match["release_year"]["$lte"] = self.max_year
    return match
```

##### `NetflixRepository` — Acceso a datos

Los métodos más importantes:

| Método                                              | Descripción                                                                                  |
| --------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| `get_summary(filtros)`                              | Retorna KPIs: total de títulos, películas y series                                           |
| `get_type_distribution(filtros)`                    | `$group` por `type` → `{"Movie": N, "TV Show": M}`                                           |
| `get_top_field_distribution(field, limit, filtros)` | `$unwind` + `$group` + `$sort` + `$limit` sobre cualquier campo array                        |
| `get_release_years(min, max, filtros)`              | Conteo por año de estreno en un rango                                                        |
| `get_movie_durations(filtros)`                      | Extrae minutos de películas con regex sobre el campo `duration`                              |
| `get_ratings_by_type(limit, filtros)`               | Dos pipelines: primero obtiene top ratings, luego cruza con tipo                             |
| `get_seasons_distribution(filtros)`                 | Extrae número de temporadas con regex sobre `duration` en series                             |
| `get_genre_pairs(limit, filtros)`                   | Pipeline avanzada con `$reduce` + `$map` para calcular pares de géneros                      |
| `search_titles(query, filtros, page, per_page)`     | Búsqueda full-text con regex sobre `title`, `description`, `director`, `cast`; paginado      |
| `get_filtros_opciones()`                            | `distinct()` sobre `country`, `listed_in`, `release_year` para poblar los selects del filtro |

**Ejemplo de pipeline para pares de géneros** (`get_genre_pairs`):

```python
# Genera todas las combinaciones de 2 géneros por título
# usando $reduce + $map para crear pares (i,j) donde i < j
{
    "$project": {
        "pares": {
            "$reduce": {
                "input": {"$range": [0, {"$subtract": [{"$size": "$listed_in"}, 1]}]},
                "initialValue": [],
                "in": {
                    "$concatArrays": ["$$value", {
                        "$map": {
                            "input": {"$range": [{"$add": ["$$this", 1]}, {"$size": "$listed_in"}]},
                            "as": "j",
                            "in": {"$sortArray": {
                                "input": [
                                    {"$arrayElemAt": ["$listed_in", "$$this"]},
                                    {"$arrayElemAt": ["$listed_in", "$$j"]}
                                ],
                                "sortBy": 1
                            }}
                        }
                    }]
                }
            }
        }
    }
}
```

---

### `charts/`

#### `charts/styles.py` — Paleta visual

```python
NETFLIX_RED = "#E50914"     # Color principal
FIG_BG = "#181818"          # Fondo de figura
AX_BG = "#1F1F1F"           # Fondo de ejes
TEXT_COLOR = "#EAEAEA"      # Texto en gráficas
GRID_COLOR = "#3A3A3A"      # Cuadrícula
MUTED_GRAY = "#4A4A4A"      # Color secundario
```

Incluye helpers reutilizables: `style_ax()`, `style_title()`, `style_grid()`, `barh_top()`.

#### `charts/base.py` — Contrato abstracto

```python
class BaseChart(ABC):
    chart_id: str           # Identificador único, ej: "top_genres"
    titulo: str             # Texto para UI
    descripcion: str        # Descripción para el usuario
    params_schema: dict     # Define parámetros configurables

    @abstractmethod
    def fetch_data(self, repository, filtros, **params): ...

    @abstractmethod
    def draw(self, ax, data, **params): ...

    def render(self, repository, ax, filtros, **params):
        # Template Method: fetch_data → draw
        data = self.fetch_data(repository, filtros, **params)
        self.draw(ax, data, **params)
```

#### `charts/generators.py` — Las 10 gráficas disponibles

| `chart_id`             | Clase                      | Tipo de gráfica     | Parámetros                         |
| ---------------------- | -------------------------- | ------------------- | ---------------------------------- |
| `type_distribution`    | `TypeDistributionChart`    | Donut pie           | —                                  |
| `top_countries`        | `TopCountriesChart`        | Barras horizontales | `top` (3–20)                       |
| `top_genres`           | `TopGenresChart`           | Barras horizontales | `top` (3–20)                       |
| `top_directors`        | `TopDirectorsChart`        | Barras horizontales | `top` (3–20)                       |
| `top_cast`             | `TopCastChart`             | Barras horizontales | `top` (3–20)                       |
| `release_years`        | `ReleaseYearsChart`        | Línea + área        | `min_anio`, `max_anio` (2000–2019) |
| `movie_durations`      | `MovieDurationsChart`      | Histograma + KDE    | `bins` (5–80)                      |
| `seasons_distribution` | `SeasonsDistributionChart` | Barras verticales   | —                                  |
| `genre_pairs`          | `GenrePairsChart`          | Barras horizontales | `top` (3–20)                       |
| `ratings_by_type`      | `RatingsByTypeChart`       | Barras agrupadas    | `limit` (3–14)                     |

#### `charts/factory.py` — Registro dinámico

```python
class ChartRegistry:
    def __init__(self):
        self._charts = {}
        self._register_defaults()   # Instancia las 10 clases automáticamente

    def register(self, chart_instance): ...
    def get_chart(self, chart_id) -> BaseChart | None: ...
    def get_catalog_dict(self) -> dict:
        # Retorna dict compatible con Jinja2:
        # {"top_genres": {"titulo": ..., "params": ..., "instance": ...}, ...}

chart_registry = ChartRegistry()
CHARTS = chart_registry.get_catalog_dict()   # Singleton global
```

#### `charts/service.py` — Orquestador de renderizado

```python
class ChartService:
    def generar_grafica(self, chart_id, params, filtros) -> str:
        chart = self.registry.get_chart(chart_id)
        fig, ax = plt.subplots(figsize=(11, 6.5), facecolor=FIG_BG)
        try:
            chart.render(self.repository, ax, filter_obj, **params)
            fig.tight_layout()
            filename = f"{chart_id}_{uuid.uuid4().hex[:6]}.png"
            fig.savefig(filepath, dpi=120, bbox_inches="tight")
            return f"static/charts/{filename}"
        finally:
            plt.close(fig)   # Siempre libera memoria

    def limpiar_antiguas(self, keep=20):
        # Mantiene solo los 20 PNG más recientes para no saturar el disco
```

**Importante**: `matplotlib.use("Agg")` se configura antes de importar `pyplot`. Esto desactiva el backend gráfico (no hay pantalla en servidor) y permite generar imágenes en modo headless.

---

## 📚 Guía de Profundización (Deep Dive)

### 1. Flujo de Petición y Respuesta

```mermaid
flowchart TD
    Browser["Usuario (Navegador)"] -->|"JS fetch /api/grafica"| API["api_controller.py"]
    API -->|"ChartService.generar_grafica"| Service["charts/service.py"]
    Service -->|"ChartRegistry.get_chart"| Registry["charts/factory.py"]
    Registry -->|"Instancia concreta"| Chart["BaseChart subclass"]
    Chart -->|"fetch_data"| Repo["models/netflix_model.py"]
    Repo -->|"MongoDB Atlas"| Mongo["MongoDB"]
    Chart -->|"draw (Matplotlib)"| Matplotlib["Matplotlib (Agg backend)"]
    Service -->|"fig.savefig"| Disk["static/charts/*.png"]
    Service -->|"return URL"| API
    API -->|"JSON con ruta"| Browser
    Browser -->|"Actualiza img src en DOM"| UI["HTML"]
```

### 2. Detalle de Componentes Clave

#### `ChartService`

- **`generar_grafica`**:
  1. Valida `chart_id` contra el registro.
  2. Instancia `fig, ax` con fondo `FIG_BG`.
  3. Llama a `chart.render(...)` que ejecuta `fetch_data` → `draw`.
  4. Guarda la figura como PNG con nombre único (`uuid4`).
  5. Devuelve la ruta relativa `static/charts/...`.

- **`limpiar_antiguas`**: mantiene los últimos *N* PNG (por defecto 20) para evitar que el disco temporal se llene. Se ejecuta después de cada generación.

#### `BaseChart` y Subclases

Cada subclase sigue la plantilla:

```python
class ExampleChart(BaseChart):
    chart_id = "example"
    titulo = "Ejemplo"
    descripcion = "..."
    params_schema = {"top": {"label": "Top N", "default": 5, "min": 1, "max": 20}}

    def fetch_data(self, repository, filtros, **params):
        # Acceso a MongoDB vía repository
        ...

    def draw(self, ax, data, **params):
        # Código Matplotlib/Seaborn
        ...
```

- `fetch_data` **NO** manipula la figura; solo devuelve datos puros (listas, dicts).
- `draw` **SÍ** dibuja directamente en el eje `ax` proporcionado.

Esto permite que **el mismo código sea reusable** tanto para renderizado SSR (Flask) como para la API AJAX.

#### `NetflixRepository`

Los métodos usan **aggregation pipelines** de MongoDB que se pueden inspeccionar ejecutando `db.titles.explain().aggregate([...])`. Ejemplo de pipeline para pares de géneros:

```python
pipeline = [
    {"$match": match},
    {"$project": {"pares": {"$reduce": {...}}}},
    {"$unwind": "$pares"},
    {"$group": {"_id": "$pares", "count": {"$sum": 1}}},
    {"$sort": {"count": -1}},
    {"$limit": limit}
]
```

#### `FilterCriteria`

```python
@dataclass
class FilterCriteria:
    type: Optional[str] = None
    pais: Optional[str] = None
    min_year: Optional[int] = None
    max_year: Optional[int] = None
    exact_year: Optional[int] = None
    genre: Optional[str] = None

    @classmethod
    def from_dict(cls, src: Mapping[str, Any]) -> "FilterCriteria":
        # Convierte strings a int cuando corresponde, permite valores ausentes
        ...

    def to_mongo_match(self) -> dict:
        # Construye el filtro `$match` dinámicamente
        ...
```

### 3. Ejemplo de Uso con `curl`

```bash
# 1️⃣ Obtener los filtros disponibles
curl -s http://localhost:5000/api/filtros | jq

# 2️⃣ Generar una gráfica “Top Géneros” (top=8) con filtro de año
curl -X POST http://localhost:5000/api/grafica \
  -H "Content-Type: application/json" \
  -d '{
    "chart": "top_genres",
    "params": {"top": 8},
    "filtros": {"min_year": 2015, "max_year": 2020}
  }' | jq

# Respuesta (ejemplo)
# {
#   "id": "top_genres",
#   "titulo": "Top Géneros",
#   "imagen": "static/charts/top_genres_3f9a2c.png",
#   "params": {"top": 8}
# }
```

Luego puedes abrir `http://localhost:5000/static/charts/top_genres_3f9a2c.png` en el navegador o insertar la URL en una etiqueta `<img>`.

### 4. Depuración Paso a Paso

1. **Ver logs de Flask** – en modo desarrollo (`FLASK_ENV=development`) se muestra cada request con su *status code* y *tiempo*.
2. **Inspeccionar el pipeline** – dentro de `NetflixRepository` puedes imprimir `pipeline` antes de `aggregate()` para validar la lógica.
3. **Revisar la figura** – abre la PNG generada directamente desde el disco; si está vacía, revisa `ChartService.generar_grafica` para confirmar que `fig.tight_layout()` y `fig.savefig()` se ejecutan sin errores.
4. **Limpiar imágenes viejas** – `ChartService.limpiar_antiguas()` se llama automáticamente, pero puedes forzarlo manualmente:

```bash
python -c "from charts.service import ChartService; ChartService().limpiar_antiguas(keep=10)"
```

### 5. Extensibilidad – Añadir Nuevas Fuentes de Datos

Si en el futuro deseas leer datos de una API externa (por ejemplo, TMDB) en lugar de MongoDB:

1. Crear una nueva clase `ExternalRepository` que implemente los mismos métodos que `NetflixRepository` (p.ej., `get_top_field_distribution`).
2. Inyectarla en `ChartService` al instanciar:

```python
from models.netflix_model import NetflixRepository
from charts.service import ChartService

repo = ExternalRepository()
service = ChartService(repository=repo)
```

3. No se necesita tocar ninguna gráfica; todas ellas seguirán llamando a la interfaz abstracta.

### 6. Diagrama de Dependencias del Código

```mermaid
graph TD
    A["main.py"] --> B["Flask app"]
    B --> C["web_controller.py"]
    B --> D["api_controller.py"]
    C --> E["templates/*.html"]
    D --> F["ChartService"]
    F --> G["ChartRegistry"]
    G --> H["BaseChart subclasses"]
    H --> I["NetflixRepository"]
    I --> J["MongoDB Atlas"]
    F --> K["static/charts/*.png"]
    D --> L["helpers.py"]
    L --> M["int_arg"]
```

### 7. Buenas Prácticas y Tips

| Tema                        | Recomendación                                                                                                                                    |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Gestión de Dependencias** | Usa `uv lock` para crear `uv.lock` y garantiza entornos reproducibles.                                                                           |
| **Variables Secretas**      | Nunca commit `*.env`. En Render, marca `MONGO_URI` como *secret*.                                                                                |
| **Caché de Matplotlib**     | `MPLCONFIGDIR=/tmp/matplotlib` evita errores de permisos en contenedores.                                                                        |
| **Testing**                 | Puedes crear pruebas unitarias que mockeen `MongoClient` y verifiquen que `ChartService.generar_grafica` devuelve una ruta válida.               |
| **Performance**             | Los pipelines agregados usan índices en `release_year`, `type` y `listed_in`. Verifica con `db.titles.getIndexes()`.                             |
| **Escalabilidad**           | Si el número de gráficas crece > 20, aumenta `keep` en `limpiar_antiguas` o configura un bucket de objetos externo (S3) y modifica `OUTPUT_DIR`. |

---

*(Fin de la Guía de Profundización)*

---

### `controllers/`

#### `controllers/web_controller.py` — Blueprint SSR

```python
web_bp = Blueprint("web", __name__)

@web_bp.route("/")
def index():
    # Renderiza index.html con KPIs por defecto y catálogo de gráficas
    return render_template("index.html",
                           kpis=repository.get_summary(default_filters),
                           opciones=CHARTS,
                           filtros=repository.get_filtros_opciones(),
                           seleccionadas=[], resultados=[], errores=[])

@web_bp.route("/generar", methods=["POST"])
def generar():
    # 1. Lee los IDs de gráficas seleccionadas del form
    # 2. Parsea filtros globales con FilterCriteria.from_dict()
    # 3. Por cada gráfica: chart_service.generar_grafica()
    # 4. Llama limpiar_antiguas() para housekeeping
    # 5. Re-renderiza index.html con las imágenes generadas
```

#### `controllers/api_controller.py` — Blueprint REST

Prefijo global: `/api`

```python
api_bp = Blueprint("api", __name__, url_prefix="/api")
```

Todos los endpoints retornan JSON y capturan excepciones con `try/except` devolviendo `{"error": "..."}` con código 4xx/5xx apropiado.

#### `controllers/helpers.py` — Utilidades

```python
def int_arg(args, name, default, min_val, max_val) -> int:
    """Extrae un entero de query params y lo clampea al rango [min_val, max_val]."""
    try:
        v = int(args.get(name, default))
    except (TypeError, ValueError):
        v = default
    return max(min_val, min(max_val, v))
```

---

### `templates/`

La vista está compuesta con el patrón de inclusión de Jinja2:

```
base.html
└── index.html
    ├── _hero.html                 Hero con KPIs en tiempo real
    ├── _sections_nav.html         Barra de navegación lateral sticky
    ├── _sec_overview.html         Resumen general (donut + barras)
    ├── _sec_timeline.html         Estrenos por año (línea)
    ├── _sec_genres.html           Top géneros y géneros combinados
    ├── _sec_geo.html              Países productores (mapa/barras)
    ├── _sec_runtime_ratings.html  Duraciones y ratings
    ├── _sec_search.html           Buscador paginado de títulos
    ├── _sec_chart_builder.html    Constructor de gráficas personalizado
    ├── _analytics_panel.html      Panel de análisis avanzado
    ├── _chart_cards.html          Tarjetas de selección de gráficas
    ├── _kpis.html                 Componente de KPIs
    └── _gallery.html              Galería de resultados PNG
```

---

### `static/`

#### `static/js/main.js`

Script principal (~23 KB) que gestiona:

- **Fetch a la API REST**: llama a `/api/grafica`, `/api/titulos`, `/api/analitica/*` de forma asíncrona.
- **Renderizado dinámico**: actualiza el DOM con los resultados JSON sin recarga de página.
- **Búsqueda paginada**: debounce + paginación al llamar a `/api/titulos`.
- **Panel de análisis**: carga los datos de los endpoints de analítica y los renderiza en tarjetas.
- **Constructor de gráficas**: envía `chart_id` + parámetros a `/api/grafica` y muestra el PNG devuelto.

#### `static/css/styles.css`

Hoja de estilos con dark theme coherente con la paleta de Matplotlib (`#181818` / `#E50914`).

---

## API REST — Referencia de Endpoints

### `POST /api/grafica`

Genera una gráfica y devuelve su ruta PNG.

**Body JSON:**

```json
{
  "chart": "top_genres",
  "params": { "top": 10 },
  "filtros": { "type": "Movie", "min_year": 2015, "max_year": 2019 }
}
```

**Respuesta:**

```json
{
  "id": "top_genres",
  "titulo": "Top Géneros",
  "imagen": "static/charts/top_genres_a1b2c3.png",
  "params": { "top": 10 }
}
```

---

### `GET /api/filtros`

Devuelve opciones para poblar los selects del filtro.

**Respuesta:**

```json
{
  "paises": ["Argentina", "Brazil", "United States", ...],
  "generos": ["Action & Adventure", "Comedies", ...],
  "anios": [2021, 2020, 2019, ...],
  "min_year": 1925,
  "max_year": 2021
}
```

---

### `GET /api/titulos`

Búsqueda paginada de títulos.

**Query params:**

| Param      | Tipo   | Default | Descripción                                               |
| ---------- | ------ | ------- | --------------------------------------------------------- |
| `q`        | string | `""`    | Texto a buscar en título, descripción, director o reparto |
| `page`     | int    | `1`     | Página actual                                             |
| `limit`    | int    | `12`    | Resultados por página (máx. 50)                           |
| `type`     | string | —       | `"Movie"` o `"TV Show"`                                   |
| `pais`     | string | —       | País de producción                                        |
| `min_year` | int    | —       | Año mínimo                                                |
| `max_year` | int    | —       | Año máximo                                                |

**Respuesta:**

```json
{
  "total": 843,
  "page": 2,
  "pages": 71,
  "per_page": 12,
  "items": [{ "title": "...", "type": "Movie", "release_year": 2018, ... }]
}
```

---

### `GET /api/analitica/resumen`

KPIs del catálogo según filtros.

```json
{ "total_titles": 6234, "total_movies": 4265, "total_tv_shows": 1969, "titulo": "Resumen" }
```

---

### `GET /api/analitica/paises?limit=5`
### `GET /api/analitica/generos?limit=5`
### `GET /api/analitica/directores?limit=5`
### `GET /api/analitica/actores?limit=5`

Devuelven un array `items` con `{ "name": "...", "count": N }` ordenado de mayor a menor.

---

### `GET /api/analitica/tendencia?min_year=2000&max_year=2019`

```json
{ "titulo": "Estrenos por Año", "items": [{"year": 2000, "count": 12}, ...] }
```

---

### `GET /api/analitica/ratings?limit=8`

```json
{
  "titulo": "Ratings por Tipo",
  "items": { "TV-MA": {"Movie": 820, "TV Show": 450}, "TV-14": {...}, ... }
}
```

---

### `GET /api/analitica/temporadas`

```json
{ "titulo": "Temporadas de Series", "items": [{"seasons": 1, "count": 1137}, ...] }
```

---

### `GET /api/analitica/generos_pares?limit=8`

```json
{ "titulo": "Géneros Combinados", "items": [{"name": "Comedies + Dramas", "count": 298}, ...] }
```

> **Nota:** todos los endpoints de analítica aceptan los mismos query params de filtro (`type`, `pais`, `min_year`, `max_year`, `genre`).

---

## Ejecutar en Local

### Prerrequisitos

- Python 3.12+
- [`uv`](https://github.com/astral-sh/uv) instalado (`pip install uv` o con el instalador oficial)
- Una base de datos MongoDB Atlas con la colección `titles` (dataset Netflix)
- Archivo `.env` en la raíz del proyecto (ver [Variables de Entorno](#variables-de-entorno))

### Pasos

```bash
# 1. Clonar el repositorio
git clone <url-del-repo>
cd analytics_app

# 2. Instalar dependencias (crea el venv automáticamente)
uv sync

# 3. Crear el archivo .env
cp .env.example .env   # o créalo manualmente (ver sección de Variables)

# 4. Arrancar el servidor de desarrollo
uv run python main.py
```

La aplicación quedará disponible en `http://127.0.0.1:5000`.

---

## Desplegar en Render

1. **Sube el repositorio a GitHub** — el archivo `.env` está en `.gitignore`; tus credenciales no se suben.

2. **MongoDB Atlas → Network Access**: añade `0.0.0.0/0` para permitir conexiones desde las IPs dinámicas de Render.

3. **En Render**: `New → Blueprint` → apunta al repositorio. El archivo `render.yaml` define todo automáticamente:

```yaml
services:
  - type: web
    name: netflix-analytics
    runtime: python
    plan: free
    buildCommand: pip install uv && uv sync --frozen
    startCommand: uv run gunicorn main:app --workers 1 --threads 8 --timeout 120
    envVars:
      - key: PYTHON_VERSION
        value: "3.12"
      - key: MONGO_URI
        sync: false          # Render te pedirá el valor secreto
      - key: DB_NAME
        value: netflix_db
      - key: COLLECTION_NAME
        value: titles
      - key: MPLCONFIGDIR
        value: /tmp/matplotlib   # Evita errores de caché de matplotlib sin home dir
```

4. **Ingresa `MONGO_URI`** cuando Render lo solicite (marcado como secreto).

> **Nota sobre el disco efímero de Render**: los PNG se generan en `static/charts/` en runtime. Al reiniciarse el servicio se borran, pero se regeneran automáticamente en la siguiente petición. `ChartService.limpiar_antiguas(keep=20)` mantiene solo los 20 más recientes para no saturar el disco temporal.

---

## Variables de Entorno

Crea un archivo `.env` en la raíz con el siguiente contenido:

```env
# Obligatorio: URI de conexión a MongoDB Atlas
MONGO_URI="mongodb+srv://<usuario>:<password>@<cluster>.mongodb.net/"

# Opcionales (tienen valores por defecto)
DB_NAME="netflix_db"
COLLECTION_NAME="titles"

# Opcionales para ejecutar en un host/puerto distinto
HOST="127.0.0.1"
PORT="5000"
```

| Variable          | Obligatoria     | Default      | Descripción                       |
| ----------------- | --------------- | ------------ | --------------------------------- |
| `MONGO_URI`       | ✅ Sí            | —            | URI completa de MongoDB Atlas     |
| `DB_NAME`         | No              | `netflix_db` | Nombre de la base de datos        |
| `COLLECTION_NAME` | No              | `titles`     | Nombre de la colección            |
| `HOST`            | No              | `127.0.0.1`  | Host del servidor local           |
| `PORT`            | No              | `5000`       | Puerto del servidor local         |
| `MPLCONFIGDIR`    | No (Render: sí) | —            | Directorio de caché de Matplotlib |

---

## Agregar una Nueva Gráfica

El sistema está diseñado para que añadir un nuevo tipo de gráfica sea mínimamente invasivo:

### 1. Crea la clase en `charts/generators.py`

```python
class MiNuevaGrafica(BaseChart):
    chart_id = "mi_nueva_grafica"          # ID único (snake_case)
    titulo = "Mi Nueva Gráfica"
    descripcion = "Descripción para el usuario."
    params_schema = {
        "top": {"label": "Top N", "default": 10, "min": 3, "max": 30},
    }

    def fetch_data(self, repository, filtros, **params):
        top = params.get("top", 10)
        return repository.get_top_field_distribution("director", limit=top, filtros=filtros)

    def draw(self, ax, data, **params):
        top = params.get("top", 10)
        barh_top(ax, data[:top], f"Mi Gráfica (Top {top})")
```

### 2. Regístrala en `charts/factory.py`

```python
from charts.generators import ..., MiNuevaGrafica

class ChartRegistry:
    def _register_defaults(self):
        default_classes = [
            ...,
            MiNuevaGrafica,   # ← añadir aquí
        ]
```

**¡Eso es todo!** La gráfica aparecerá automáticamente en la UI y en el endpoint `/api/grafica`.

---

## Detalle Exhaustivo de Todos los Componentes y Tecnologías

### Flask
- **Qué es**: micro‑framework WSGI para Python, provee ruteo, gestión de peticiones y respuestas, y un motor de plantillas Jinja2.
- **Por qué se usa**: Ligero, fácil de extender con Blueprints y suficiente para servir tanto HTML como una API JSON.
- **Características clave en este proyecto**:
  - `Flask(__name__)` crea la aplicación.
  - `app.register_blueprint(web_bp)` y `app.register_blueprint(api_bp)` añaden los sub‑módulos.
  - Modo desarrollo (`app.debug=True`) muestra trazas en la consola.

### Blueprint (Flask)
- **Qué es**: objeto que agrupa rutas, templates y estáticos.
- **Ventajas**:
  - **Modularidad**: `web_controller.py` y `api_controller.py` están completamente aislados.
  - **Reusabilidad**: los blueprints pueden importarse en otras apps.
- **Implementación**:
```python
web_bp = Blueprint("web", __name__)                     # rutas HTML
api_bp = Blueprint("api", __name__, url_prefix="/api")  # API REST
```

### Jinja2
- **Qué es**: motor de plantillas con sintaxis similar a Django.
- **Uso**: todos los archivos bajo `templates/` (`base.html`, `_kpis.html`, etc.) usan `{% block %}`, `{% include %}` y filtros.
- **Ventaja estética**: permite separar lógica de presentación y reutilizar fragmentos de UI.

### pymongo
- **Qué es**: driver oficial de MongoDB para Python.
- **Funciones principales en `NetflixRepository`**:
  - `aggregate` con pipelines complejos.
  - `distinct` para obtener valores únicos de filtros.
- **Razón de elección**: acceso directo y sin ORM, ideal para operaciones de agregación avanzadas.

### certifi
- **Qué es**: paquete que contiene el bundle de certificados raíz de Mozilla.
- **Por qué**: `MongoClient(..., tlsCAFile=certifi.where())` asegura la verificación TLS al conectarse a MongoDB Atlas.

### python‑dotenv
- **Qué es**: carga variables de entorno desde un archivo `.env`.
- **Uso**:
```python
from dotenv import load_dotenv
load_dotenv()
```
- **Beneficio**: mantiene credenciales fuera del código y permite cambiar configuraciones sin redeploy.

### uv
- **Qué es**: gestor de paquetes y entorno virtual ultra‑rápido.
- **Comandos habituales**:
  - `uv sync --frozen` → instala exactamente lo que está en `uv.lock`.
  - `uv run python main.py` → ejecuta dentro del entorno virtual.
- **Ventaja**: tiempos de instalación menores y lockfile reproducible.

### Gunicorn
- **Qué es**: servidor WSGI de alto rendimiento.
- **Configuración en `render.yaml`**:
```yaml
startCommand: uv run gunicorn main:app --workers 1 --threads 8 --timeout 120
```
- **Razón**: permite múltiples threads y evita el bloqueante servidor de desarrollo.

### Matplotlib
- **Qué es**: biblioteca de visualización 2‑D.
- **Backend Agg**: `matplotlib.use("Agg")` genera imágenes sin necesidad de pantalla.
- **Uso**: cada clase de gráfico crea una figura `fig, ax = plt.subplots(...)` y dibuja en `ax`.

### Seaborn
- **Qué es**: capa estadística sobre Matplotlib.
- **Ejemplo**: `sns.histplot(..., kde=True)` en `MovieDurationsChart`.
- **Ventaja**: estilos predeterminados y funciones de alto nivel para histogramas y KDE.

### dataclasses (`@dataclass`)
- **Qué es**: decorador que genera automáticamente `__init__`, `__repr__`, etc.
- **Ejemplo**: `FilterCriteria` agrupa filtros de búsqueda.
- **Beneficio**: código más limpio y comparaciones estructurales fáciles.

### Patrones de Diseño Implementados

| Patrón                         | Archivo                                      | Rol                                              |
| ------------------------------ | -------------------------------------------- | ------------------------------------------------ |
| **Repository**                 | `models/netflix_model.py`                    | Abstrae el acceso a MongoDB.                     |
| **Value Object**               | `models/netflix_model.py` (`FilterCriteria`) | Representa filtros inmutables.                   |
| **Strategy + Template Method** | `charts/base.py` (`BaseChart`)               | Define la plantilla de generación de gráficos.   |
| **Factory / Registry**         | `charts/factory.py` (`ChartRegistry`)        | Registra y recupera instancias de gráficas.      |
| **Service Layer**              | `charts/service.py` (`ChartService`)         | Orquesta generación, guardado y limpieza de PNG. |

### Otros componentes auxiliares
- **helpers.py**: funciones de utilidad (`int_arg`, `leer_filtros`, `to_int`). Facilitan validación y normalización de parámetros.
- **static/css/styles.css**: estilos dark‑mode, colores corporativos y micro‑animaciones.
- **static/js/main.js**: capa AJAX que llama a la API, actualiza el DOM y maneja paginación.
- **render.yaml**: blueprint de despliegue en Render; define runtime, build y variables de entorno.

### Gestión de imágenes temporales
- `ChartService.OUTPUT_DIR = os.path.join("static", "charts")`
- `ChartService.limpiar_antiguas(keep=20)` mantiene solo los últimos 20 PNG para no saturar el disco efímero de Render.

### Seguridad y buenas prácticas
- **Variables secretas** en `.env` y marcadas como *Secret* en Render.
- **TLS** usando `certifi` protege la conexión a la base de datos.
- **Caché de Matplotlib** (`MPLCONFIGDIR=/tmp/matplotlib`) evita errores de permisos en entornos sin home directory.
- **Reproducibilidad** con `uv.lock` y `requirements.txt` generados automáticamente.

---

## Explicación del Código Más Complejo e Importante

### `models/netflix_model.py` – Repository & Value Object

- **Clase `FilterCriteria`** (`@dataclass`)

```python
@dataclass
class FilterCriteria:
    type: Optional[str] = None
    pais: Optional[str] = None
    min_year: Optional[int] = None
    max_year: Optional[int] = None
    exact_year: Optional[int] = None
    genre: Optional[str] = None
```

*Representa de forma inmutable los filtros que el usuario puede enviar.*

- `from_dict` convierte los valores recibidos (strings) a los tipos correctos.
- `to_mongo_match` construye dinámicamente el documento `$match` que MongoDB necesita, añadiendo sólo los campos presentes.

- **Clase `NetflixRepository`**

```python
class NetflixRepository:
    def __init__(self, client: MongoClient):
        self.col = client["netflix"]["titles"]

    def get_top_field_distribution(self, field: str, limit: int = 10, filtros: FilterCriteria = None):
        match = filtros.to_mongo_match() if filtros else {}
        pipeline = [
            {"$match": match},
            {"$group": {"_id": f"${field}", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": limit},
        ]
        return list(self.col.aggregate(pipeline))
```

*Este método es la pieza central: construye un **aggregation pipeline** que MongoDB ejecuta de forma nativa. Cada etapa (`$match`, `$group`, `$sort`, `$limit`) se traduce directamente en operaciones de filtrado, agrupamiento y ordenación en la base de datos, lo que evita cargar todos los documentos en memoria.*

### `charts/base.py` – Strategy + Template Method

- **Clase abstracta `BaseChart`**

```python
class BaseChart(ABC):
    @abstractmethod
    def fetch_data(self, repository: NetflixRepository, filtros: FilterCriteria, **params):
        ...

    @abstractmethod
    def draw(self, ax, data, **params):
        ...

    def render(self, repository, ax, filtros, **params):
        data = self.fetch_data(repository, filtros, **params)
        self.draw(ax, data, **params)
```

*Define el esqueleto del proceso de generación de una gráfica (obtener datos → dibujar), dejando la lógica concreta a cada sub‑clase.*

### 🏭 `charts/factory.py` – Factory / Registry

- **`ChartRegistry`** mantiene un diccionario `{chart_id: ChartClass}` y expone `get_chart(chart_id)`.
- Al iniciar la aplicación, se registran todas las sub‑clases mediante `_register_defaults()`; el desarrollador solo necesita añadir la nueva clase a la lista.

### 🛠️ `charts/service.py` – Service Layer

- **`ChartService`** orquesta todo el flujo de generación de la imagen PNG y la limpieza de archivos antiguos.

### 📡 `controllers/api_controller.py` – Endpoint REST

- Recibe JSON con `chart`, `params` y `filtros`.
- Convierte `filtros` a `FilterCriteria` y delega a `ChartService`.
- Devuelve JSON con la ruta de la imagen generada.

```python
@api_bp.post('/grafica')
def crear_grafica():
    payload = request.get_json()
    filtros = FilterCriteria.from_dict(payload.get('filtros', {}))
    filename = chart_service.generar_grafica(
        payload['chart'],
        payload.get('params', {}),
        filtros
    )
    return jsonify({
        'id': payload['chart'],
        'imagen': f'static/charts/{filename}',
        'params': payload.get('params', {})
    })
```

---

## Flujo de Petición y Respuesta (explicado en detalle)

1. **El navegador envía una petición `fetch`** a `/api/grafica` con un cuerpo JSON que contiene `chart`, `params` y `filtros`.
2. **Flask dirige la petición** al controlador `api_controller.py` → función `crear_grafica`.
3. Dentro de `crear_grafica`:
   - Se obtiene el JSON con `request.get_json()`.
   - Los filtros se convierten a una instancia de `FilterCriteria` mediante `FilterCriteria.from_dict()`.
   - Se llama a `ChartService.generar_grafica` pasando el nombre del gráfico, los filtros y los parámetros.
4. **`ChartService.generar_grafica`**:
   - Usa `ChartRegistry` para obtener la clase concreta del gráfico solicitado.
   - Instancia esa clase (subclase de `BaseChart`).
5. **La subclase del gráfico** ejecuta su método `render`:
   - Llama a `fetch_data`, que a su vez invoca a `NetflixRepository` para obtener datos.
   - `NetflixRepository` construye dinámicamente un *aggregation pipeline* de MongoDB basado en los filtros y lo ejecuta con `aggregate()`.
   - Los datos devueltos se pasan a `draw`, donde Matplotlib (backend `Agg`) crea la figura y dibuja el gráfico.
6. **`ChartService`** recibe la figura, genera un nombre de archivo único y lo escribe en `static/charts/`.
   - Ejecuta `limpiar_antiguas` para conservar sólo los últimos 20 PNG y evitar saturar el disco efímero.
   - Devuelve el nombre del archivo a `crear_grafica`.
7. **Respuesta del API**:
   - `crear_grafica` construye un JSON con la ruta de la imagen.
   - Flask envía ese JSON al cliente.
8. **El cliente JavaScript procesa la respuesta**:
   - Actualiza el DOM asignando la URL de la imagen al atributo `src` de un `<img>`.
   - La nueva gráfica aparece en la UI sin recargar la página.

Este flujo muestra la interacción entre la capa de presentación, el API REST, la capa de servicio, el registro de gráficas, el repositorio y la base de datos para generar una visualización dinámica.

---
