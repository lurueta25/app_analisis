"""
Clase base abstracta (ABC) para todas las gráficas del sistema.
Define el contrato POO con metadatos de descripción y métodos `fetch_data` y `draw`.
"""

# Importamos las herramientas necesarias:
# - ABC y abstractmethod: nos permiten crear una clase "plantilla" que no se puede usar directamente.
# - Any: tipo genérico de Python para indicar que puede ser cualquier cosa.
# - matplotlib.pyplot: la librería que usamos para dibujar las gráficas.
# - FilterCriteria y NetflixRepository: clases de nuestro proyecto para filtrar datos y consultar MongoDB.
from abc import ABC, abstractmethod
from typing import Any
import matplotlib.pyplot as plt
from models.netflix_model import FilterCriteria, NetflixRepository


class BaseChart(ABC):
    """
    Clase base abstracta para implementar el patrón Strategy en las gráficas.

    ¿Qué significa esto?
    - Esta clase NO se usa directamente.
    - Sirve como "plantilla" o "contrato".
    - Todas las gráficas concretas (Top Géneros, Distribución por Tipo, etc.)
      deben heredar de esta clase e implementar obligatoriamente los métodos
      que están marcados como @abstractmethod.

    Así garantizamos que TODAS las gráficas tengan la misma estructura
    y se puedan usar de la misma forma en el resto del sistema.
    """

    # Identificador único de la gráfica (ejemplo: "top_genres")
    # Se usa para buscarla en el registro y en la API.
    chart_id: str

    # Título que se muestra al usuario en la interfaz.
    titulo: str

    # Descripción corta que explica qué hace la gráfica.
    descripcion: str

    # Diccionario que define los parámetros configurables de la gráfica.
    # Ejemplo: {"top": {"label": "Top N", "default": 10, "min": 3, "max": 20}}
    # Si una gráfica no necesita parámetros, se deja vacío {}.
    params_schema: dict[str, dict[str, Any]] = {}

    @abstractmethod
    def fetch_data(
        self, repository: NetflixRepository, filtros: FilterCriteria, **params: Any
    ) -> Any:
        """
        Método OBLIGATORIO que cada gráfica debe implementar.

        ¿Qué hace?
        - Consulta la base de datos (a través del repository)
          para obtener los datos que necesita dibujar.
        - Aplica los filtros que el usuario haya elegido
          (tipo, país, años, género, etc.).
        - Puede recibir parámetros extra (como "top=10" o "bins=30").

        Devuelve:
        - Los datos listos para dibujar (puede ser una lista, un diccionario, etc.).
        """
        pass  # Aquí no hay código porque cada gráfica concreta lo implementará a su manera

    @abstractmethod
    def draw(self, ax: plt.Axes, data: Any, **params: Any) -> None:
        """
        Método OBLIGATORIO que cada gráfica debe implementar.

        ¿Qué hace?
        - Recibe los datos que se obtuvieron en fetch_data.
        - Dibuja esos datos sobre el eje (ax) de Matplotlib.
        - Aquí se escribe todo el código de dibujo:
          barras, líneas, pastel, histograma, etc.

        Parámetros:
        - ax: el "lienzo" donde se va a dibujar (lo crea ChartService).
        - data: los datos que trajo fetch_data.
        - **params: parámetros configurables (top, bins, etc.).
        """
        pass  # Cada gráfica concreta escribe aquí su propio código de dibujo

    def render(
        self, repository: NetflixRepository, ax: plt.Axes, filtros: FilterCriteria, **params: Any
    ) -> None:
        """
        Método de plantilla (Template Method).

        Este método YA está implementado y NO hay que sobrescribirlo.

        ¿Qué hace?
        1. Llama a fetch_data para obtener los datos de MongoDB.
        2. Pasa esos datos a draw para que se dibujen en el gráfico.

        Gracias a este método, el resto del sistema (ChartService)
        solo tiene que llamar a chart.render(...) y todo funciona,
        sin importar qué gráfica concreta se esté usando.
        """
        # Paso 1: obtenemos los datos desde la base de datos
        data = self.fetch_data(repository, filtros, **params)

        # Paso 2: dibujamos los datos en el eje de Matplotlib
        self.draw(ax, data, **params)
