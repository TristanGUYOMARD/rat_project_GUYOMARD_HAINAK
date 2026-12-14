def test_cert_files_exist(cert_dir):
    for name in ("ca.pem", "ca.key", "server.pem", "server.key"):
        path = cert_dir / name
        assert path.exists(), f"{name} missing"
        assert path.stat().st_size > 0, f"{name} is empty"


def test_tls_handshake(tls_pair):
    server, client = tls_pair
    assert server.cipher() is not None
    assert "TLS" in server.version()
