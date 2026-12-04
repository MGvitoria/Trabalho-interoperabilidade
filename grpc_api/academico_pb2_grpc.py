import grpc
import warnings

from grpc_api import academico_pb2 as grpc__api_dot_academico__pb2

GRPC_GENERATED_VERSION = '1.86.0'
GRPC_VERSION = grpc.__version__
_version_not_supported = False

try:
    from grpc._utilities import first_version_is_lower
    _version_not_supported = first_version_is_lower(GRPC_VERSION, GRPC_GENERATED_VERSION)
except ImportError:
    _version_not_supported = True

if _version_not_supported:
    raise RuntimeError(
        f'A versão instalada do grpc é {GRPC_VERSION},'
        + ' mas o código gerado em grpc_api/academico_pb2_grpc.py exige'
        + f' grpcio>={GRPC_GENERATED_VERSION}.'
        + f' Atualize o grpc para grpcio>={GRPC_GENERATED_VERSION}'
        + f' ou regenere o código com grpcio-tools<={GRPC_VERSION}.'
    )


class AcademicoStub:

    def __init__(self, channel):
        self.ObterHistorico = channel.unary_unary(
                '/academico.Academico/ObterHistorico',
                request_serializer=grpc__api_dot_academico__pb2.HistoricoRequest.SerializeToString,
                response_deserializer=grpc__api_dot_academico__pb2.Historico.FromString,
                _registered_method=True)


class AcademicoServicer:

    def ObterHistorico(self, request, context):
        context.set_code(grpc.StatusCode.UNIMPLEMENTED)
        context.set_details('Método não implementado!')
        raise NotImplementedError('Método não implementado!')


def add_AcademicoServicer_to_server(servicer, server):
    rpc_method_handlers = {
            'ObterHistorico': grpc.unary_unary_rpc_method_handler(
                    servicer.ObterHistorico,
                    request_deserializer=grpc__api_dot_academico__pb2.HistoricoRequest.FromString,
                    response_serializer=grpc__api_dot_academico__pb2.Historico.SerializeToString,
            ),
    }
    generic_handler = grpc.method_handlers_generic_handler(
            'academico.Academico', rpc_method_handlers)
    server.add_generic_rpc_handlers((generic_handler,))
    server.add_registered_method_handlers('academico.Academico', rpc_method_handlers)
class Academico:

    @staticmethod
    def ObterHistorico(request,
            target,
            options=(),
            channel_credentials=None,
            call_credentials=None,
            insecure=False,
            compression=None,
            wait_for_ready=None,
            timeout=None,
            metadata=None):
        return grpc.experimental.unary_unary(
            request,
            target,
            '/academico.Academico/ObterHistorico',
            grpc__api_dot_academico__pb2.HistoricoRequest.SerializeToString,
            grpc__api_dot_academico__pb2.Historico.FromString,
            options,
            channel_credentials,
            insecure,
            call_credentials,
            compression,
            wait_for_ready,
            timeout,
            metadata,
            _registered_method=True)
