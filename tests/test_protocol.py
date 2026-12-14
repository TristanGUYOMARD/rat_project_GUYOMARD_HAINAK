import struct

import pytest

from rat.common.protocol import HEADER_FMT, MAX_MSG, recv_msg, send_msg


def test_roundtrip(tls_pair):
    server, client = tls_pair
    payload = {"command": "shell", "args": {"command": "whoami"}}
    send_msg(client, payload)
    received = recv_msg(server)
    assert received == payload


def test_binary_data_as_base64(tls_pair):
    import base64

    server, client = tls_pair
    raw = b"\x00\xff\xfe" * 100
    payload = {"data": base64.b64encode(raw).decode()}
    send_msg(client, payload)
    received = recv_msg(server)
    assert base64.b64decode(received["data"]) == raw


def test_empty_dict(tls_pair):
    server, client = tls_pair
    send_msg(client, {})
    assert recv_msg(server) == {}


def test_unicode(tls_pair):
    server, client = tls_pair
    payload = {"text": "café ☃ \U0001f600"}
    send_msg(client, payload)
    assert recv_msg(server) == payload


def test_connection_closed_returns_none(tls_pair):
    server, client = tls_pair
    client.close()
    assert recv_msg(server) is None


def test_multiple_messages(tls_pair):
    server, client = tls_pair
    for i in range(5):
        send_msg(client, {"n": i})
    for i in range(5):
        assert recv_msg(server) == {"n": i}


def test_oversized_message_raises(tls_pair):
    _server, client = tls_pair
    huge = {"data": "x" * (MAX_MSG + 1)}
    with pytest.raises(ValueError, match="too large"):
        send_msg(client, huge)
