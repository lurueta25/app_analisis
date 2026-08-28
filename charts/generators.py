"""
Clases concretas de visualización de datos derivadas de `BaseChart`.

Este archivo contiene TODAS las gráficas reales del sistema.
Cada clase representa un tipo de gráfica diferente
(pastel, barras, línea, histograma, etc.).

Todas heredan de BaseChart, por lo que están obligadas a implementar:
- fetch_data()  → cómo obtener los datos de MongoDB
- draw()        → cómo dibujar esos datos con Matplotlib/Seaborn
"""

# Importamos las herramientas necesarias
from typing import Any
import matplotlib.pyplot as plt   # Librería principal para dibujar gráficas
import seaborn as sns             # Librería que facilita histogramas y estilos

# Importamos la clase base de la que heredan todas las gráficas
from charts.base import BaseChart

# Importamos colores y funciones de estilo para que todas las gráficas
# tengan el mismo aspecto (fondo oscuro, rojo Netflix, etc.)
from charts.styles import (
    AX_BG,          # Color de fondo de los ejes
    FIG_BG,         # Color de fondo de la figura completa
    GRID_COLOR,     # Color de la cuadrícula
    MUTED_GRAY,     # Gris secundario
    NETFLIX_RED,    # Rojo característico de Netflix
    RATINGS_ES,     # Diccionario para traducir ratings (TV-MA → "Mayores de 17", etc.)
    TEXT_COLOR,     # Color del texto
    barh_top,       # Función auxiliar para dibujar barras horizontales ordenadas
    style_ax,       # Aplica estilo oscuro al eje
    style_grid,     # Añade cuadrícula
    style_title,    # Aplica estilo al título
)

# Importamos las clases que usamos para filtrar y consultar la base de datos
from models.netflix_model import FilterCriteria, NetflixRepository


# ============================================================
# 1. DISTRIBUCIÓN DE TIPO (Películas vs Series) - Gráfica de donut
# ============================================================
class TypeDistributionChart(BaseChart):
    """
    Gráfica de tipo "donut" (pastel con agujero en el centro)
    que muestra la proporción entre Películas y Series.
    """

    # Identificador único que usa el sistema para encontrar esta gráfica
    chart_id = "type_distribution"

    # Título que verá el usuario en la interfaz
    titulo = "Películas vs Series (donut)"

    # Descripción que explica qué muestra la gráfica
    descripcion = "Representa la proporción comparativa entre Películas (formatos unitarios) y Series de TV (formatos por episodios) en el catálogo."

    # Esta gráfica no tiene parámetros configurables
    params_schema = {}

    def fetch_data(
        self, repository: NetflixRepository, filtros: FilterCriteria, **params: Any
    ) -> dict:
        """
        Pide al repositorio la cantidad de Películas y Series
        aplicando los filtros que el usuario haya elegido.
        Devuelve un diccionario del tipo: {"Movie": 4500, "TV Show": 2100}
        """
        return repository.get_type_distribution(filtros=filtros)

    def draw(self, ax: plt.Axes, data: dict, **params: Any) -> None:
        """
        Dibuja la gráfica de donut con los datos recibidos.
        """
        # Extraemos los valores (cantidades) y las etiquetas (Movie / TV Show)
        valores = list(data.values())
        etiquetas = list(data.keys())

        # Colores: rojo Netflix para el primero, gris para el segundo
        colores = [NETFLIX_RED, MUTED_GRAY]

        # Creamos el pastel (pie chart) con agujero (donut)
        wedges, textos_labels, textos_pct = ax.pie(
            valores,
            labels=etiquetas,
            autopct="%1.1f%%",          # Muestra el porcentaje con 1 decimal
            startangle=90,              # Empieza desde arriba
            colors=colores[: len(valores)],
            pctdistance=0.78,           # Distancia del porcentaje al centro
            labeldistance=1.12,         # Distancia de las etiquetas
            wedgeprops={
                "width": 0.45,          # Grosor del anillo (hace el agujero)
                "edgecolor": FIG_BG,    # Color del borde
                "linewidth": 2
            },
        )

        # Estilo de las etiquetas (Movie / TV Show)
        for texto in textos_labels:
            texto.set_color(TEXT_COLOR)
            texto.set_fontsize(12)
            texto.set_fontweight("bold")

        # Estilo de los porcentajes
        for texto in textos_pct:
            texto.set_color("white")
            texto.set_fontsize(11)
            texto.set_fontweight("bold")

        # Texto en el centro del donut con el total de títulos
        total = sum(valores)
        ax.text(
            0, 0,
            f"{total:,}\ntítulos",      # El :, añade separador de miles
            ha="center",
            va="center",
            color=TEXT_COLOR,
            fontsize=13,
            fontweight="bold",
        )

        # Aplicamos el título con el estilo del proyecto
        style_title(ax, "Películas vs Series")


# ============================================================
# 2. TOP PAÍSES PRODUCTORES - Barras horizontales
# ============================================================
class TopCountriesChart(BaseChart):
    """
    Muestra los países que más contenido producen en Netflix
    mediante barras horizontales ordenadas de mayor a menor.
    """

    chart_id = "top_countries"
    titulo = "Países Productores"
    descripcion = "Identifica los principales países y centros de producción audiovisual con mayor volumen de obras catalogadas."

    # Esta gráfica sí tiene un parámetro configurable: cuántos países mostrar
    params_schema = {
        "top": {"label": "Top N países", "default": 5, "min": 3, "max": 20},
    }

    def fetch_data(
        self, repository: NetflixRepository, filtros: FilterCriteria, **params: Any
    ) -> list[dict]:
        """
        Pide al repositorio los países con más títulos.
        El parámetro "top" indica cuántos países queremos (por defecto 5).
        """
        top = params.get("top", 5)
        return repository.get_top_field_distribution("country", limit=top, filtros=filtros)

    def draw(self, ax: plt.Axes, data: list[dict], **params: Any) -> None:
        """
        Usa la función auxiliar barh_top para dibujar las barras horizontales.
        """
        top = params.get("top", 5)
        barh_top(ax, data[:top], f"Países Productores (Top {top})")


# ============================================================
# 3. TOP GÉNEROS - Barras horizontales
# ============================================================
class TopGenresChart(BaseChart):
    """
    Muestra los géneros más frecuentes en el catálogo.
    """

    chart_id = "top_genres"
    titulo = "Top Géneros"
    descripcion = "Muestra las categorías y géneros cinematográficos con mayor volumen de producciones en la plataforma."

    params_schema = {
        "top": {"label": "Top N géneros", "default": 5, "min": 3, "max": 20},
    }

    def fetch_data(
        self, repository: NetflixRepository, filtros: FilterCriteria, **params: Any
    ) -> list[dict]:
        top = params.get("top", 5)
        # "listed_in" es el campo de MongoDB donde están los géneros
        return repository.get_top_field_distribution("listed_in", limit=top, filtros=filtros)

    def draw(self, ax: plt.Axes, data: list[dict], **params: Any) -> None:
        top = params.get("top", 5)
        barh_top(ax, data[:top], f"Top Géneros (Top {top})")


# ============================================================
# 4. TOP DIRECTORES - Barras horizontales
# ============================================================
class TopDirectorsChart(BaseChart):
    """
    Muestra los directores con más títulos en el catálogo.
    """

    chart_id = "top_directors"
    titulo = "Top Directores"
    descripcion = "Destaca a los directores cinematográficos más prolíficos con el mayor número de producciones acreditadas."

    params_schema = {
        "top": {"label": "Top N directores", "default": 5, "min": 3, "max": 20},
    }

    def fetch_data(
        self, repository: NetflixRepository, filtros: FilterCriteria, **params: Any
    ) -> list[dict]:
        top = params.get("top", 5)
        return repository.get_top_directors(limit=top, filtros=filtros)

    def draw(self, ax: plt.Axes, data: list[dict], **params: Any) -> None:
        top = params.get("top", 5)
        barh_top(ax, data[:top], f"Top Directores (Top {top})")


# ============================================================
# 5. TOP ACTORES - Barras horizontales
# ============================================================
class TopCastChart(BaseChart):
    """
    Muestra los actores y actrices con más apariciones.
    """

    chart_id = "top_cast"
    titulo = "Top Actores"
    descripcion = "Visualiza los actores y actrices con mayor número de apariciones en el reparto de títulos de la plataforma."

    params_schema = {
        "top": {"label": "Top N actores", "default": 5, "min": 3, "max": 20},
    }

    def fetch_data(
        self, repository: NetflixRepository, filtros: FilterCriteria, **params: Any
    ) -> list[dict]:
        top = params.get("top", 5)
        return repository.get_top_cast(limit=top, filtros=filtros)

    def draw(self, ax: plt.Axes, data: list[dict], **params: Any) -> None:
        top = params.get("top", 5)
        barh_top(ax, data[:top], f"Top Actores (Top {top})")


# ============================================================
# 6. ESTRENOS POR AÑO - Línea + área
# ============================================================
class ReleaseYearsChart(BaseChart):
    """
    Muestra cómo ha evolucionado el número de estrenos a lo largo de los años.
    Usa una línea con área sombreada debajo.
    """

    chart_id = "release_years"
    titulo = "Estrenos por Año"
    descripcion = "Analiza la tendencia temporal y la curva histórica del volumen de lanzamientos agregados a lo largo de los años."

    # Esta gráfica permite elegir el rango de años
    params_schema = {
        "min_anio": {"label": "Año inicial", "default": 2000, "min": 2000, "max": 2019},
        "max_anio": {"label": "Año final", "default": 2019, "min": 2000, "max": 2019},
    }

    def fetch_data(
        self, repository: NetflixRepository, filtros: FilterCriteria, **params: Any
    ) -> list[dict]:
        min_anio = params.get("min_anio", 2000)
        max_anio = params.get("max_anio", 2019)

        data = repository.get_release_years(min_anio, max_anio, filtros=filtros)

        # Si no hay datos en ese rango, lanzamos un error claro
        if not data:
            raise ValueError("No hay estrenos en ese rango de años.")

        return data

    def draw(self, ax: plt.Axes, data: list[dict], **params: Any) -> None:
        # Extraemos los años y las cantidades
        anios = [item["year"] for item in data]
        conteos = [item["count"] for item in data]

        min_anio, max_anio = min(anios), max(anios)

        # Dibujamos la línea
        ax.plot(anios, conteos, marker="o", markersize=5, linewidth=2, color=NETFLIX_RED)

        # Rellenamos el área debajo de la línea con transparencia
        ax.fill_between(anios, conteos, color=NETFLIX_RED, alpha=0.15)

        # Aplicamos estilos
        style_ax(ax)
        style_title(ax, f"Estrenos entre {min_anio} y {max_anio}")
        style_grid(ax, eje="y")

        # Etiquetas de los ejes
        ax.set_xlabel("Año", color=TEXT_COLOR, fontsize=10)
        ax.set_ylabel("Número de estrenos", color=TEXT_COLOR, fontsize=10)


# ============================================================
# 7. DURACIÓN DE PELÍCULAS - Histograma + KDE
# ============================================================
class MovieDurationsChart(BaseChart):
    """
    Histograma que muestra cómo se distribuyen las duraciones de las películas.
    Incluye una curva de densidad (KDE) y una línea con la media.
    """

    chart_id = "movie_durations"
    titulo = "Duración de Películas"
    descripcion = "Muestra la distribución de frecuencia en minutos de las películas y calcula la duración promedio en el catálogo."

    # Permite elegir cuántas barras (bins) tiene el histograma
    params_schema = {
        "bins": {"label": "Número de barras", "default": 30, "min": 5, "max": 80},
    }

    def fetch_data(
        self, repository: NetflixRepository, filtros: FilterCriteria, **params: Any
    ) -> list[float]:
        """
        Devuelve una lista de números (minutos de duración de cada película).
        """
        return repository.get_movie_durations(filtros=filtros)

    def draw(self, ax: plt.Axes, data: list[float], **params: Any) -> None:
        bins = params.get("bins", 30)

        # Seaborn dibuja el histograma + la curva de densidad (kde=True)
        sns.histplot(
            data,
            bins=bins,
            kde=True,
            ax=ax,
            color=NETFLIX_RED,
            edgecolor=FIG_BG,
            alpha=0.85,
        )

        # Si existe la línea de densidad (KDE), la ponemos blanca
        if ax.get_lines():
            ax.get_lines()[0].set_color("white")
            ax.get_lines()[0].set_linewidth(1.5)

        # Calculamos y dibujamos la media
        if data:
            media = sum(data) / len(data)
            ax.axvline(media, color="white", linestyle="--", linewidth=1.2, alpha=0.8)
            ax.text(
                media,
                ax.get_ylim()[1] * 0.95,
                f"  media: {media:.0f} min",
                color="white",
                fontsize=10,
            )

        # Estilos
        style_ax(ax)
        style_title(ax, "Duración de Películas (minutos)")
        style_grid(ax, eje="y")
        ax.set_xlabel("Duración (minutos)", color=TEXT_COLOR, fontsize=10)
        ax.set_ylabel("Frecuencia", color=TEXT_COLOR, fontsize=10)


# ============================================================
# 8. DISTRIBUCIÓN DE TEMPORADAS - Barras verticales
# ============================================================
class SeasonsDistributionChart(BaseChart):
    """
    Muestra cuántas series tienen 1 temporada, 2 temporadas, 3, etc.
    """

    chart_id = "seasons_distribution"
    titulo = "Temporadas de Series"
    descripcion = "Clasifica el formato de las Series de TV según el número total de temporadas lanzadas (1, 2, 3 o más)."

    params_schema = {}  # Sin parámetros configurables

    def fetch_data(
        self, repository: NetflixRepository, filtros: FilterCriteria, **params: Any
    ) -> list[dict]:
        return repository.get_seasons_distribution(filtros=filtros)

    def draw(self, ax: plt.Axes, data: list[dict], **params: Any) -> None:
        # Convertimos el número de temporadas a texto para el eje X
        anios = [str(item["seasons"]) for item in data]
        conteos = [item["count"] for item in data]

        # Paleta de rojos (de más oscuro a más claro)
        colores = sns.color_palette("Reds_r", n_colors=len(anios) if anios else 1)

        # Dibujamos las barras
        barras = ax.bar(anios, conteos, color=colores, width=0.6)

        # Ponemos el número encima de cada barra
        ax.bar_label(barras, padding=3, color=TEXT_COLOR, fontsize=10, fontweight="bold")

        # Estilos
        style_ax(ax)
        style_title(ax, "Distribución de Temporadas (Series)")
        style_grid(ax, eje="y")
        ax.set_xlabel("Número de temporadas", color=TEXT_COLOR, fontsize=10)
        ax.set_ylabel("Cantidad de series", color=TEXT_COLOR, fontsize=10)


# ============================================================
# 9. PARES DE GÉNEROS - Barras horizontales
# ============================================================
class GenrePairsChart(BaseChart):
    """
    Muestra las combinaciones de géneros más frecuentes
    (ejemplo: "Comedies + Dramas").
    """

    chart_id = "genre_pairs"
    titulo = "Géneros Combinados"
    descripcion = "Identifica las fusiones e hibridaciones de géneros que aparecen asociadas con mayor frecuencia en una misma obra."

    params_schema = {
        "top": {"label": "Top N pares", "default": 8, "min": 3, "max": 20},
    }

    def fetch_data(
        self, repository: NetflixRepository, filtros: FilterCriteria, **params: Any
    ) -> list[dict]:
        top = params.get("top", 8)
        return repository.get_genre_pairs(limit=top, filtros=filtros)

    def draw(self, ax: plt.Axes, data: list[dict], **params: Any) -> None:
        top = params.get("top", 8)
        barh_top(ax, data[:top], f"Géneros Combinados (Top {top})")


# ============================================================
# 10. RATINGS POR TIPO - Barras agrupadas
# ============================================================
class RatingsByTypeChart(BaseChart):
    """
    Compara la clasificación por edades (TV-MA, PG-13, etc.)
    separando Películas y Series en barras lado a lado.
    """

    chart_id = "ratings_by_type"
    titulo = "Rating por Tipo"
    descripcion = "Compara la clasificación de audiencias por edad (TV-MA, TV-14, PG-13, etc.) diferenciando Películas de Series."

    params_schema = {
        "limit": {"label": "Ratings a mostrar", "default": 8, "min": 3, "max": 14},
    }

    def fetch_data(
        self, repository: NetflixRepository, filtros: FilterCriteria, **params: Any
    ) -> dict:
        limit = params.get("limit", 8)
        return repository.get_ratings_by_type(limit=limit, filtros=filtros)

    def draw(self, ax: plt.Axes, data: dict, **params: Any) -> None:
        # Orden de los ratings
        orden = list(data.keys())

        # Cantidad de películas y series por cada rating
        movies = [data[r]["Movie"] for r in orden]
        tv_shows = [data[r]["TV Show"] for r in orden]

        x = range(len(orden))   # Posiciones en el eje X
        ancho = 0.38            # Ancho de cada barra

        # Barras de películas (desplazadas un poco a la izquierda)
        b1 = ax.bar(
            [i - ancho / 2 for i in x],
            movies,
            width=ancho,
            label="Películas",
            color=NETFLIX_RED,
        )

        # Barras de series (desplazadas un poco a la derecha)
        b2 = ax.bar(
            [i + ancho / 2 for i in x],
            tv_shows,
            width=ancho,
            label="Series",
            color=MUTED_GRAY,
        )

        # Números encima de cada barra
        ax.bar_label(b1, padding=3, color=TEXT_COLOR, fontsize=9)
        ax.bar_label(b2, padding=3, color=TEXT_COLOR, fontsize=9)

        # Etiquetas del eje X (traducidas al español si es posible)
        ax.set_xticks(list(x))
        etiquetas_es = [RATINGS_ES.get(r, r) for r in orden]
        ax.set_xticklabels(etiquetas_es, rotation=30, ha="right")

        # Estilos
        style_ax(ax)
        style_title(ax, "Clasificación por Edades (Rating) por Tipo")
        style_grid(ax, eje="y")
        ax.set_xlabel("Clasificación (Rating)", color=TEXT_COLOR, fontsize=10)
        ax.set_ylabel("Cantidad", color=TEXT_COLOR, fontsize=10)

        # Leyenda (Películas / Series)
        leyenda = ax.legend(facecolor=AX_BG, edgecolor=GRID_COLOR, labelcolor=TEXT_COLOR)
        leyenda.get_frame().set_linewidth(0.8)

        # Un poco de espacio arriba para que no se corten los números
        ax.margins(y=0.15)
