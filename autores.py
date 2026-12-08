# Autor: Lara Geovana Elias Silva
import sqlite3
from flask import Blueprint, jsonify, request

from database import get_db_connection

autores_bp = Blueprint("autores", __name__)


@autores_bp.route("/autores", methods=["GET"])
def listar_autores():
    conn = get_db_connection()
    autores = conn.execute(
        "SELECT id, nome, nacionalidade FROM autores ORDER BY id ASC"
    ).fetchall()
    conn.close()

    return jsonify([dict(autor) for autor in autores]), 200


@autores_bp.route("/autores/<int:autor_id>", methods=["GET"])
def obter_autor(autor_id):
    conn = get_db_connection()
    autor = conn.execute(
        "SELECT id, nome, nacionalidade FROM autores WHERE id = ?",
        (autor_id,),
    ).fetchone()
    conn.close()

    if not autor:
        return jsonify({"erro": f"Autor com id {autor_id} não encontrado"}), 404

    return jsonify(dict(autor)), 200


@autores_bp.route("/autores", methods=["POST"])
def criar_autor():
    dados = request.get_json(silent=True) or {}
    nome = (dados.get("nome") or "").strip()
    nacionalidade = dados.get("nacionalidade")

    if not nome:
        return jsonify({"erro": "O campo 'nome' é obrigatório"}), 400

    if nacionalidade is not None:
        nacionalidade = str(nacionalidade).strip() or None

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
        (nome, nacionalidade),
    )
    conn.commit()
    autor_id = cursor.lastrowid

    autor = conn.execute(
        "SELECT id, nome, nacionalidade FROM autores WHERE id = ?",
        (autor_id,),
    ).fetchone()
    conn.close()

    return jsonify(dict(autor)), 201


@autores_bp.route("/autores/<int:autor_id>", methods=["PUT"])
def atualizar_autor(autor_id):
    dados = request.get_json(silent=True) or {}

    conn = get_db_connection()
    autor_atual = conn.execute(
        "SELECT id, nome, nacionalidade FROM autores WHERE id = ?",
        (autor_id,),
    ).fetchone()

    if not autor_atual:
        conn.close()
        return jsonify({"erro": f"Autor com id {autor_id} não encontrado"}), 404

    nome = (dados.get("nome") if "nome" in dados else autor_atual["nome"]) or ""
    nome = nome.strip()
    if not nome:
        conn.close()
        return jsonify({"erro": "O campo 'nome' não pode ser vazio"}), 400

    if "nacionalidade" in dados:
        nacionalidade = str(dados["nacionalidade"]).strip() if dados["nacionalidade"] is not None else None
        nacionalidade = nacionalidade or None
    else:
        nacionalidade = autor_atual["nacionalidade"]

    conn.execute(
        "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
        (nome, nacionalidade, autor_id),
    )
    conn.commit()

    autor_atualizado = conn.execute(
        "SELECT id, nome, nacionalidade FROM autores WHERE id = ?",
        (autor_id,),
    ).fetchone()
    conn.close()

    return jsonify(dict(autor_atualizado)), 200


@autores_bp.route("/autores/<int:autor_id>", methods=["DELETE"])
def excluir_autor(autor_id):
    conn = get_db_connection()
    autor = conn.execute(
        "SELECT id, nome, nacionalidade FROM autores WHERE id = ?",
        (autor_id,),
    ).fetchone()

    if not autor:
        conn.close()
        return jsonify({"erro": f"Autor com id {autor_id} não encontrado"}), 404

    try:
        conn.execute("DELETE FROM autores WHERE id = ?", (autor_id,))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({
            "erro": "Não é possível excluir o autor pois existem livros vinculados a ele"
        }), 409

    conn.close()
    return jsonify({"mensagem": f"Autor {autor_id} excluído com sucesso"}), 200
