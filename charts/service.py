"""
Servicio encargado de orquestar la ejecución POO de las gráficas,
el renderizado con Matplotlib y la administración de archivos estáticos PNG.
"""

import os
import uuid
from typing import Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from charts.factory import ChartRegistry, chart_registry
from charts.styles import FIG_BG
from models.netflix_model import FilterCriteria, NetflixRepository

OUTPUT_DIR = os.path.join("static", "charts")


class ChartService:
    """
    Servicio de aplicación POO para orquestar la generación de gráficos.
    Inyecta `NetflixRepository` y `ChartRegistry`.
    """

    def __init__(
        self,
        repository: Optional[NetflixRepository] = None,
        registry: Optional[ChartRegistry] = None,
    ) -> None:
        self.repository = repository or NetflixRepository()
        self.registry = registry or chart_registry
        os.makedirs(OUTPUT_DIR, exist_ok=True)

    def parse_params(self, chart_id: str, fuente: dict) -> dict:
        """Extrae y valida los parámetros solicitados contra el esquema de la gráfica."""
        params = {}
        chart = self.registry.get_chart(chart_id)
        if not chart:
            return params

        for nombre, spec in chart.params_schema.items():
            raw = fuente.get(f"{chart_id}__{nombre}", fuente.get(nombre))
            try:
                valor = int(raw)
            except (TypeError, ValueError):
                valor = spec["default"]
            params[nombre] = max(spec["min"], min(spec["max"], valor))
        return params

    def generar_grafica(
        self, chart_id: str, params: dict, filtros: FilterCriteria | dict | None
    ) -> str:
        """
        Ejecuta la estrategia de gráfica solicitada, la renderiza en una figura
        y guarda la imagen PNG resultante.
        """
        chart = self.registry.get_chart(chart_id)
        if not chart:
            raise ValueError(f"Gráfica no soportada: {chart_id}")

        filter_obj = (
            filtros if isinstance(filtros, FilterCriteria) else FilterCriteria.from_dict(filtros)
        )

        fig, ax = plt.subplots(figsize=(11, 6.5), facecolor=FIG_BG)
        try:
            chart.render(self.repository, ax, filter_obj, **params)
            fig.tight_layout()

            filename = f"{chart_id}_{uuid.uuid4().hex[:6]}.png"
            filepath = os.path.join(OUTPUT_DIR, filename)
            fig.savefig(
                filepath,
                dpi=120,
                bbox_inches="tight",
                facecolor=fig.get_facecolor(),
            )
            return f"static/charts/{filename}"
        finally:
            plt.close(fig)

    def limpiar_antiguas(self, keep: int = 20) -> None:
        """Limpia los archivos de imagen antiguos guardados."""
        if not os.path.exists(OUTPUT_DIR):
            return
        archivos = sorted(
            (os.path.join(OUTPUT_DIR, f) for f in os.listdir(OUTPUT_DIR)),
            key=os.path.getmtime,
            reverse=True,
        )
        for viejo in archivos[keep:]:
            try:
                os.remove(viejo)
            except OSError:
                pass
