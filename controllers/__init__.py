"""
Paquete controladores que contiene las rutas Web y API REST.
"""

from controllers.api_controller import api_bp
from controllers.web_controller import web_bp

__all__ = ["web_bp", "api_bp"]
