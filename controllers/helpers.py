"""
Funciones auxiliares para controladores.
"""


def filtros_default() -> dict:
    """Filtros predeterminados vacíos."""
    return {"type": None, "pais": None, "min_year": None, "max_year": None}


def leer_filtros(fuente) -> dict:
    """Lee filtros globales desde un objeto de formulario, query args o dict JSON."""
    def get(k):
        if isinstance(fuente, dict):
            return fuente.get(k)
        if hasattr(fuente, "get"):
            return fuente.get(k)
        return None

    type_val = get("type")
    pais_val = get("pais")

    return {
        "type": type_val if type_val else None,
        "pais": pais_val if pais_val else None,
        "min_year": to_int(get("min_year")),
        "max_year": to_int(get("max_year")),
    }


def to_int(val):
    """Convierte un valor a entero seguro o retorna None."""
    try:
        return int(val)
    except (TypeError, ValueError):
        return None


def int_arg(args, name: str, default: int, min_val: int, max_val: int) -> int:
    """Extrae un argumento entero de query params dentro de un rango determinado."""
    try:
        v = int(args.get(name, default))
    except (TypeError, ValueError):
        v = default
    return max(min_val, min(max_val, v))
