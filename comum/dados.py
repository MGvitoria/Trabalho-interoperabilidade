import sqlite3
from contextlib import closing
from pathlib import Path

BANCO = Path(__file__).parent.parent / "dados" / "academico.sqlite"


def historico(cpf):
    with closing(sqlite3.connect(BANCO)) as conexao:
        aluno = conexao.execute("select id from aluno where cpf = ?", (cpf,)).fetchone()
        if aluno is None:
            return None
        linhas = conexao.execute(
            "select d.nome, m.conceito from matricula m "
            "join disciplina d on d.id = m.disciplina "
            "where m.aluno = ? order by d.nome", aluno).fetchall()
    return [{"disciplina": disciplina, "conceito": conceito} for disciplina, conceito in linhas]
