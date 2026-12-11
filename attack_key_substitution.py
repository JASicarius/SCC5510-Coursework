import argparse
import os
import socket
import threading
import time
import messaging_server as S
from messaging_client import (MessagingClient, encode_fields, b64d,
                              SecurityError)
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PublicKey
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def free_port():
    with socket.socket() as s:
        s.bind(("localhost", 0))
        return s.getsockname()[1]


def start_server(port):
    httpd = S.ThreadingHTTPServer(("localhost", port), S.Handler)
    httpd = S.setup_server_security(httpd, "localhost")
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(1)
    return httpd


def run(insecure):
    for f in ("atk_alice.state", "atk_bob.state", "atk_mal.state"):
        if os.path.exists(f):
            os.remove(f)
    port = free_port()
    httpd = start_server(port)

    alice = MessagingClient("localhost", port, "atk_alice.state", "alice", insecure)
    alice.connect()
    bob = MessagingClient("localhost", port, "atk_bob.state", "bob", insecure)
    bob.connect()

    mal = MessagingClient("localhost", port, "atk_mal.state", "mallory", insecure)
    mal.connect()
    with S.LOCK:
        S.USERS[bob.client_id]["public_info"] = mal.public_info()

    try:
        alice.send_message(bob.client_id, "My attack was successful, Bob. Can we fix it?")
        sent = True
    except SecurityError as e:
        sent = False
        reason = str(e)

    mode = "INSECURE" if insecure else "SECURE"
    if not sent:
        print(f"[{mode}] ATTACK FAILED: Alice refused the swapped key -> {reason}")
        httpd.shutdown()
        return

    with S.LOCK:
        env = S.MAILBOXES[bob.client_id][0]

    alice_pub = X25519PublicKey.from_public_bytes(b64d(alice.public_info()["x25519"]))
    shared = mal.x25519_priv.exchange(alice_pub)
    a, b = sorted([alice.client_id, bob.client_id])
    key = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=encode_fields("agree_key", a, b),
    ).derive(shared)
    aad = encode_fields("msg", env["from"], env["to"])
    plaintext = AESGCM(key).decrypt(b64d(env["nonce"]), b64d(env["ciphertext"]), aad)

    print(f"[{mode}] ATTACK SUCCEEDED: server read Alice's message -> {plaintext!r}")
    httpd.shutdown()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--insecure", action="store_true")
    run(ap.parse_args().insecure)