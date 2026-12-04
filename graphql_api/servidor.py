import strawberry
from flask import Flask, jsonify, request

from comum.dados import historico


@strawberry.type
class Item:
    disciplina: str
    conceito: str


@strawberry.type
class Consulta:
    @strawberry.field
    def historico(self, cpf: str) -> list[Item] | None:
        itens = historico(cpf)
        return None if itens is None else [Item(**item) for item in itens]


esquema = strawberry.Schema(query=Consulta)
aplicacao = Flask(__name__)


@aplicacao.post("/graphql")
def executar():
    corpo = request.get_json()
    resultado = esquema.execute_sync(corpo["query"], variable_values=corpo.get("variables"))
    saida = {"data": resultado.data}
    if resultado.errors:
        saida["errors"] = [{"message": erro.message} for erro in resultado.errors]
    return jsonify(saida)
