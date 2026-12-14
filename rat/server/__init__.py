import argparse
import logging
import os
import sys

from rat.common.tls import create_server_context, generate_certs
from rat.server.console import Console
from rat.server.listener import Listener
from rat.server.sessions import SessionManager

log = logging.getLogger(__name__)


# demarre le serveur : genere les certs si besoin, lance le listener et la console
def run_server(host, port, cert_path, key_path):
    if not os.path.isfile(cert_path):
        log.info("certificates not found, generating...")
        generate_certs("certs")

    ssl_ctx = create_server_context(cert_path, key_path)

    sm = SessionManager()
    listener = Listener(host, port, ssl_ctx, sm)
    listener.start()

    console = Console(sm)
    try:
        console.run()
    except SystemExit:
        pass
    finally:
        listener.stop()
        for s in sm.list_all():
            sm.remove(s.id)
        log.info("server stopped")


# lit les arguments en ligne de commande
def parse_args():
    parser = argparse.ArgumentParser(description="RAT server")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=4444)
    parser.add_argument("--cert", default="certs/server.pem")
    parser.add_argument("--key", default="certs/server.key")
    parser.add_argument("-v", "--verbose", action="store_true")
    return parser.parse_args()


# point d'entree principal du serveur
def main():
    args = parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    try:
        run_server(args.host, args.port, args.cert, args.key)
    except KeyboardInterrupt:
        pass
    except Exception as err:
        log.error("fatal: %s", err)
        sys.exit(1)
