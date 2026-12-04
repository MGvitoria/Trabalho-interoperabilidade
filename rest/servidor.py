from flask import Flask, jsonify, request

from comum.dados import historico

aplicacao = Flask(__name__)


@aplicacao.post("/historico.php")
def obter_historico():
    corpo = request.get_json(force=True, silent=True)
    if not isinstance(corpo, dict) or not isinstance(corpo.get("cpf"), str):
        return jsonify(erro="Informe o CPF"), 400
    itens = historico(corpo["cpf"])
    if itens is None:
        return jsonify(erro="Aluno não encontrado"), 404
    return jsonify(historico=itens)
