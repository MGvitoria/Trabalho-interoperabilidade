from google.protobuf import descriptor as _descriptor
from google.protobuf import descriptor_pool as _descriptor_pool
from google.protobuf import runtime_version as _runtime_version
from google.protobuf import symbol_database as _symbol_database
from google.protobuf.internal import builder as _builder
_runtime_version.ValidateProtobufRuntimeVersion(
    _runtime_version.Domain.PUBLIC,
    7,
    35,
    1,
    '',
    'grpc_api/academico.proto'
)

_sym_db = _symbol_database.Default()

DESCRIPTOR = _descriptor_pool.Default().AddSerializedFile(b'\n\x18grpc_api/academico.proto\x12\tacademico\"\x1f\n\x10HistoricoRequest\x12\x0b\n\x03\x63pf\x18\x01 \x01(\t\",\n\x04Item\x12\x12\n\ndisciplina\x18\x01 \x01(\t\x12\x10\n\x08\x63onceito\x18\x02 \x01(\t\"/\n\tHistorico\x12\"\n\thistorico\x18\x01 \x03(\x0b\x32\x0f.academico.Item2P\n\tAcademico\x12\x43\n\x0eObterHistorico\x12\x1b.academico.HistoricoRequest\x1a\x14.academico.Historicob\x06proto3')

_globals = globals()
_builder.BuildMessageAndEnumDescriptors(DESCRIPTOR, _globals)
_builder.BuildTopDescriptorsAndMessages(DESCRIPTOR, 'grpc_api.academico_pb2', _globals)
if not _descriptor._USE_C_DESCRIPTORS:
  DESCRIPTOR._loaded_options = None
  _globals['_HISTORICOREQUEST']._serialized_start=39
  _globals['_HISTORICOREQUEST']._serialized_end=70
  _globals['_ITEM']._serialized_start=72
  _globals['_ITEM']._serialized_end=116
  _globals['_HISTORICO']._serialized_start=118
  _globals['_HISTORICO']._serialized_end=165
  _globals['_ACADEMICO']._serialized_start=167
  _globals['_ACADEMICO']._serialized_end=247
