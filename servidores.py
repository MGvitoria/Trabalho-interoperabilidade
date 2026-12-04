import logging
import shutil
import socket
import subprocess
import threading
import time
from pathlib import Path

from werkzeug.serving import WSGIRequestHandler, make_server

from graphql_api.servidor import aplicacao as aplicacao_graphql
from grpc_api.servidor import criar_servidor
from rest.servidor import aplicacao as aplicacao_rest
from soap.servidor import aplicacao as aplicacao_soap

RAIZ = Path(__file__).parent


class Silencioso(WSGIRequestHandler):
    protocol_version = "HTTP/1.1"

    def log(self, *args):
        pass


def subir():
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    for aplicacao, porta in ((aplicacao_rest, 5011), (aplicacao_soap, 5012), (aplicacao_graphql, 5013)):
        servidor = make_server("127.0.0.1", porta, aplicacao, threaded=True, request_handler=Silencioso)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
    php = None
    if shutil.which("php"):
        php = subprocess.Popen(["php", "-S", "127.0.0.1:8000", "-t", str(RAIZ / "academico")],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", 8000), timeout=0.1).close()
                break
            except OSError:
                time.sleep(0.05)
    return criar_servidor(), php


if __name__ == "__main__":
    servidor_grpc, php = subir()
    print("Provedores no ar. Ctrl+C para encerrar.")
    try:
        servidor_grpc.wait_for_termination()
    except KeyboardInterrupt:
        pass
    finally:
        if php:
            php.terminate()
