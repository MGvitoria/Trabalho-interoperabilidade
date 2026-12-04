<?php
header('Content-Type: application/json; charset=utf-8');

function responder($status, $corpo) {
    http_response_code($status);
    print json_encode($corpo, JSON_UNESCAPED_UNICODE);
    exit();
}

$entrada = json_decode(file_get_contents('php://input'));
if (!isset($entrada->cpf) || !is_string($entrada->cpf)) {
    responder(400, ['erro' => 'Informe o CPF']);
}
$conexao = new PDO('sqlite:' . __DIR__ . '/../dados/academico.sqlite');

$consulta = $conexao->prepare('select id from aluno where cpf = ?');
$consulta->execute([$entrada->cpf]);
$aluno = $consulta->fetchColumn();
if ($aluno === false) {
    responder(404, ['erro' => 'Aluno não encontrado']);
}

$consulta = $conexao->prepare(
    'select d.nome disciplina, m.conceito from matricula m
     join disciplina d on d.id = m.disciplina
     where m.aluno = ? order by d.nome');
$consulta->execute([$aluno]);
responder(200, ['historico' => $consulta->fetchAll(PDO::FETCH_ASSOC)]);
