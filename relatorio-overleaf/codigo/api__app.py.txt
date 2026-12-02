"""API didática de chave/valor: os dados são armazenados somente no Redis."""

import os
import re

from flask import Flask, jsonify, render_template, request
from redis import Redis
from redis.backoff import NoBackoff
from redis.exceptions import RedisError
from redis.retry import Retry
from werkzeug.exceptions import HTTPException

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024
app.json.ensure_ascii = False
db = Redis.from_url(
    os.getenv("REDIS_URL", "redis://redis:6379/0"),
    decode_responses=True,
    socket_connect_timeout=2,
    socket_timeout=2,
    retry=Retry(NoBackoff(), 0),
)
KEY_PATTERN = re.compile(r"[A-Za-z0-9_-]{1,64}\Z")
PREFIX = "pl:"


@app.errorhandler(RedisError)
def redis_unavailable(_error):
    return jsonify(erro="Redis indisponível. Tente novamente em instantes."), 503


@app.errorhandler(HTTPException)
def http_error(error):
    return jsonify(erro=error.name), error.code


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    db.ping()
    return jsonify(status="ok", redis="PONG")


@app.route("/api/valores/<chave>", methods=["GET", "PUT", "DELETE"])
def values(chave):
    if not KEY_PATTERN.fullmatch(chave):
        return jsonify(erro="Chave: use 1 a 64 letras sem acento, números, _ ou -."), 400
    redis_key = PREFIX + chave

    if request.method == "PUT":
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or set(data) != {"valor"}:
            return jsonify(erro='Envie um objeto JSON apenas com o campo "valor".'), 400
        value = data["valor"]
        if not isinstance(value, str) or len(value) > 4096:
            return jsonify(erro="O valor deve ser texto com até 4096 caracteres."), 400
        # SET substitui o valor da chave de forma atômica; não há cache local.
        db.set(redis_key, value)
        return jsonify(chave=chave, valor=value)

    if request.method == "GET":
        value = db.get(redis_key)
        if value is None:
            return jsonify(erro="Chave não encontrada."), 404
        return jsonify(chave=chave, valor=value)

    if not db.delete(redis_key):
        return jsonify(erro="Chave não encontrada."), 404
    return "", 204
