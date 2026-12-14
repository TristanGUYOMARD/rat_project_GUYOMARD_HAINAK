import socket
import tempfile
import threading

import pytest

from rat.common.tls import create_client_context, create_server_context, generate_certs


@pytest.fixture
def cert_dir(tmp_path):
    generate_certs(str(tmp_path))
    return tmp_path


@pytest.fixture
def tls_pair(cert_dir):
    server_ctx = create_server_context(
        str(cert_dir / "server.pem"),
        str(cert_dir / "server.key"),
    )
    client_ctx = create_client_context(str(cert_dir / "ca.pem"))

    srv_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv_sock.bind(("127.0.0.1", 0))
    srv_sock.listen(1)
    port = srv_sock.getsockname()[1]

    accepted = {}
    def accept():
        conn, addr = srv_sock.accept()
        accepted["conn"] = server_ctx.wrap_socket(conn, server_side=True)

    t = threading.Thread(target=accept)
    t.start()

    raw = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client = client_ctx.wrap_socket(raw, server_hostname="localhost")
    client.connect(("127.0.0.1", port))

    t.join(timeout=5)
    srv_sock.close()

    server = accepted["conn"]
    yield server, client

    server.close()
    client.close()
