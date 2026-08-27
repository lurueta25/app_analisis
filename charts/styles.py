"""
Estilos visuales y paleta de colores estilo Netflix para gráficos de Matplotlib/Seaborn.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

NETFLIX_RED = "#E50914"
FIG_BG = "#181818"
AX_BG = "#1F1F1F"
TEXT_COLOR = "#EAEAEA"
GRID_COLOR = "#3A3A3A"
MUTED_GRAY = "#4A4A4A"

RATINGS_ES = {
    "TV-Y": "Infantil",
    "TV-Y7": "Mayores de 7 años",
    "TV-Y7-FV": "Mayores de 7 (fantasía/violencia)",
    "TV-G": "Audiencia general",
    "TV-PG": "Guía parental sugerida",
    "TV-14": "Mayores de 14 años",
    "TV-MA": "Audiencia adulta",
    "G": "Audiencia general",
    "PG": "Guía parental",
    "PG-13": "Mayores de 13 (con supervisión)",
    "R": "Restringido (17+ con adulto)",
    "NC-17": "Solo mayores de 18",
    "NR": "No clasificado",
    "UR": "Sin clasificar",
}


def style_ax(ax):
    """Estilo base oscuro para cualquier eje."""
    ax.set_facecolor(AX_BG)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("bottom", "left"):
        ax.spines[lado].set_color(GRID_COLOR)
    ax.tick_params(colors=TEXT_COLOR, labelsize=10)
    for etiqueta in ax.get_xticklabels() + ax.get_yticklabels():
        etiqueta.set_color(TEXT_COLOR)


def style_title(ax, titulo: str):
    """Aplica título estilizado al eje."""
    ax.set_title(titulo, color=TEXT_COLOR, fontsize=14, fontweight="bold", pad=14)


def style_grid(ax, eje="x"):
    """Configura cuadrícula tenue sobre el eje especificado."""
    ax.grid(axis=eje, color=GRID_COLOR, linewidth=0.6, alpha=0.6)
    ax.set_axisbelow(True)


def barh_top(ax, data: list[dict], titulo: str):
    """Barras horizontales estándar para distribuciones [{name, count}] del modelo."""
    items = sorted(data, key=lambda x: x["count"])
    nombres = [item["name"] for item in items]
    conteos = [item["count"] for item in items]
    colores = sns.color_palette("Reds_r", n_colors=len(items))

    barras = ax.barh(nombres, conteos, color=colores, height=0.62)
    ax.bar_label(barras, padding=6, color=TEXT_COLOR, fontsize=10, fontweight="bold")

    style_ax(ax)
    style_title(ax, titulo)
    style_grid(ax)
    ax.set_xlabel("Número de producciones", color=TEXT_COLOR, fontsize=10)
    ax.margins(x=0.12)
