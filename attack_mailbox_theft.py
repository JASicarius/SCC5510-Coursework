import argparse
import os
import socket
import threading
import time
import requests

import messaging_server as S
from messaging_client import MessagingClient

CERT = "server_cert.pem"

def free_port():
    with socket.socket() as s:
        s.bind(("localhost", 0))
        return s.getsockname()[1]

def start_server(port, insecure):
    S.INSECURE = insecure
    httpd = S.ThreadingHTTPServer(("localhost", port), S.Handler)
    httpd = S.setup_server_security(httpd, "localhost")
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(1)
    return httpd

def run(insecure):
    for f in ("atk_alice.state", "atk_bob.state"):
        if os.path.exists(f):
            os.remove(f)

    port = free_port()
    httpd = start_server(port, insecure)

    alice = MessagingClient("localhost", port, "atk_alice.state", "alice", insecure)
    alice.connect()
    bob = MessagingClient("localhost", port, "atk_bob.state", "bob", insecure)
    bob.connect()
    bob.send_message(alice.client_id, "secret meeting at noon")

    resp = requests.get(
        f"https://localhost:{port}/receive",
        headers={"5510-Client-ID": alice.client_id},
        verify=CERT,
    )
    stolen = resp.json().get("envelopes", []) if resp.status_code == 200 else []

    success = len(stolen) > 0

    mode = "INSECURE" if insecure else "SECURE"
    if success:
        print(f"[{mode}] ATTACK SUCCEEDED: Mallory read {len(stolen)} of Alice's "
              f"envelope(s) without her signature -> {stolen}")
    else:
        print(f"[{mode}] ATTACK FAILED (status {resp.status_code}): "
              f"server refused the forged /receive")

    httpd.shutdown()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--insecure", action="store_true")
    run(ap.parse_args().insecure)