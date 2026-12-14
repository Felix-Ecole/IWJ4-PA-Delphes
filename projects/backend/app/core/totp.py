"""Implémentation maison TOTP RFC 6238 appuyée sur pycryptodome (HMAC-SHA1 et CSPRNG)."""

import base64
import hmac
import struct
import time
from urllib.parse import quote

from Crypto.Hash import HMAC, SHA1
from Crypto.Random import get_random_bytes


def generate_totp_secret() -> str:
	"""Génère un secret Base32 aléatoire de 160 bits pour l'enrôlement 2FA."""
	return base64.b32encode(get_random_bytes(20)).decode("ascii").rstrip("=")


def build_otpauth_uri(email: str, secret: str, issuer: str = "Delphes") -> str:
	"""Construit l'URI otpauth:// conforme pour Google Authenticator / FreeOTP."""
	label = quote(f"{issuer}:{email}")
	return f"otpauth://totp/{label}?secret={secret}&issuer={quote(issuer)}"


def _totp_at(secret: str, counter: int) -> str:
	"""Calcule un code HOTP/TOTP à 6 chiffres pour un compteur donné (RFC 4226 / 6238)."""
	normalized = secret.strip().upper()
	padded = normalized + "=" * (-len(normalized) % 8)
	key = base64.b32decode(padded, casefold=True)
	msg = struct.pack(">Q", counter)
	digest = HMAC.new(key, msg, digestmod=SHA1).digest()
	offset = digest[-1] & 0x0F
	binary = struct.unpack(">I", digest[offset : offset + 4])[0] & 0x7FFFFFFF
	return f"{binary % 1_000_000:06d}"


def verify_totp_code(secret: str, code: str, window: int = 1, for_time: int | None = None) -> bool:
	"""Valide un code TOTP à 6 chiffres selon la RFC 6238 (fenêtre +/- 1 pas de 30 s)."""
	cleaned = code.strip()
	if len(cleaned) != 6 or not cleaned.isdigit() or not secret:
		return False

	timestamp = int(time.time()) if for_time is None else for_time
	counter = timestamp // 30
	try:
		for step in range(-window, window + 1):
			if hmac.compare_digest(_totp_at(secret, counter + step), cleaned):
				return True
	except Exception:
		return False
	return False
