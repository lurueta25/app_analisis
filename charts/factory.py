"""
Patrón Factory / Registry para la gestión e instanciación dinámica de gráficas.

Este archivo es el "catálogo central" de todas las gráficas del sistema.
En lugar de crear las gráficas a mano cada vez que se necesitan,
aquí se registran automáticamente y se pueden pedir por su nombre (chart_id).
"""

# Importamos Type para indicar que vamos a trabajar con clases (no con objetos).
from typing import Type

# Importamos la clase base de la que heredan todas las gráficas.
from charts.base import BaseChart

# Importamos todas las clases concretas de gráficas que existen en el sistema.
# Cada una de estas clases sabe cómo obtener datos y dibujar un tipo de gráfica.
from charts.generators import (
    GenrePairsChart,           # Gráfica de pares de géneros más comunes
    MovieDurationsChart,       # Histograma de duración de películas
    RatingsByTypeChart,        # Ratings agrupados por tipo (Movie / TV Show)
    ReleaseYearsChart,         # Evolución de estrenos por año
    SeasonsDistributionChart,  # Distribución de número de temporadas
    TopCastChart,              # Actores/actrices más frecuentes
    TopCountriesChart,         # Países que más producen contenido
    TopDirectorsChart,         # Directores más frecuentes
    TopGenresChart,            # Géneros más frecuentes
    TypeDistributionChart,     # Distribución Movie vs TV Show
)


class ChartRegistry:
    """
    Registro POO de estrategias de gráficas disponibles en el sistema.

    ¿Qué hace esta clase?
    - Guarda todas las gráficas disponibles en un diccionario.
    - Permite registrar nuevas gráficas.
    - Permite obtener una gráfica concreta por su identificador (chart_id).
    - Genera un diccionario listo para usar en las plantillas HTML (Jinja2).
    """

    def __init__(self) -> None:
        """
        Constructor de la clase.
        Se ejecuta automáticamente cuando creamos un ChartRegistry().

        Aquí:
        1. Creamos un diccionario vacío donde guardaremos las gráficas.
        2. Llamamos a _register_defaults() para cargar las 10 gráficas del sistema.
        """
        # Diccionario privado: clave = chart_id, valor = instancia de la gráfica
        self._charts: dict[str, BaseChart] = {}

        # Registramos automáticamente todas las gráficas predeterminadas
        self._register_defaults()

    def register(self, chart_instance: BaseChart) -> None:
        """
        Registra una instancia de gráfica en el catálogo.

        Parámetros:
        - chart_instance: un objeto de una clase que hereda de BaseChart
                          (por ejemplo, una instancia de TopGenresChart).

        Qué hace:
        - Guarda la gráfica usando su chart_id como clave.
        - Si ya existía una gráfica con el mismo id, la reemplaza.
        """
        self._charts[chart_instance.chart_id] = chart_instance

    def _register_defaults(self) -> None:
        """
        Método privado (empieza con _) que registra las gráficas
        que vienen por defecto en el sistema.

        No se llama desde fuera. Solo se usa internamente en el __init__.
        """
        # Lista de todas las clases de gráficas que queremos registrar
        default_classes: list[Type[BaseChart]] = [
            TypeDistributionChart,
            TopCountriesChart,
            TopGenresChart,
            TopDirectorsChart,
            TopCastChart,
            ReleaseYearsChart,
            MovieDurationsChart,
            SeasonsDistributionChart,
            GenrePairsChart,
            RatingsByTypeChart,
        ]

        # Recorremos cada clase, creamos una instancia y la registramos
        for cls in default_classes:
            inst = cls()          # Creamos un objeto de esa clase
            self.register(inst)   # Lo añadimos al diccionario

    def get_chart(self, chart_id: str) -> BaseChart | None:
        """
        Busca y devuelve una gráfica concreta por su identificador.

        Parámetros:
        - chart_id: el nombre único de la gráfica (ejemplo: "top_genres")

        Devuelve:
        - La instancia de la gráfica si existe.
        - None si no se encuentra esa gráfica.
        """
        return self._charts.get(chart_id)

    def get_all(self) -> dict[str, BaseChart]:
        """
        Devuelve el diccionario completo con todas las gráficas registradas.

        Útil si queremos recorrer todas las gráficas disponibles.
        """
        return self._charts

    def get_catalog_dict(self) -> dict[str, dict]:
        """
        Genera un diccionario listo para usar en las plantillas HTML (Jinja2).

        ¿Por qué existe este método?
        - En las vistas HTML no necesitamos el objeto completo de la gráfica.
        - Solo necesitamos el título, los parámetros configurables
          y una referencia a la instancia.

        Estructura que genera:
        {
            "top_genres": {
                "titulo": "Top Géneros",
                "params": {...},
                "funcion": <método draw>,
                "instance": <objeto de la gráfica>
            },
            ...
        }
        """
        return {
            cid: {
                "titulo": chart.titulo,          # Título legible para el usuario
                "params": chart.params_schema,   # Parámetros configurables
                "funcion": chart.draw,           # Referencia al método de dibujo
                "instance": chart,               # La instancia completa de la gráfica
            }
            for cid, chart in self._charts.items()
        }


# ============================================================
# INSTANCIA GLOBAL
# ============================================================
# Creamos UNA sola instancia del registro cuando se importa este archivo.
# Así todo el sistema comparte el mismo catálogo de gráficas.
chart_registry = ChartRegistry()

# Generamos el diccionario de catálogo listo para usar en las plantillas.
# Este CHARTS es el que se importa en los controladores y en las vistas.
CHARTS = chart_registry.get_catalog_dict()
