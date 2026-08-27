"""
Paquete dedicado para la generación y gestión POO de gráficos.
"""

from charts.base import BaseChart
from charts.factory import CHARTS, ChartRegistry, chart_registry
from charts.service import ChartService

__all__ = ["BaseChart", "CHARTS", "ChartRegistry", "chart_registry", "ChartService"]
