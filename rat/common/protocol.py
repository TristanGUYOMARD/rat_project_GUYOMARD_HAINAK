import json
import logging
import struct

log = logging.getLogger(__name__)

HEADER_FMT = ">I"
HEADER_LEN = struct.calcsize(HEADER_FMT)
MAX_MSG = 50 * 1024 * 1024


# lit exactement n octets depuis la socket
def _recvall(sock, n):
    buf = bytearray()
    while len(buf) < n:
        try:
            chunk = sock.recv(n - len(buf))
        except (ConnectionResetError, OSError):
            return None
        if not chunk:
            return None
        buf.extend(chunk)
    return bytes(buf)


# envoie un message JSON avec un header de taille en big-endian
def send_msg(sock, payload):
    raw = json.dumps(payload).encode()
    if len(raw) > MAX_MSG:
        raise ValueError(f"message too large: {len(raw)} bytes (max {MAX_MSG})")
    sock.sendall(struct.pack(HEADER_FMT, len(raw)) + raw)


# recoit un message JSON (header de taille puis payload)
def recv_msg(sock):
    header = _recvall(sock, HEADER_LEN)
    if header is None:
        return None
    (length,) = struct.unpack(HEADER_FMT, header)
    if length > MAX_MSG:
        raise ValueError(f"incoming message too large: {length} bytes (max {MAX_MSG})")
    raw = _recvall(sock, length)
    if raw is None:
        return None
    return json.loads(raw)
