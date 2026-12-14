import logging
import threading

log = logging.getLogger(__name__)


# represente un agent connecte
class Session:
    def __init__(self, id, addr, sock):
        self.id = id
        self.addr = addr
        self.sock = sock
        self.alive = True
        self.lock = threading.Lock()


# gere la liste des sessions (agents connectes)
class SessionManager:
    def __init__(self):
        self._sessions = {}
        self._lock = threading.Lock()
        self._next_id = 1

    # ajoute un nouvel agent
    def add(self, sock, addr):
        with self._lock:
            sid = self._next_id
            self._next_id += 1
            session = Session(id=sid, addr=addr, sock=sock)
            self._sessions[sid] = session
            log.info("agent %d connected from %s:%d", sid, *addr)
            return session

    # deconnecte et supprime un agent
    def remove(self, sid):
        with self._lock:
            session = self._sessions.pop(sid, None)
        if session:
            session.alive = False
            try:
                session.sock.close()
            except OSError:
                pass
            log.info("agent %d disconnected", sid)

    # recupere une session par son id
    def get(self, sid):
        with self._lock:
            return self._sessions.get(sid)

    # renvoie toutes les sessions actives
    def list_all(self):
        with self._lock:
            return list(self._sessions.values())
