# Autor: Lara Geovana
from routes.auth import auth_bp
from routes.autores import autores_bp
from routes.livros import livros_bp

__all__ = ["auth_bp", "autores_bp", "livros_bp"]
