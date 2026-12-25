"""Lock video bundles so that they can wait in a public place.

Anyone can lock a bundle with the public key in channels/<channel>/cloud_key.json. Only the GitHub
job can open it: the private key is derived from the YouTube sign-in kept in GitHub's encrypted
secrets, so there is no second secret to store and nothing in the repo can open a bundle.
"""
from __future__ import annotations

import hashlib
import hmac
import json

from nacl.public import PrivateKey, PublicKey, SealedBox

CONTEXT = b"kathaverse cloud upload bundle key v1"


def private_key(token_json: str) -> PrivateKey:
    """From the OAuth client secret, which stays the same when the owner signs in again."""
    secret = json.loads(token_json).get("client_secret")
    if not secret:
        raise RuntimeError("the YouTube sign-in has no client_secret: copy the whole token file")
    return PrivateKey(hmac.new(secret.encode(), CONTEXT, hashlib.sha256).digest())


def public_hex(key: PrivateKey) -> str:
    return bytes(key.public_key).hex()


def seal(data: bytes, public: str) -> bytes:
    return SealedBox(PublicKey(bytes.fromhex(public))).encrypt(data)


def unseal(data: bytes, key: PrivateKey) -> bytes:
    return SealedBox(key).decrypt(data)
