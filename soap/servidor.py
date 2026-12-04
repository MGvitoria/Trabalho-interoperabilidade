from pathlib import Path
from xml.etree import ElementTree as ET

from flask import Flask, Response, request

from comum.dados import historico

SOAP = "http://schemas.xmlsoap.org/soap/envelope/"
ESPACO = "urn:academico"
ET.register_namespace("soap", SOAP)
ET.register_namespace("a", ESPACO)
WSDL = Path(__file__).with_name("servico.wsdl")

aplicacao = Flask(__name__)


def envelope(conteudo, status=200):
    raiz = ET.Element(f"{{{SOAP}}}Envelope")
    ET.SubElement(raiz, f"{{{SOAP}}}Body").append(conteudo)
    xml = ET.tostring(raiz, encoding="utf-8", xml_declaration=True)
    return Response(xml, status=status, content_type="text/xml; charset=utf-8")


def falha(mensagem, codigo="soap:Client"):
    erro = ET.Element(f"{{{SOAP}}}Fault")
    ET.SubElement(erro, "faultcode").text = codigo
    ET.SubElement(erro, "faultstring").text = mensagem
    return envelope(erro, 500)


def campo(pai, nome, valor=None):
    filho = ET.SubElement(pai, f"{{{ESPACO}}}{nome}")
    if valor is not None:
        filho.text = str(valor)
    return filho


@aplicacao.get("/soap")
def contrato():
    return Response(WSDL.read_bytes(), content_type="text/xml; charset=utf-8")


@aplicacao.post("/soap")
def obter_historico():
    try:
        cpf = ET.fromstring(request.data).find(f".//{{{ESPACO}}}ObterHistorico/{{{ESPACO}}}cpf").text
    except (ET.ParseError, AttributeError):
        return falha("Requisição inválida")
    itens = historico(cpf)
    if itens is None:
        return falha("Aluno não encontrado")
    resposta = ET.Element(f"{{{ESPACO}}}ObterHistoricoResponse")
    for item in itens:
        no = campo(resposta, "historico")
        for nome in ("disciplina", "conceito"):
            campo(no, nome, item[nome])
    return envelope(resposta)
