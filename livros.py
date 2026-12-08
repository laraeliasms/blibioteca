# Autor: Lara
from flask import Blueprint, jsonify, request

from database import get_db_connection
from routes.auth import admin_required

livros_bp = Blueprint("livros", __name__)

QUERY_LIVROS_COM_AUTOR = """
    SELECT
        livros.id,
        livros.titulo,
        livros.ano,
        livros.autor_id,
        autores.nome AS autor_nome,
        autores.nacionalidade AS autor_nacionalidade
    FROM livros
    INNER JOIN autores ON livros.autor_id = autores.id
"""


def _formatar_livro(row):
    return {
        "id": row["id"],
        "titulo": row["titulo"],
        "ano": row["ano"],
        "autor_id": row["autor_id"],
        "autor": {
            "id": row["autor_id"],
            "nome": row["autor_nome"],
            "nacionalidade": row["autor_nacionalidade"],
        },
    }


@livros_bp.route("/livros", methods=["GET"])
def listar_livros():
    conn = get_db_connection()
    rows = conn.execute(f"{QUERY_LIVROS_COM_AUTOR} ORDER BY livros.id ASC").fetchall()
    conn.close()

    return jsonify([_formatar_livro(row) for row in rows]), 200


@livros_bp.route("/livros/<int:livro_id>", methods=["GET"])
def obter_livro(livro_id):
    conn = get_db_connection()
    row = conn.execute(
        f"{QUERY_LIVROS_COM_AUTOR} WHERE livros.id = ?",
        (livro_id,),
    ).fetchone()
    conn.close()

    if not row:
        return jsonify({"erro": f"Livro com id {livro_id} não encontrado"}), 404

    return jsonify(_formatar_livro(row)), 200


@livros_bp.route("/livros", methods=["POST"])
@admin_required
def criar_livro():
    dados = request.get_json(silent=True) or {}

    titulo = (dados.get("titulo") or "").strip()
    autor_id = dados.get("autor_id")
    ano = dados.get("ano")

    if not titulo or autor_id is None:
        return jsonify({"erro": "Campos obrigatórios: titulo e autor_id"}), 400

    try:
        autor_id = int(autor_id)
    except (TypeError, ValueError):
        return jsonify({"erro": "O campo 'autor_id' deve ser um número inteiro válido"}), 400

    if ano is not None:
        try:
            ano = int(ano)
        except (TypeError, ValueError):
            return jsonify({"erro": "O campo 'ano' deve ser um número inteiro válido"}), 400

    conn = get_db_connection()
    autor = conn.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone()
    if not autor:
        conn.close()
        return jsonify({"erro": f"Autor com id {autor_id} não existe"}), 404

    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
        (titulo, ano, autor_id),
    )
    conn.commit()
    livro_id = cursor.lastrowid

    livro = conn.execute(
        f"{QUERY_LIVROS_COM_AUTOR} WHERE livros.id = ?",
        (livro_id,),
    ).fetchone()
    conn.close()

    return jsonify(_formatar_livro(livro)), 201


@livros_bp.route("/livros/<int:livro_id>", methods=["PUT"])
@admin_required
def atualizar_livro(livro_id):
    dados = request.get_json(silent=True) or {}

    conn = get_db_connection()
    livro_atual = conn.execute(
        "SELECT id, titulo, ano, autor_id FROM livros WHERE id = ?",
        (livro_id,),
    ).fetchone()

    if not livro_atual:
        conn.close()
        return jsonify({"erro": f"Livro com id {livro_id} não encontrado"}), 404

    titulo = (dados.get("titulo") if "titulo" in dados else livro_atual["titulo"]) or ""
    titulo = titulo.strip()
    if not titulo:
        conn.close()
        return jsonify({"erro": "O campo 'titulo' não pode ser vazio"}), 400

    if "ano" in dados:
        if dados["ano"] is None:
            ano = None
        else:
            try:
                ano = int(dados["ano"])
            except (TypeError, ValueError):
                conn.close()
                return jsonify({"erro": "O campo 'ano' deve ser um número inteiro válido"}), 400
    else:
        ano = livro_atual["ano"]

    if "autor_id" in dados:
        try:
            autor_id = int(dados["autor_id"])
        except (TypeError, ValueError):
            conn.close()
            return jsonify({"erro": "O campo 'autor_id' deve ser um número inteiro válido"}), 400

        autor = conn.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone()
        if not autor:
            conn.close()
            return jsonify({"erro": f"Autor com id {autor_id} não existe"}), 404
    else:
        autor_id = livro_atual["autor_id"]

    conn.execute(
        "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
        (titulo, ano, autor_id, livro_id),
    )
    conn.commit()

    livro_atualizado = conn.execute(
        f"{QUERY_LIVROS_COM_AUTOR} WHERE livros.id = ?",
        (livro_id,),
    ).fetchone()
    conn.close()

    return jsonify(_formatar_livro(livro_atualizado)), 200


@livros_bp.route("/livros/<int:livro_id>", methods=["DELETE"])
@admin_required
def excluir_livro(livro_id):
    conn = get_db_connection()
    livro = conn.execute("SELECT id FROM livros WHERE id = ?", (livro_id,)).fetchone()

    if not livro:
        conn.close()
        return jsonify({"erro": f"Livro com id {livro_id} não encontrado"}), 404

    conn.execute("DELETE FROM livros WHERE id = ?", (livro_id,))
    conn.commit()
    conn.close()

    return jsonify({"mensagem": f"Livro {livro_id} excluído com sucesso"}), 200
