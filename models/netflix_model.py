"""
Capa de Modelo y Dominio con enfoque Orientado a Objetos (POO).
Incluye el Value Object `FilterCriteria` y la clase `NetflixRepository`.
"""

import math
import re
from dataclasses import dataclass
from typing import Any, Optional

from pymongo import MongoClient

from config.config import Config


@dataclass
class FilterCriteria:
    """Value Object que encapsula y valida los parámetros de filtrado global."""

    type: Optional[str] = None
    pais: Optional[str] = None
    min_year: Optional[int] = None
    max_year: Optional[int] = None
    exact_year: Optional[int] = None
    genre: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Optional[dict]) -> "FilterCriteria":
        """Factory method para construir FilterCriteria desde un diccionario, query args o form."""
        if not data:
            return cls()

        def _get(k):
            if isinstance(data, dict):
                return data.get(k)
            if hasattr(data, "get"):
                return data.get(k)
            return None

        def _to_int(v):
            try:
                return int(v) if v is not None and str(v).strip() != "" else None
            except (ValueError, TypeError):
                return None

        type_val = _get("type")
        pais_val = _get("pais")
        genre_val = _get("genre")

        return cls(
            type=type_val if type_val else None,
            pais=pais_val if pais_val else None,
            min_year=_to_int(_get("min_year")),
            max_year=_to_int(_get("max_year")),
            exact_year=_to_int(_get("exact_year")),
            genre=genre_val if genre_val else None,
        )

    def to_mongo_match(self) -> dict[str, Any]:
        """Genera la etapa $match de MongoDB a partir de las propiedades del filtro."""
        match: dict[str, Any] = {}
        if self.type:
            match["type"] = self.type
        if self.pais:
            match["country"] = self.pais
        if self.genre:
            match["listed_in"] = self.genre

        if self.exact_year is not None:
            match["release_year"] = self.exact_year
        elif self.min_year is not None or self.max_year is not None:
            match["release_year"] = {}
            if self.min_year is not None:
                match["release_year"]["$gte"] = self.min_year
            if self.max_year is not None:
                match["release_year"]["$lte"] = self.max_year

        return match


class NetflixRepository:
    """
    Repositorio de datos POO encargada de gestionar el acceso y
    las agregaciones sobre la colección de MongoDB.
    """

    def __init__(self, config: type[Config] = Config) -> None:
        self.config = config
        self.client = MongoClient(self.config.MONGO_URI, tlsCAFile=self.config.TLS_CA_FILE)
        self.db = self.client[self.config.DB_NAME]
        self.collection = self.db[self.config.COLLECTION_NAME]

    @staticmethod
    def _sanitize_doc(doc: dict[str, Any]) -> dict[str, Any]:
        """Limpia valores float('nan') o incompatibles con JSON en los documentos."""
        clean = {}
        for k, v in doc.items():
            if isinstance(v, float) and (v != v or math.isnan(v)):
                clean[k] = None
            elif isinstance(v, dict):
                clean[k] = NetflixRepository._sanitize_doc(v)
            elif isinstance(v, list):
                clean_list = []
                for x in v:
                    if isinstance(x, float) and (x != x or math.isnan(x)):
                        clean_list.append(None)
                    elif isinstance(x, dict):
                        clean_list.append(NetflixRepository._sanitize_doc(x))
                    else:
                        clean_list.append(x)
                clean[k] = clean_list
            else:
                clean[k] = v
        return clean

    def _parse_filter(self, filtros: FilterCriteria | dict | None) -> FilterCriteria:
        """Asegura que el filtro sea una instancia de FilterCriteria."""
        if isinstance(filtros, FilterCriteria):
            return filtros
        return FilterCriteria.from_dict(filtros)

    def get_summary(self, filtros: FilterCriteria | dict | None = None) -> dict[str, int]:
        """KPIs principales respetando los criterios de filtrado."""
        filter_obj = self._parse_filter(filtros)
        match = filter_obj.to_mongo_match()
        return {
            "total_titles": self.collection.count_documents(match),
            "total_movies": self.collection.count_documents({**match, "type": "Movie"}),
            "total_tv_shows": self.collection.count_documents({**match, "type": "TV Show"}),
        }

    # Alias para compatibilidad
    get_sumary = get_summary

    def get_type_distribution(self, filtros: FilterCriteria | dict | None = None) -> dict[str, int]:
        """Distribución Películas vs Series."""
        filter_obj = self._parse_filter(filtros)
        pipeline = []
        match = filter_obj.to_mongo_match()
        if match:
            pipeline.append({"$match": match})
        pipeline.append({"$group": {"_id": "$type", "count": {"$sum": 1}}})
        results = list(self.collection.aggregate(pipeline))
        return {item["_id"]: item["count"] for item in results}

    def get_top_field_distribution(
        self, field: str, limit: int = 10, filtros: FilterCriteria | dict | None = None
    ) -> list[dict[str, Any]]:
        """Top distribución de un campo array (country, listed_in, director, cast)."""
        filter_obj = self._parse_filter(filtros)
        pipeline = []
        match = filter_obj.to_mongo_match()
        if match:
            pipeline.append({"$match": match})

        pipeline.extend([
            {"$unwind": f"${field}"},
            {"$match": {field: {"$nin": ["", None]}}},
            {"$group": {"_id": f"${field}", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": limit},
        ])

        results = list(self.collection.aggregate(pipeline))
        return [{"name": item["_id"], "count": item["count"]} for item in results]

    def get_release_years(
        self, min_year: int, max_year: int, filtros: FilterCriteria | dict | None = None
    ) -> list[dict[str, Any]]:
        """Distribución de estrenos por año en un rango determinado."""
        filter_obj = self._parse_filter(filtros)
        pipeline = [{"$match": {"release_year": {"$gte": min_year, "$lte": max_year}}}]
        match = filter_obj.to_mongo_match()
        if match:
            pipeline[0]["$match"].update(match)

        pipeline.extend([
            {"$group": {"_id": "$release_year", "count": {"$sum": 1}}},
            {"$sort": {"_id": 1}},
        ])
        results = list(self.collection.aggregate(pipeline))
        return [{"year": item["_id"], "count": item["count"]} for item in results]

    def get_movie_durations(self, filtros: FilterCriteria | dict | None = None) -> list[float]:
        """Lista de duraciones en minutos para películas."""
        filter_obj = self._parse_filter(filtros)
        query = {"type": "Movie", "duration": {"$regex": "min"}}
        query.update(filter_obj.to_mongo_match())

        docs = self.collection.find(query, {"duration": 1, "_id": 0})
        durations = []
        for doc in docs:
            m = re.search(r"(\d+)", doc.get("duration", ""))
            if m:
                durations.append(float(m.group(1)))
        return durations

    def get_ratings_by_type(
        self, limit: int = 8, filtros: FilterCriteria | dict | None = None
    ) -> dict[str, dict[str, int]]:
        """Conteo de clasificaciones por edad (rating) desglosadas por tipo."""
        filter_obj = self._parse_filter(filtros)
        match = filter_obj.to_mongo_match()

        pipeline = [
            {"$match": {"rating": {"$nin": [None, "", "nan"]}}},
            {"$group": {"_id": "$rating", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": limit},
        ]
        if match:
            pipeline[0]["$match"].update(match)

        top_ratings = [item["_id"] for item in self.collection.aggregate(pipeline)]

        pipeline = [
            {"$match": {"rating": {"$in": top_ratings}}},
            {"$group": {"_id": {"rating": "$rating", "type": "$type"}, "count": {"$sum": 1}}},
        ]
        if match:
            pipeline[0]["$match"].update(match)
        results = list(self.collection.aggregate(pipeline))

        ratings = {r: {"Movie": 0, "TV Show": 0} for r in top_ratings}
        for item in results:
            rating, tipo = item["_id"]["rating"], item["_id"]["type"]
            if rating in ratings and tipo in ratings[rating]:
                ratings[rating][tipo] = item["count"]
        return ratings

    def get_top_directors(
        self, limit: int = 5, filtros: FilterCriteria | dict | None = None
    ) -> list[dict[str, Any]]:
        """Top directores."""
        return self.get_top_field_distribution("director", limit=limit, filtros=filtros)

    def get_top_cast(
        self, limit: int = 5, filtros: FilterCriteria | dict | None = None
    ) -> list[dict[str, Any]]:
        """Top actores."""
        return self.get_top_field_distribution("cast", limit=limit, filtros=filtros)

    def get_seasons_distribution(
        self, filtros: FilterCriteria | dict | None = None
    ) -> list[dict[str, Any]]:
        """Distribución de temporadas de series."""
        filter_obj = self._parse_filter(filtros)
        query = {"type": "TV Show", "duration": {"$regex": "Season"}}
        query.update(filter_obj.to_mongo_match())

        docs = self.collection.find(query, {"duration": 1, "_id": 0})
        conteo = {}
        for doc in docs:
            m = re.search(r"(\d+)", doc.get("duration", ""))
            if m:
                n = int(m.group(1))
                conteo[n] = conteo.get(n, 0) + 1

        return [{"seasons": n, "count": c} for n, c in sorted(conteo.items())]

    def get_genre_pairs(
        self, limit: int = 8, filtros: FilterCriteria | dict | None = None
    ) -> list[dict[str, Any]]:
        """Pares de géneros más frecuentes."""
        filter_obj = self._parse_filter(filtros)
        match = filter_obj.to_mongo_match()
        pipeline = []
        if match:
            pipeline.append({"$match": match})

        pipeline.extend([
            {"$match": {"listed_in": {"$exists": True, "$ne": []}}},
            {
                "$project": {
                    "pares": {
                        "$reduce": {
                            "input": {"$range": [0, {"$subtract": [{"$size": "$listed_in"}, 1]}]},
                            "initialValue": [],
                            "in": {
                                "$concatArrays": [
                                    "$$value",
                                    {
                                        "$map": {
                                            "input": {
                                                "$range": [
                                                    {"$add": ["$$this", 1]},
                                                    {"$size": "$listed_in"},
                                                ]
                                            },
                                            "as": "j",
                                            "in": {
                                                "$sortArray": {
                                                    "input": [
                                                        {"$arrayElemAt": ["$listed_in", "$$this"]},
                                                        {"$arrayElemAt": ["$listed_in", "$$j"]},
                                                    ],
                                                    "sortBy": 1,
                                                }
                                            },
                                        }
                                    },
                                ]
                            },
                        }
                    }
                }
            },
            {"$unwind": "$pares"},
            {"$group": {"_id": "$pares", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": limit},
        ])

        results = list(self.collection.aggregate(pipeline))
        return [{"name": " + ".join(item["_id"]), "count": item["count"]} for item in results]

    def search_titles(
        self,
        query: Optional[str] = None,
        filtros: FilterCriteria | dict | None = None,
        page: int = 1,
        per_page: int = 12,
    ) -> dict[str, Any]:
        """Búsqueda dinámica de títulos con paginación y sanitizado de NaN."""
        filter_obj = self._parse_filter(filtros)
        match_query = filter_obj.to_mongo_match()

        if query and query.strip():
            regex = re.compile(re.escape(query.strip()), re.IGNORECASE)
            match_query["$or"] = [
                {"title": {"$regex": regex}},
                {"description": {"$regex": regex}},
                {"director": {"$regex": regex}},
                {"cast": {"$regex": regex}},
            ]

        total = self.collection.count_documents(match_query)
        pages = max(1, (total + per_page - 1) // per_page)
        skip = (max(1, page) - 1) * per_page

        cursor = (
            self.collection.find(match_query, {"_id": 0})
            .sort("release_year", -1)
            .skip(skip)
            .limit(per_page)
        )

        items = [self._sanitize_doc(doc) for doc in cursor]
        return {
            "total": total,
            "page": page,
            "pages": pages,
            "per_page": per_page,
            "items": items,
        }

    def get_filtros_opciones(self) -> dict[str, Any]:
        """Opciones disponibles para selects de filtros."""
        paises = sorted(self.collection.distinct("country"))
        paises = [p for p in paises if p]

        generos = sorted(self.collection.distinct("listed_in"))
        generos = [g for g in generos if g]

        anios = sorted(self.collection.distinct("release_year"), reverse=True)
        anios = [a for a in anios if isinstance(a, int)]

        min_year = min(anios) if anios else 1925
        max_year = max(anios) if anios else 2020

        return {
            "paises": paises,
            "generos": generos,
            "anios": anios,
            "min_year": min_year,
            "max_year": max_year,
        }


# Alias de clase para mantener compatibilidad total
NetflixModel = NetflixRepository
