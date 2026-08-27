"""
Patrón Factory / Registry para la gestión e instanciación dinámica de gráficas.
"""

from typing import Type

from charts.base import BaseChart
from charts.generators import (
    GenrePairsChart,
    MovieDurationsChart,
    RatingsByTypeChart,
    ReleaseYearsChart,
    SeasonsDistributionChart,
    TopCastChart,
    TopCountriesChart,
    TopDirectorsChart,
    TopGenresChart,
    TypeDistributionChart,
)


class ChartRegistry:
    """Registro POO de estrategias de gráficas disponibles en el sistema."""

    def __init__(self) -> None:
        self._charts: dict[str, BaseChart] = {}
        self._register_defaults()

    def register(self, chart_instance: BaseChart) -> None:
        """Registra una instancia de gráfica."""
        self._charts[chart_instance.chart_id] = chart_instance

    def _register_defaults(self) -> None:
        """Registra las clases de gráficas predeterminadas del sistema."""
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
        for cls in default_classes:
            inst = cls()
            self.register(inst)

    def get_chart(self, chart_id: str) -> BaseChart | None:
        """Retorna la estrategia de gráfica según su identificador."""
        return self._charts.get(chart_id)

    def get_all(self) -> dict[str, BaseChart]:
        """Retorna todas las gráficas registradas."""
        return self._charts

    def get_catalog_dict(self) -> dict[str, dict]:
        """Genera el diccionario de catálogo compatible con vistas Jinja2."""
        return {
            cid: {
                "titulo": chart.titulo,
                "params": chart.params_schema,
                "funcion": chart.draw,
                "instance": chart,
            }
            for cid, chart in self._charts.items()
        }


# Instancia global del registro de gráficas
chart_registry = ChartRegistry()
CHARTS = chart_registry.get_catalog_dict()
