import os
import sqlite3
import statistics
import time

import grpc
import requests

import criar_bancos
import servidores
from estagios import integracao
from estagios.app import aplicacao
from grpc_api import academico_pb2, academico_pb2_grpc

REPETICOES = 500
CPF = "00000000001"
URL_REST_PYTHON = "http://127.0.0.1:5011/historico.php"
ENVELOPE = (
    '<?xml version="1.0" encoding="utf-8"?>'
    '<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/" xmlns:a="urn:academico">'
    f"<soap:Body><a:ObterHistorico><a:cpf>{CPF}</a:cpf></a:ObterHistorico></soap:Body></soap:Envelope>"
)


def mediana_ms(chamada):
    for _ in range(50):
        chamada()
    tempos = []
    for _ in range(REPETICOES):
        inicio = time.perf_counter()
        chamada()
        tempos.append((time.perf_counter() - inicio) * 1000)
    return statistics.median(tempos)


def testar(tem_php):
    metodos = {"REST (Python)": lambda cpf: integracao.rest(cpf, URL_REST_PYTHON),
               "SOAP": integracao.soap, "GraphQL": integracao.graphql, "gRPC": integracao.rpc}
    if tem_php:
        metodos["REST (PHP)"] = integracao.rest
    esperado = [{"disciplina": "Banco de Dados", "conceito": "A"},
                {"disciplina": "Interoperabilidade", "conceito": "A"}]
    for nome, consultar in metodos.items():
        assert consultar(CPF) == esperado, (nome, consultar(CPF))
        for invalido in ("99999999999", "' or '1'='1"):
            try:
                consultar(invalido)
                raise AssertionError(f"{nome}: esperava aluno não encontrado")
            except integracao.AlunoNaoEncontrado:
                pass
    print("Equivalência, aluno inexistente e entrada maliciosa: OK")

    for metodo in ("soap", "graphql", "grpc") + (("rest",) if tem_php else ()):
        criar_bancos.criar()
        os.environ["METODO"] = metodo
        resposta = aplicacao.test_client().post("/estagioinserir", data={"pf": "1", "pj": "1"})
        assert resposta.status_code == 302, (metodo, resposta.status_code)
        conexao = sqlite3.connect(criar_bancos.PASTA / "estagios.sqlite")
        assert conexao.execute("select count(*) from historico").fetchone()[0] == 2
        conexao.close()
        pagina = aplicacao.test_client().get("/historicolistar?id=1").get_data(as_text=True)
        assert "Interoperabilidade" in pagina
        print(f"Estágio registrado via {metodo}: OK")


def medir(tem_php):
    sessao = requests.Session()
    canal = grpc.insecure_channel(integracao.ALVO_GRPC)
    stub = academico_pb2_grpc.AcademicoStub(canal)
    pedido = academico_pb2.HistoricoRequest(cpf=CPF)

    def enviar(url, **parametros):
        resposta = sessao.post(url, timeout=5, **parametros)
        resposta.raise_for_status()
        return resposta

    def consulta_graphql(consulta):
        return lambda: enviar(integracao.URL_GRAPHQL, json={"query": consulta, "variables": {"cpf": CPF}})

    casos = [("REST (Python)", lambda: enviar(URL_REST_PYTHON, json={"cpf": CPF})),
             ("SOAP", lambda: enviar(integracao.URL_SOAP, data=ENVELOPE.encode(), headers={
                 "Content-Type": "text/xml; charset=utf-8",
                 "SOAPAction": '"urn:academico#ObterHistorico"'})),
             ("GraphQL (todos os campos)", consulta_graphql(integracao.CONSULTA)),
             ("GraphQL (apenas disciplina)", consulta_graphql(integracao.CONSULTA.replace(" conceito", "")))]
    if tem_php:
        casos.append(("REST (PHP)", lambda: enviar(integracao.URL_PHP, json={"cpf": CPF})))

    print("\n| Método | Requisição (bytes) | Resposta (bytes) | Mediana (ms) |")
    print("|---|---|---|---|")
    for nome, chamada in casos:
        resposta = chamada()
        print(f"| {nome} | {len(resposta.request.body)} | {len(resposta.content)} | {mediana_ms(chamada):.2f} |")
    chamada = lambda: stub.ObterHistorico(pedido, timeout=5)
    print(f"| gRPC | {pedido.ByteSize()} | {chamada().ByteSize()} | {mediana_ms(chamada):.2f} |")
    canal.close()


def principal():
    criar_bancos.criar()
    servidor_grpc, php = servidores.subir()
    try:
        testar(php is not None)
        criar_bancos.criar()
        medir(php is not None)
    finally:
        servidor_grpc.stop(0)
        if php:
            php.terminate()
            php.wait()


if __name__ == "__main__":
    principal()
