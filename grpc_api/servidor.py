from concurrent import futures

import grpc

from comum.dados import historico
from grpc_api import academico_pb2, academico_pb2_grpc


class Academico(academico_pb2_grpc.AcademicoServicer):
    def ObterHistorico(self, requisicao, contexto):
        itens = historico(requisicao.cpf)
        if itens is None:
            contexto.abort(grpc.StatusCode.NOT_FOUND, "Aluno não encontrado")
        return academico_pb2.Historico(historico=itens)


def criar_servidor(porta=50051):
    servidor = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
    academico_pb2_grpc.add_AcademicoServicer_to_server(Academico(), servidor)
    servidor.add_insecure_port(f"127.0.0.1:{porta}")
    servidor.start()
    return servidor
