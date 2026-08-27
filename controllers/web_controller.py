"""
Controlador Web POO para las rutas HTML principales.
"""

from flask import Blueprint, render_template, request

from charts import CHARTS, ChartService
from models.netflix_model import FilterCriteria, NetflixRepository

web_bp = Blueprint("web", __name__)

repository = NetflixRepository()
chart_service = ChartService(repository=repository)


@web_bp.route("/")
def index():
    """Página principal de la aplicación."""
    default_filters = FilterCriteria()
    return render_template(
        "index.html",
        kpis=repository.get_summary(default_filters),
        opciones=CHARTS,
        filtros=repository.get_filtros_opciones(),
        seleccionadas=[],
        resultados=[],
        errores=[],
    )


@web_bp.route("/generar", methods=["POST"])
def generar():
    """Procesa la generación de gráficas desde el formulario síncrono."""
    seleccionadas = request.form.getlist("charts")
    filtros = FilterCriteria.from_dict(request.form)
    params_por_chart = {
        cid: chart_service.parse_params(cid, request.form) for cid in seleccionadas
    }

    resultados, errores = [], []
    for chart_id in seleccionadas:
        if chart_id not in CHARTS:
            continue
        try:
            imagen = chart_service.generar_grafica(chart_id, params_por_chart[chart_id], filtros)
        except Exception as exc:
            errores.append(f"{CHARTS[chart_id]['titulo']}: {exc}")
            continue
        resultados.append({
            "id": chart_id,
            "titulo": CHARTS[chart_id]["titulo"],
            "imagen": imagen,
            "params": params_por_chart[chart_id],
        })

    chart_service.limpiar_antiguas()

    return render_template(
        "index.html",
        kpis=repository.get_summary(filtros),
        opciones=CHARTS,
        filtros=repository.get_filtros_opciones(),
        resultados=resultados,
        errores=errores,
        seleccionadas=seleccionadas,
    )
