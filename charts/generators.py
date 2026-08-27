"""
Clases concretas de visualización de datos derivadas de `BaseChart`.
"""

from typing import Any

import matplotlib.pyplot as plt
import seaborn as sns

from charts.base import BaseChart
from charts.styles import (
    AX_BG,
    FIG_BG,
    GRID_COLOR,
    MUTED_GRAY,
    NETFLIX_RED,
    RATINGS_ES,
    TEXT_COLOR,
    barh_top,
    style_ax,
    style_grid,
    style_title,
)
from models.netflix_model import FilterCriteria, NetflixRepository


class TypeDistributionChart(BaseChart):
    chart_id = "type_distribution"
    titulo = "Películas vs Series (donut)"
    descripcion = "Representa la proporción comparativa entre Películas (formatos unitarios) y Series de TV (formatos por episodios) en el catálogo."
    params_schema = {}

    def fetch_data(
        self, repository: NetflixRepository, filtros: FilterCriteria, **params: Any
    ) -> dict:
        return repository.get_type_distribution(filtros=filtros)

    def draw(self, ax: plt.Axes, data: dict, **params: Any) -> None:
        valores = list(data.values())
        etiquetas = list(data.keys())
        colores = [NETFLIX_RED, MUTED_GRAY]

        wedges, textos_labels, textos_pct = ax.pie(
            valores,
            labels=etiquetas,
            autopct="%1.1f%%",
            startangle=90,
            colors=colores[: len(valores)],
            pctdistance=0.78,
            labeldistance=1.12,
            wedgeprops={"width": 0.45, "edgecolor": FIG_BG, "linewidth": 2},
        )

        for texto in textos_labels:
            texto.set_color(TEXT_COLOR)
            texto.set_fontsize(12)
            texto.set_fontweight("bold")

        for texto in textos_pct:
            texto.set_color("white")
            texto.set_fontsize(11)
            texto.set_fontweight("bold")

        total = sum(valores)
        ax.text(
            0,
            0,
            f"{total:,}\ntítulos",
            ha="center",
            va="center",
            color=TEXT_COLOR,
            fontsize=13,
            fontweight="bold",
        )

        style_title(ax, "Películas vs Series")


class TopCountriesChart(BaseChart):
    chart_id = "top_countries"
    titulo = "Países Productores"
    descripcion = "Identifica los principales países y centros de producción audiovisual con mayor volumen de obras catalogadas."
    params_schema = {
        "top": {"label": "Top N países", "default": 5, "min": 3, "max": 20},
    }

    def fetch_data(
        self, repository: NetflixRepository, filtros: FilterCriteria, **params: Any
    ) -> list[dict]:
        top = params.get("top", 5)
        return repository.get_top_field_distribution("country", limit=top, filtros=filtros)

    def draw(self, ax: plt.Axes, data: list[dict], **params: Any) -> None:
        top = params.get("top", 5)
        barh_top(ax, data[:top], f"Países Productores (Top {top})")


class TopGenresChart(BaseChart):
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
        return repository.get_top_field_distribution("listed_in", limit=top, filtros=filtros)

    def draw(self, ax: plt.Axes, data: list[dict], **params: Any) -> None:
        top = params.get("top", 5)
        barh_top(ax, data[:top], f"Top Géneros (Top {top})")


class TopDirectorsChart(BaseChart):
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


class TopCastChart(BaseChart):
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


class ReleaseYearsChart(BaseChart):
    chart_id = "release_years"
    titulo = "Estrenos por Año"
    descripcion = "Analiza la tendencia temporal y la curva histórica del volumen de lanzamientos agregados a lo largo de los años."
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
        if not data:
            raise ValueError("No hay estrenos en ese rango de años.")
        return data

    def draw(self, ax: plt.Axes, data: list[dict], **params: Any) -> None:
        anios = [item["year"] for item in data]
        conteos = [item["count"] for item in data]
        min_anio, max_anio = min(anios), max(anios)

        ax.plot(anios, conteos, marker="o", markersize=5, linewidth=2, color=NETFLIX_RED)
        ax.fill_between(anios, conteos, color=NETFLIX_RED, alpha=0.15)

        style_ax(ax)
        style_title(ax, f"Estrenos entre {min_anio} y {max_anio}")
        style_grid(ax, eje="y")
        ax.set_xlabel("Año", color=TEXT_COLOR, fontsize=10)
        ax.set_ylabel("Número de estrenos", color=TEXT_COLOR, fontsize=10)


class MovieDurationsChart(BaseChart):
    chart_id = "movie_durations"
    titulo = "Duración de Películas"
    descripcion = "Muestra la distribución de frecuencia en minutos de las películas y calcula la duración promedio en el catálogo."
    params_schema = {
        "bins": {"label": "Número de barras", "default": 30, "min": 5, "max": 80},
    }

    def fetch_data(
        self, repository: NetflixRepository, filtros: FilterCriteria, **params: Any
    ) -> list[float]:
        return repository.get_movie_durations(filtros=filtros)

    def draw(self, ax: plt.Axes, data: list[float], **params: Any) -> None:
        bins = params.get("bins", 30)
        sns.histplot(
            data,
            bins=bins,
            kde=True,
            ax=ax,
            color=NETFLIX_RED,
            edgecolor=FIG_BG,
            alpha=0.85,
        )
        if ax.get_lines():
            ax.get_lines()[0].set_color("white")
            ax.get_lines()[0].set_linewidth(1.5)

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

        style_ax(ax)
        style_title(ax, "Duración de Películas (minutos)")
        style_grid(ax, eje="y")
        ax.set_xlabel("Duración (minutos)", color=TEXT_COLOR, fontsize=10)
        ax.set_ylabel("Frecuencia", color=TEXT_COLOR, fontsize=10)


class SeasonsDistributionChart(BaseChart):
    chart_id = "seasons_distribution"
    titulo = "Temporadas de Series"
    descripcion = "Clasifica el formato de las Series de TV según el número total de temporadas lanzadas (1, 2, 3 o más)."
    params_schema = {}

    def fetch_data(
        self, repository: NetflixRepository, filtros: FilterCriteria, **params: Any
    ) -> list[dict]:
        return repository.get_seasons_distribution(filtros=filtros)

    def draw(self, ax: plt.Axes, data: list[dict], **params: Any) -> None:
        anios = [str(item["seasons"]) for item in data]
        conteos = [item["count"] for item in data]
        colores = sns.color_palette("Reds_r", n_colors=len(anios) if anios else 1)

        barras = ax.bar(anios, conteos, color=colores, width=0.6)
        ax.bar_label(barras, padding=3, color=TEXT_COLOR, fontsize=10, fontweight="bold")

        style_ax(ax)
        style_title(ax, "Distribución de Temporadas (Series)")
        style_grid(ax, eje="y")
        ax.set_xlabel("Número de temporadas", color=TEXT_COLOR, fontsize=10)
        ax.set_ylabel("Cantidad de series", color=TEXT_COLOR, fontsize=10)


class GenrePairsChart(BaseChart):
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


class RatingsByTypeChart(BaseChart):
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
        orden = list(data.keys())
        movies = [data[r]["Movie"] for r in orden]
        tv_shows = [data[r]["TV Show"] for r in orden]

        x = range(len(orden))
        ancho = 0.38
        b1 = ax.bar(
            [i - ancho / 2 for i in x],
            movies,
            width=ancho,
            label="Películas",
            color=NETFLIX_RED,
        )
        b2 = ax.bar(
            [i + ancho / 2 for i in x],
            tv_shows,
            width=ancho,
            label="Series",
            color=MUTED_GRAY,
        )
        ax.bar_label(b1, padding=3, color=TEXT_COLOR, fontsize=9)
        ax.bar_label(b2, padding=3, color=TEXT_COLOR, fontsize=9)

        ax.set_xticks(list(x))
        etiquetas_es = [RATINGS_ES.get(r, r) for r in orden]
        ax.set_xticklabels(etiquetas_es, rotation=30, ha="right")

        style_ax(ax)
        style_title(ax, "Clasificación por Edades (Rating) por Tipo")
        style_grid(ax, eje="y")
        ax.set_xlabel("Clasificación (Rating)", color=TEXT_COLOR, fontsize=10)
        ax.set_ylabel("Cantidad", color=TEXT_COLOR, fontsize=10)
        leyenda = ax.legend(facecolor=AX_BG, edgecolor=GRID_COLOR, labelcolor=TEXT_COLOR)
        leyenda.get_frame().set_linewidth(0.8)
        ax.margins(y=0.15)
