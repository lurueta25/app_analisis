"""
Re-exportación de catálogo de gráficas desde el registro POO.

Este archivo sirve como "puerta de entrada" al módulo de gráficas.
En lugar de que otros archivos tengan que importar directamente
desde charts.factory, pueden importar desde aquí de forma más limpia.
"""

# Importamos las dos cosas más importantes que crea el archivo factory.py:
# - CHARTS: un diccionario listo para usar en las plantillas HTML (Jinja2).
#           Contiene el título, descripción, parámetros e instancia de cada gráfica.
# - chart_registry: el objeto que gestiona el registro de todas las gráficas.
from charts.factory import CHARTS, chart_registry

# __all__ le dice a Python qué nombres se pueden importar cuando alguien hace:
# from charts import *
# Solo se exportarán CHARTS y chart_registry.
# Así controlamos qué se puede usar desde fuera de este módulo.
__all__ = ["CHARTS", "chart_registry"]"""
Re-exportación de catálogo de gráficas desde el registro POO.

Este archivo sirve como "puerta de entrada" al módulo de gráficas.
En lugar de que otros archivos tengan que importar directamente
desde charts.factory, pueden importar desde aquí de forma más limpia.
"""

# Importamos las dos cosas más importantes que crea el archivo factory.py:
# - CHARTS: un diccionario listo para usar en las plantillas HTML (Jinja2).
#           Contiene el título, descripción, parámetros e instancia de cada gráfica.
# - chart_registry: el objeto que gestiona el registro de todas las gráficas.
from charts.factory import CHARTS, chart_registry

# __all__ le dice a Python qué nombres se pueden importar cuando alguien hace:
# from charts import *
# Solo se exportarán CHARTS y chart_registry.
# Así controlamos qué se puede usar desde fuera de este módulo.
__all__ = ["CHARTS", "chart_registry"]
