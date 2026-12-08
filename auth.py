# Autor: Lara Geovana
from datetime import datetime, timedelta, timezone
from functools import wraps
import sqlite3

from flask import Blueprint, current_app, jsonify, request
import jwt
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db_connection

auth_bp = Blueprint("auth", __name__)

PERFIS_VALIDOS = {"usuario", "administrador"}


def _extrair_e_validar_token():
    auth_header = request.headers.get("Authorization", "")
    partes = auth_header.split()

    if len(partes) != 2 or partes[0].lower() != "bearer":
        return None, (jsonify({"erro": "Token JWT ausente ou malformado. Use: Bearer <token>"}), 401)

    token = partes[1]
    try:
        payload = jwt.decode(
            token,
            current_app.config["SECRET_KEY"],
            algorithms=["HS256"],
        )
        return payload, None
    except jwt.ExpiredSignatureError:
        return None, (jsonify({"erro": "Token JWT expirado"}), 401)
    except jwt.InvalidTokenError:
        return None, (jsonify({"erro": "Token JWT inválido"}), 401)


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        payload, erro = _extrair_e_validar_token()
        if erro:
            return erro
        request.usuario_jwt = payload
        return f(*args, **kwargs)

    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        payload, erro = _extrair_e_validar_token()
        if erro:
            return erro

        if payload.get("perfil") != "administrador":
            return jsonify({"erro": "Acesso negado: privilégio de administrador exigido"}), 403

        request.usuario_jwt = payload
        return f(*args, **kwargs)

    return decorated


@auth_bp.route("/cadastro", methods=["POST"])
def cadastrar_usuario():
    dados = request.get_json(silent=True) or {}

    nome = (dados.get("nome") or "").strip()
    email = (dados.get("email") or "").strip().lower()
    senha = dados.get("senha") or ""
    perfil = (dados.get("perfil") or "usuario").strip().lower()

    if not nome or not email or not senha:
        return jsonify({"erro": "Campos obrigatórios: nome, email e senha"}), 400

    if perfil not in PERFIS_VALIDOS:
        return jsonify({"erro": "Perfil inválido. Use 'usuario' ou 'administrador'"}), 400

    senha_hash = generate_password_hash(senha)

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, ?)",
            (nome, email, senha_hash, perfil),
        )
        conn.commit()
        usuario_id = cursor.lastrowid
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"erro": "E-mail já cadastrado"}), 409

    cursor.execute(
        "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?",
        (usuario_id,),
    )
    usuario = dict(cursor.fetchone())
    conn.close()

    return jsonify({"mensagem": "Usuário cadastrado com sucesso", "usuario": usuario}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True) or {}

    email = (dados.get("email") or "").strip().lower()
    senha = dados.get("senha") or ""

    if not email or not senha:
        return jsonify({"erro": "Campos obrigatórios: email e senha"}), 400

    conn = get_db_connection()
    usuario = conn.execute(
        "SELECT id, nome, email, senha, perfil FROM usuarios WHERE email = ?",
        (email,),
    ).fetchone()
    conn.close()

    if not usuario or not check_password_hash(usuario["senha"], senha):
        return jsonify({"erro": "Credenciais inválidas"}), 401

    agora = datetime.now(timezone.utc)
    payload = {
        "sub": str(usuario["id"]),
        "user_id": usuario["id"],
        "nome": usuario["nome"],
        "email": usuario["email"],
        "perfil": usuario["perfil"],
        "iat": agora,
        "exp": agora + timedelta(hours=2),
    }

    token = jwt.encode(
        payload,
        current_app.config["SECRET_KEY"],
        algorithm="HS256",
    )

    return jsonify({
        "mensagem": "Login realizado com sucesso",
        "token": token,
        "tipo": "Bearer",
        "usuario": {
            "id": usuario["id"],
            "nome": usuario["nome"],
            "email": usuario["email"],
            "perfil": usuario["perfil"],
        },
    }), 200


@auth_bp.route("/perfil", methods=["GET"])
@token_required
def perfil():
    user_id = request.usuario_jwt.get("user_id")

    conn = get_db_connection()
    usuario = conn.execute(
        "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?",
        (user_id,),
    ).fetchone()
    conn.close()

    if not usuario:
        return jsonify({"erro": "Usuário não encontrado"}), 404

    return jsonify({"usuario": dict(usuario)}), 200
