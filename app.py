# Autor: SEU NOME COMPLETO
import os
from flask import Flask, jsonify

from database import init_db
from routes import auth_bp, autores_bp, livros_bp


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "chave-secreta-biblioteca-avaliacao-4"
    )
    app.config["JSON_SORT_KEYS"] = False

    init_db()

    app.register_blueprint(auth_bp)
    app.register_blueprint(autores_bp)
    app.register_blueprint(livros_bp)

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"erro": "Requisição inválida (Bad Request)"}), 400

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"erro": "Recurso não encontrado (Not Found)"}), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"erro": "Método HTTP não permitido para esta rota"}), 405

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({"erro": "Erro interno no servidor"}), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
