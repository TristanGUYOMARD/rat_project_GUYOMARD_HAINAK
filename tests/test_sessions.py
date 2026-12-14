import socket

from rat.server.sessions import SessionManager


def _dummy_sock():
    return socket.socket(socket.AF_INET, socket.SOCK_STREAM)


def test_add_and_list():
    sm = SessionManager()
    s = sm.add(_dummy_sock(), ("10.0.0.1", 5555))
    assert s.id == 1
    assert len(sm.list_all()) == 1


def test_remove():
    sm = SessionManager()
    s = sm.add(_dummy_sock(), ("10.0.0.1", 5555))
    sm.remove(s.id)
    assert len(sm.list_all()) == 0


def test_get():
    sm = SessionManager()
    s = sm.add(_dummy_sock(), ("10.0.0.1", 5555))
    assert sm.get(s.id) is s
    assert sm.get(999) is None


def test_multiple_agents():
    sm = SessionManager()
    s1 = sm.add(_dummy_sock(), ("10.0.0.1", 5555))
    s2 = sm.add(_dummy_sock(), ("10.0.0.2", 6666))
    assert len(sm.list_all()) == 2
    assert s1.id != s2.id


def test_id_increment():
    sm = SessionManager()
    s1 = sm.add(_dummy_sock(), ("10.0.0.1", 5555))
    s2 = sm.add(_dummy_sock(), ("10.0.0.2", 6666))
    assert s2.id == s1.id + 1


def test_remove_nonexistent():
    sm = SessionManager()
    sm.remove(42)
    assert len(sm.list_all()) == 0
