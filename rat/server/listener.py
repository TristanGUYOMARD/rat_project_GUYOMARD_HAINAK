import logging
import socket
import threading

log = logging.getLogger(__name__)


# ecoute les connexions TLS des agents en tache de fond
class Listener:
    def __init__(self, host, port, ssl_ctx, session_manager):
        self.host = host
        self.port = port
        self.ssl_ctx = ssl_ctx
        self.sessions = session_manager
        self._sock = None
        self._running = False

    # demarre le socket et le thread d'acceptation
    def start(self):
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.settimeout(1.0)
        self._sock.bind((self.host, self.port))
        self._sock.listen(5)
        self._running = True
        thread = threading.Thread(target=self._accept_loop, daemon=True)
        thread.start()
        log.info("listening on %s:%d", self.host, self.port)

    # boucle qui accepte les connexions et fait le handshake TLS
    def _accept_loop(self):
        while self._running:
            try:
                raw_sock, addr = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break

            try:
                tls_sock = self.ssl_ctx.wrap_socket(raw_sock, server_side=True)
                self.sessions.add(tls_sock, addr)
            except Exception:
                log.exception("TLS handshake failed with %s:%d", *addr)
                raw_sock.close()

    # arrete le listener
    def stop(self):
        self._running = False
        if self._sock:
            self._sock.close()
