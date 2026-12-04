from functools import lru_cache

import grpc
import requests
import zeep
import zeep.helpers

from grpc_api import academico_pb2, academico_pb2_grpc

URL_PHP = "http://127.0.0.1:8000/historico.php"
URL_SOAP = "http://127.0.0.1:5012/soap"
URL_GRAPHQL = "http://127.0.0.1:5013/graphql"
ALVO_GRPC = "127.0.0.1:50051"
CONSULTA = "query($cpf: String!) { historico(cpf: $cpf) { disciplina conceito } }"


class AlunoNaoEncontrado(Exception):
    pass


def rest(cpf, url=URL_PHP):
    resposta = requests.post(url, json={"cpf": cpf}, timeout=5)
    if resposta.status_code == 404:
        raise AlunoNaoEncontrado(cpf)
    resposta.raise_for_status()
    return resposta.json()["historico"]


@lru_cache(maxsize=1)
def _cliente_soap():
    return zeep.Client(URL_SOAP + "?wsdl")


def soap(cpf):
    try:
        resposta = _cliente_soap().service.ObterHistorico(cpf=cpf)
    except zeep.exceptions.Fault as erro:
        if erro.message == "Aluno não encontrado":
            raise AlunoNaoEncontrado(cpf) from erro
        raise
    itens = zeep.helpers.serialize_object(resposta, dict) or []
    return [dict(item) for item in itens]


def graphql(cpf):
    resposta = requests.post(URL_GRAPHQL, json={"query": CONSULTA, "variables": {"cpf": cpf}}, timeout=5)
    resposta.raise_for_status()
    corpo = resposta.json()
    if "errors" in corpo:
        raise RuntimeError(corpo["errors"])
    if corpo["data"]["historico"] is None:
        raise AlunoNaoEncontrado(cpf)
    return corpo["data"]["historico"]


def rpc(cpf):
    with grpc.insecure_channel(ALVO_GRPC) as canal:
        try:
            resposta = academico_pb2_grpc.AcademicoStub(canal).ObterHistorico(
                academico_pb2.HistoricoRequest(cpf=cpf), timeout=5)
        except grpc.RpcError as erro:
            if erro.code() == grpc.StatusCode.NOT_FOUND:
                raise AlunoNaoEncontrado(cpf) from erro
            raise
    return [{"disciplina": item.disciplina, "conceito": item.conceito} for item in resposta.historico]


METODOS = {"rest": rest, "soap": soap, "graphql": graphql, "grpc": rpc}
