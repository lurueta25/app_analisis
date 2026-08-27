"""
Clase base abstracta (ABC) para todas las gráficas del sistema.
Define el contrato POO con metadatos de descripción y métodos `fetch_data` y `draw`.
"""

from abc import ABC, abstractmethod
from typing import Any

import matplotlib.pyplot as plt

from models.netflix_model import FilterCriteria, NetflixRepository


class BaseChart(ABC):
    """
    Clase base abstracta para implementar el patrón Strategy en las gráficas.
    Cada gráfica concreta debe definir sus metadatos, descripción informativa y trazado.
    """

    chart_id: str
    titulo: str
    descripcion: str
    params_schema: dict[str, dict[str, Any]] = {}

    @abstractmethod
    def fetch_data(
        self, repository: NetflixRepository, filtros: FilterCriteria, **params: Any
    ) -> Any:
        """Obtiene los datos necesarios desde el repositorio."""
        pass

    @abstractmethod
    def draw(self, ax: plt.Axes, data: Any, **params: Any) -> None:
        """Traza los datos recibidos sobre el eje de Matplotlib."""
        pass

    def render(
        self, repository: NetflixRepository, ax: plt.Axes, filtros: FilterCriteria, **params: Any
    ) -> None:
        """Template method que orquesta la obtención de datos y trazado."""
        data = self.fetch_data(repository, filtros, **params)
        self.draw(ax, data, **params)
