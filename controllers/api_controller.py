"""
Controlador API REST POO para solicitudes JSON.
"""

from flask import Blueprint, jsonify, request

from charts import CHARTS, ChartService
from controllers.helpers import int_arg
from models.netflix_model import FilterCriteria, NetflixRepository

api_bp = Blueprint("api", __name__, url_prefix="/api")

repository = NetflixRepository()
chart_service = ChartService(repository=repository)


@api_bp.route("/grafica", methods=["POST"])
def api_grafica():
    """Endpoint AJAX para generar una gráfica dinámicamente."""
    try:
        data = request.get_json(silent=True) or {}
        chart_id = data.get("chart")

        if chart_id not in CHARTS:
            return jsonify({"error": f"Gráfica desconocida: {chart_id}"}), 400

        params = chart_service.parse_params(chart_id, data.get("params") or {})
        filtros = FilterCriteria.from_dict(data.get("filtros") or {})

        imagen = chart_service.generar_grafica(chart_id, params, filtros)
        chart_service.limpiar_antiguas()

        return jsonify({
            "id": chart_id,
            "titulo": CHARTS[chart_id]["titulo"],
            "imagen": imagen,
            "params": params,
        })
    except Exception as exc:
        return jsonify({"error": f"Error al generar gráfica: {str(exc)}"}), 500


@api_bp.route("/filtros", methods=["GET"])
def api_filtros():
    """Retorna las opciones disponibles para los filtros."""
    try:
        return jsonify(repository.get_filtros_opciones())
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@api_bp.route("/titulos", methods=["GET"])
def api_titulos():
    """Endpoint de búsqueda dinámica y paginada de títulos."""
    try:
        query = request.args.get("q", "")
        page = int_arg(request.args, "page", 1, 1, 1000)
        limit = int_arg(request.args, "limit", 12, 1, 50)
        filtros = FilterCriteria.from_dict(request.args)
        resultado = repository.search_titles(query=query, filtros=filtros, page=page, per_page=limit)
        return jsonify(resultado)
    except Exception as exc:
        return jsonify({"error": f"Error en consulta de títulos: {str(exc)}"}), 500


@api_bp.route("/analitica/resumen", methods=["GET"])
def analitica_resumen():
    try:
        filtros = FilterCriteria.from_dict(request.args)
        datos = repository.get_summary(filtros)
        return jsonify({**datos, "titulo": "Resumen"})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@api_bp.route("/analitica/paises", methods=["GET"])
def analitica_paises():
    try:
        filtros = FilterCriteria.from_dict(request.args)
        limit = int_arg(request.args, "limit", 5, 1, 50)
        data = repository.get_top_field_distribution("country", limit=limit, filtros=filtros)
        return jsonify({"titulo": "Países Productores", "items": data})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@api_bp.route("/analitica/generos", methods=["GET"])
def analitica_generos():
    try:
        filtros = FilterCriteria.from_dict(request.args)
        limit = int_arg(request.args, "limit", 5, 1, 50)
        data = repository.get_top_field_distribution("listed_in", limit=limit, filtros=filtros)
        return jsonify({"titulo": "Top Géneros", "items": data})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@api_bp.route("/analitica/directores", methods=["GET"])
def analitica_directores():
    try:
        filtros = FilterCriteria.from_dict(request.args)
        limit = int_arg(request.args, "limit", 5, 1, 50)
        data = repository.get_top_directors(limit=limit, filtros=filtros)
        return jsonify({"titulo": "Top Directores", "items": data})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@api_bp.route("/analitica/actores", methods=["GET"])
def analitica_actores():
    try:
        filtros = FilterCriteria.from_dict(request.args)
        limit = int_arg(request.args, "limit", 5, 1, 50)
        data = repository.get_top_cast(limit=limit, filtros=filtros)
        return jsonify({"titulo": "Top Actores", "items": data})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@api_bp.route("/analitica/tendencia", methods=["GET"])
def analitica_tendencia():
    try:
        filtros = FilterCriteria.from_dict(request.args)
        min_year = int_arg(request.args, "min_year", 1925, 1925, 2019)
        max_year = int_arg(request.args, "max_year", 2019, 1925, 2019)
        data = repository.get_release_years(min_year, max_year, filtros=filtros)
        return jsonify({"titulo": "Estrenos por Año", "items": data})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@api_bp.route("/analitica/ratings", methods=["GET"])
def analitica_ratings():
    try:
        filtros = FilterCriteria.from_dict(request.args)
        limit = int_arg(request.args, "limit", 8, 1, 20)
        data = repository.get_ratings_by_type(limit=limit, filtros=filtros)
        return jsonify({"titulo": "Ratings por Tipo", "items": data})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@api_bp.route("/analitica/temporadas", methods=["GET"])
def analitica_temporadas():
    try:
        filtros = FilterCriteria.from_dict(request.args)
        data = repository.get_seasons_distribution(filtros=filtros)
        return jsonify({"titulo": "Temporadas de Series", "items": data})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@api_bp.route("/analitica/generos_pares", methods=["GET"])
def analitica_generos_pares():
    try:
        filtros = FilterCriteria.from_dict(request.args)
        limit = int_arg(request.args, "limit", 8, 1, 30)
        data = repository.get_genre_pairs(limit=limit, filtros=filtros)
        return jsonify({"titulo": "Géneros Combinados", "items": data})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500
