import os
import sqlite3
from pathlib import Path

from flask import Flask, render_template, request, redirect

from estagios.integracao import METODOS, AlunoNaoEncontrado

BANCO = Path(__file__).parent.parent / "dados" / "estagios.sqlite"

aplicacao = Flask(__name__, template_folder=".")


def consultar(sql, parametros=()):
    conexao = sqlite3.connect(BANCO)
    resultado = conexao.execute(sql, parametros).fetchall()
    conexao.close()
    return resultado


def executar(sql, parametros=()):
    conexao = sqlite3.connect(BANCO)
    conexao.execute(sql, parametros)
    conexao.commit()
    conexao.close()


@aplicacao.route("/pessoafisicainserir", methods=["GET", "POST"])
def inserir_pessoa_fisica():
    if request.method == "POST":
        executar("insert into pessoafisica values (null, ?, ?)",
                 (request.values.get("cpf"), request.values.get("nome")))
        return redirect("/pessoafisicalistar")
    return render_template("pessoafisica_cadastro.html")


@aplicacao.route("/pessoafisicalistar", methods=["GET"])
def listar_pessoa_fisica():
    resultado = consultar("select id, cpf, nome from pessoafisica order by nome")
    return render_template("pessoafisica_listar.html", resultado=resultado)


@aplicacao.route("/pessoafisicaremover", methods=["GET"])
def remover_pessoa_fisica():
    executar("delete from pessoafisica where id = ?", (request.values.get("id"),))
    return redirect("/pessoafisicalistar")


@aplicacao.route("/pessoajuridicainserir", methods=["GET", "POST"])
def inserir_pessoa_juridica():
    if request.method == "POST":
        executar("insert into pessoajuridica values (null, ?, ?)",
                 (request.values.get("cnpj"), request.values.get("nome")))
        return redirect("/pessoajuridicalistar")
    return render_template("pessoajuridica_cadastro.html")


@aplicacao.route("/pessoajuridicalistar", methods=["GET"])
def listar_pessoa_juridica():
    resultado = consultar("select id, cnpj, nome from pessoajuridica order by nome")
    return render_template("pessoajuridica_listar.html", resultado=resultado)


@aplicacao.route("/pessoajuridicaremover", methods=["GET"])
def remover_pessoa_juridica():
    executar("delete from pessoajuridica where id = ?", (request.values.get("id"),))
    return redirect("/pessoajuridicalistar")


@aplicacao.route("/estagioinserir", methods=["GET", "POST"])
def inserir_estagio():
    if request.method == "POST":
        fisica = request.values.get("pf")
        juridica = request.values.get("pj")
        conexao = sqlite3.connect(BANCO)
        try:
            linha = conexao.execute("select cpf from pessoafisica where id = ?", (fisica,)).fetchone()
            if linha is None:
                return "Pessoa física inválida", 400
            metodo = METODOS[os.environ.get("METODO", "rest")]
            try:
                itens = metodo(linha[0])
            except AlunoNaoEncontrado:
                return "Aluno não encontrado no sistema acadêmico", 404
            conexao.execute("insert into estagio values (null, ?, ?, datetime('now'))", (fisica, juridica))
            conexao.execute("delete from historico where fisica = ?", (fisica,))
            for item in itens:
                conexao.execute("insert into historico values (null, ?, ?, ?)",
                                (fisica, item["disciplina"], item["conceito"]))
            conexao.commit()
        finally:
            conexao.close()
        return redirect("/estagiolistar")
    pessoas_fisicas = consultar("select id, nome from pessoafisica order by nome")
    pessoas_juridicas = consultar("select id, nome from pessoajuridica order by nome")
    return render_template("estagio_cadastro.html", pf=pessoas_fisicas, pj=pessoas_juridicas)


@aplicacao.route("/estagiolistar", methods=["GET"])
def listar_estagio():
    resultado = consultar(
        "select e.id, f.nome fnome, f.cpf, j.nome jnome, j.cnpj, e.inicio, f.id "
        "from estagio e join pessoafisica f on e.fisica = f.id "
        "join pessoajuridica j on e.juridica = j.id order by e.inicio desc")
    return render_template("estagio_listar.html", resultado=resultado)


@aplicacao.route("/historicolistar", methods=["GET"])
def listar_historico():
    resultado = consultar(
        "select f.nome, h.disciplina, h.conceito from historico h "
        "join pessoafisica f on h.fisica = f.id where h.fisica = ? order by h.disciplina",
        (request.values.get("id"),))
    return render_template("historico_listar.html", resultado=resultado)


@aplicacao.route("/estagioremover", methods=["GET"])
def remover_estagio():
    executar("delete from estagio where id = ?", (request.values.get("id"),))
    return redirect("/estagiolistar")


@aplicacao.route("/", methods=["GET", "POST"])
def inicio():
    return redirect("/estagiolistar")


if __name__ == "__main__":
    aplicacao.run(port=5001)
