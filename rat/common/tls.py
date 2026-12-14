import datetime
import ipaddress
import logging
import pathlib
import ssl

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

log = logging.getLogger(__name__)

CERT_DAYS = 365


# genere une cle RSA 2048 bits
def _make_key():
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


# ecrit une cle privee en PEM dans un fichier
def _write_key(path, key):
    path.write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.TraditionalOpenSSL,
            serialization.NoEncryption(),
        )
    )


# ecrit un certificat en PEM dans un fichier
def _write_cert(path, cert):
    path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))


# genere le CA auto-signe et le certificat serveur
def generate_certs(output_dir):
    out = pathlib.Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    now = datetime.datetime.now(datetime.timezone.utc)
    validity = datetime.timedelta(days=CERT_DAYS)

    ca_key = _make_key()
    ca_name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "RAT CA")])
    ca_cert = (
        x509.CertificateBuilder()
        .subject_name(ca_name)
        .issuer_name(ca_name)
        .public_key(ca_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now)
        .not_valid_after(now + validity)
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .sign(ca_key, hashes.SHA256())
    )

    srv_key = _make_key()
    srv_name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "RAT Server")])
    srv_cert = (
        x509.CertificateBuilder()
        .subject_name(srv_name)
        .issuer_name(ca_name)
        .public_key(srv_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now)
        .not_valid_after(now + validity)
        .add_extension(
            x509.SubjectAlternativeName([
                x509.DNSName("localhost"),
                x509.IPAddress(ipaddress.IPv4Address("127.0.0.1")),
            ]),
            critical=False,
        )
        .sign(ca_key, hashes.SHA256())
    )

    _write_key(out / "ca.key", ca_key)
    _write_cert(out / "ca.pem", ca_cert)
    _write_key(out / "server.key", srv_key)
    _write_cert(out / "server.pem", srv_cert)

    log.info("certificates written to %s", out)
    return out


# contexte SSL cote serveur
def create_server_context(cert_path, key_path):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    ctx.load_cert_chain(cert_path, key_path)
    return ctx


# contexte SSL cote client
def create_client_context(ca_path):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_REQUIRED
    ctx.load_verify_locations(ca_path)
    return ctx


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    generate_certs("certs")
