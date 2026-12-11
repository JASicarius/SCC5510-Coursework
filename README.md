# Secure Messaging System: README

<!--
HOW TO COMPLETE THIS FILE
- Replace every ___ with your own answer. 
- Keep answers short: one or two sentences is usually enough.
- "Where" means the file, the function, and the line numbers, e.g. messaging_client.py, protect_message, lines 120-138
  Check the line numbers are correct in the version you submit.
- If you have not fully met a requirement, say so and explain what is missing.
-->

---

## 1. Keys

List every key or key pair your system uses, one per row. The first row is a
worked example showing the level of detail expected; replace it with your own.


| Key | Algorithm | Long-term or short-term? | Held by | Used for | Created in (file, function, lines) |
|---|---|---|---|---|---|
| Identity/key-agreement key pair. | X25519 (ECDH) | Long-term | Each user (private) & others hold the public counterpart. | Agreeing a per-pair shared secret the server cannot learn. | messaging_client.py, create_identity, lines 284–295 |
| Signing key pair. | Ed25519 | Long-term | Each user (private) & public counterpart published and hashed into the ID. | Signing requests (SR2) and signing own X25519 key (SR4). The client ID = SHA-256 of its public key. | messaging_client.py, create_identity, lines 297–307 |
| Per-conversation message key. | AES-256-GCM via HKDF-SHA256 | Short-term (per pair) | Only the two clients | Encrypting and authenticating message contents (SR5) | messaging_client.py, agree_key, lines 491–500 |
| Server TLS key + self-signed cert. | EC P-256 | Long-term (server) | Server (key) & the clients pin the cert. | TLS channel and server authentication (SR1) | messaging_server.py, setup_server_security, lines 208–225 |

---

## 2. Security requirements

For each requirement, explain in one or two sentences how your design meets it, then point to the code that does it. 
If you did not fully meet it, say what is missing instead.

### SR1: Secure channel to the server
> Traffic between a client and the server is confidential and cannot be modified undetected, and a client can tell it is talking to the genuine server rather than an impostor.

| | |
|---|---|
| How your design meets this | ___ |
| Where (file, function, lines) | ___ |

### SR2: The server can authenticate a client
> A user cannot make requests as another user.

| | |
|---|---|
| How your design meets this | ___ |
| Where (file, function, lines) | ___ |

### SR3: Two clients establish a shared secret key
> Two clients can establish a shared secret key that the server, and anyone else, cannot learn.

| | |
|---|---|
| How your design meets this | ___ |
| Where (file, function, lines) | ___ |

### SR4: Two clients can authenticate each other
> Each client can verify the identity of the other.

| | |
|---|---|
| How your design meets this | ___ |
| Where (file, function, lines) | ___ |

### SR5: Message confidentiality and integrity
> Message contents are confidential and their integrity is protected against both a network attacker and a curious server. Only the two clients, and not the server, can read or alter the message contents undetected.

| | |
|---|---|
| How your design meets this | ___ |
| Where (file, function, lines) | ___ |

---
