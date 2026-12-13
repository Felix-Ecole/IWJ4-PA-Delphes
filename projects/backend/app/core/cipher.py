"""Wrapper pycryptodome pour le chiffrement authentifié AEGIS-256 AEAD (RFC 10032)."""

import base64

from Crypto.Cipher import AEGIS
from Crypto.Random import get_random_bytes

from app.core.config import get_settings

_PREFIX = "aegis256"
_NONCE_LEN = 32
_MAC_LEN = 32


def _b64url_encode(data: bytes) -> str:
	return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(segment: str) -> bytes:
	padding = "=" * (-len(segment) % 4)
	return base64.urlsafe_b64decode(segment + padding)


def encrypt_secret(
	plaintext: str,
	associated_data: bytes = b"",
	key: bytes | None = None,
) -> str:
	"""Chiffre un secret en AEGIS-256 (clé 32 o, nonce 32 o, tag 32 o, AAD optionnel)."""
	resolved_key = key if key is not None else get_settings().totp_encryption_bytes
	nonce = get_random_bytes(_NONCE_LEN)
	cipher = AEGIS.new(resolved_key, AEGIS.AEGIS_256, nonce=nonce, mac_len=_MAC_LEN)
	if associated_data:
		cipher.update(associated_data)
	ciphertext, tag = cipher.encrypt_and_digest(plaintext.encode("utf-8"))
	return f"{_PREFIX}${_b64url_encode(nonce)}${_b64url_encode(ciphertext)}${_b64url_encode(tag)}"


def decrypt_secret(
	token: str,
	associated_data: bytes = b"",
	key: bytes | None = None,
) -> str:
	"""Déchiffre et authentifie un secret chiffré en AEGIS-256."""
	try:
		prefix, nonce_b64, ct_b64, tag_b64 = token.split("$", 3)
	except ValueError as exc:
		raise ValueError("Malformed AEGIS-256 payload") from exc

	if prefix != _PREFIX:
		raise ValueError("Unsupported cipher prefix")

	try:
		nonce = _b64url_decode(nonce_b64)
		ciphertext = _b64url_decode(ct_b64)
		tag = _b64url_decode(tag_b64)
	except Exception as exc:
		raise ValueError("Invalid base64url encoding in AEGIS-256 payload") from exc

	if len(nonce) != _NONCE_LEN or len(tag) != _MAC_LEN:
		raise ValueError("Invalid AEGIS-256 nonce or tag length")

	resolved_key = key if key is not None else get_settings().totp_encryption_bytes
	cipher = AEGIS.new(resolved_key, AEGIS.AEGIS_256, nonce=nonce, mac_len=_MAC_LEN)
	if associated_data:
		cipher.update(associated_data)
	plaintext = cipher.decrypt_and_verify(ciphertext, tag)
	return plaintext.decode("utf-8")


def encrypt_totp_secret(secret: str, user_id: int, key: bytes | None = None) -> str:
	"""Chiffre un secret TOTP Base32 lié cryptographiquement à son identifiant utilisateur."""
	return encrypt_secret(secret, associated_data=f"user:{user_id}:totp".encode("ascii"), key=key)


def decrypt_totp_secret(encrypted: str, user_id: int, key: bytes | None = None) -> str:
	"""Déchiffre un secret TOTP Base32 en vérifiant l'AAD lié à l'utilisateur."""
	return decrypt_secret(
		encrypted,
		associated_data=f"user:{user_id}:totp".encode("ascii"),
		key=key,
	)
