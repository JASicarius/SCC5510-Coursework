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
| How your design meets this | The channel runs over TLS 1.2+ to encrypt all traffic and detect tampering. The server uses a self signed certificate (which is created once and reused), then the client pins this certificate via "verify" and then rejects any other servers not presenting that exact certificate, which authenticates the server.  |
| Where (file, function, lines) | setup_server_security in messaging_server.py (lines 211-224), URL_SCHEME in messaging_client.py (line 128) & server_options in messaging_client.py (line 372). |

### SR2: The server can authenticate a client
> A user cannot make requests as another user.

| | |
|---|---|
| How your design meets this | Every request carries an Ed25519 signature with the method, path, body, timestamp and nonce. The server verifies this against the registered key and rejects outdated (timestamp skew) or replayed (seen nonce) requests.|
| Where (file, function, lines) | auth_headers in messaging_client.py (lines 388-397) & get_caller in messaging_server.py (lines 276-300). |

### SR3: Two clients establish a shared secret key
> Two clients can establish a shared secret key that the server, and anyone else, cannot learn.

| | |
|---|---|
| How your design meets this | X25519 ECDH gives a shared secret which only the two clients can compute. HKDF-SHA256 derives the AES key, both clients contribute their public key, and the server only ever sees the public keys so it can't run the ECDH to learn the private key(s).|
| Where (file, function, lines) | agree_key in messaging_client.py (lines 491-500). |

### SR4: Two clients can authenticate each other
> Each client can verify the identity of the other.

| | |
|---|---|
| How your design meets this | The client ID is a SHA-256 of the Ed25519 public key, and each user signs their X25519 key with it. The verify_contact_keys function checks the hash matches the out-of-band peer_id and that the signature is valid. This means a swapped key would fail, and the signature can't be forged without the private key. This is enforced on the server as well through check_registration. |
| Where (file, function, lines) | verify_contact_keys in messaging_client.py (lines 468-482) & check_registration in messaging_server.py (lines 434-433).|

### SR5: Message confidentiality and integrity
> Message contents are confidential and their integrity is protected against both a network attacker and a curious server. Only the two clients, and not the server, can read or alter the message contents undetected.

| | |
|---|---|
| How your design meets this | Each message is encrypted with AES-256-GCM under fresh 96-bit nonce. The AAD binds sender & recipient IDs, so a tampered or redirected envelope fails the integrity check on decryption. Only the two clients (sender/recipient) hold the key, so the server only relays ciphertext which it cannot read or alter undetected. |
| Where (file, function, lines) | send_message in messaging_client.py (lines 522-532) & unprotect_message in messaging_client.py (lines 557-564)|
---

## Limitations

1. Long-term private keys are stored unencrypted in the client `.state` file and the server key file, which are readable by anyone with file access.
2. Each pair uses one long-term X25519 key, so if a private key is compromised it exposes all past messages.
3. `SEEN_NONCES` grows without bound and none are ever removed, a long-running server would need to expire old nonces to prevent this being a problem. Since requests older than MAX_SKEW are already rejected than older nonces could easily be expired without any downside.
4. The server certificate is self-signed and pinned with no CA or rotation, which introduces a trust on first use weakness.

## AI Acknowledgement

System: Claude (Opus 4.8)
Publisher: Anthropic
URL: https://claude.ai
What Claude assisted with:
1. Helping plan the stages/order of implementation.
2. Assisting with debugging errors in my code.
3. Reviewed my code at the end of each stage.
4. Re-explained cryptographic concepts from the lectures where appropriate, to ensure I fully understood what I was building.