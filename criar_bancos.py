import sqlite3
from pathlib import Path

PASTA = Path(__file__).parent / "dados"

ACADEMICO = """
CREATE TABLE professor (id integer primary key autoincrement, nome text);
CREATE TABLE disciplina (id integer primary key autoincrement, nome text, professor integer references professor (id));
CREATE TABLE aluno (id integer primary key autoincrement, nome text, cpf text not null unique);
CREATE TABLE matricula (id integer primary key autoincrement, aluno integer references aluno (id),
  disciplina integer references disciplina (id), conceito text check (conceito in ('A', 'R', 'I')));
INSERT INTO professor VALUES (1, 'Professora Exemplo');
INSERT INTO disciplina VALUES (1, 'Banco de Dados', 1), (2, 'Interoperabilidade', 1);
INSERT INTO aluno VALUES (1, 'Ana Souza', '00000000001');
INSERT INTO matricula VALUES (1, 1, 1, 'A'), (2, 1, 2, 'A');
"""

ESTAGIOS = """
CREATE TABLE pessoafisica (id integer primary key autoincrement, cpf text not null unique, nome text);
CREATE TABLE pessoajuridica (id integer primary key autoincrement, cnpj text not null unique, nome text);
CREATE TABLE estagio (id integer primary key autoincrement, fisica integer references pessoafisica (id),
  juridica integer references pessoajuridica (id), inicio datetime);
CREATE TABLE historico (id integer primary key autoincrement, fisica integer references pessoafisica (id),
  disciplina text, conceito text);
INSERT INTO pessoafisica VALUES (1, '00000000001', 'Ana Souza');
INSERT INTO pessoajuridica VALUES (1, '00000000000001', 'Empresa Exemplo');
"""


def criar():
    PASTA.mkdir(exist_ok=True)
    for nome, script in (("academico.sqlite", ACADEMICO), ("estagios.sqlite", ESTAGIOS)):
        caminho = PASTA / nome
        caminho.unlink(missing_ok=True)
        conexao = sqlite3.connect(caminho)
        conexao.executescript(script)
        conexao.commit()
        conexao.close()


if __name__ == "__main__":
    criar()
