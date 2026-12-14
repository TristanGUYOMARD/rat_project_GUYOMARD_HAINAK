import socket
from unittest.mock import patch

import pytest

from rat.server.console import Console
from rat.server.sessions import SessionManager


@pytest.fixture
def console():
    sm = SessionManager()
    return Console(sm), sm


def test_sessions_empty(console):
    con, sm = console
    agents = sm.list_all()
    assert len(agents) == 0


def test_sessions_with_agents(console):
    con, sm = console
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sm.add(sock, ("10.0.0.1", 5555))
    assert len(sm.list_all()) == 1


def test_interact_invalid_id(console, capsys):
    con, sm = console
    session = sm.get(999)
    assert session is None


def test_exit_raises_systemexit(console):
    con, sm = console
    with patch("builtins.input", return_value="exit"):
        with pytest.raises(SystemExit):
            con.run()


def test_unknown_command(console):
    con, sm = console
    inputs = iter(["foobar", "exit"])
    with patch("builtins.input", side_effect=inputs):
        with pytest.raises(SystemExit):
            con.run()


def test_parse_agent_args_download(console):
    con, _sm = console
    args = con._parse_agent_args("download", ["/etc/passwd"])
    assert args == {"path": "/etc/passwd"}


def test_parse_agent_args_shell(console):
    con, _sm = console
    args = con._parse_agent_args("shell", ["ls", "-la"])
    assert args == {"command": "ls -la"}


def test_parse_agent_args_search(console):
    con, _sm = console
    args = con._parse_agent_args("search", ["*.conf", "/etc"])
    assert args == {"pattern": "*.conf", "start_dir": "/etc"}


def test_parse_agent_args_keylogger_default(console):
    con, _sm = console
    args = con._parse_agent_args("keylogger", [])
    assert args == {"action": "dump"}


def test_parse_agent_args_webcam_stream_default(console):
    con, _sm = console
    args = con._parse_agent_args("webcam_stream", [])
    assert args == {"duration": 10}


def test_parse_agent_args_record_audio(console):
    con, _sm = console
    args = con._parse_agent_args("record_audio", ["8"])
    assert args == {"duration": 8}
