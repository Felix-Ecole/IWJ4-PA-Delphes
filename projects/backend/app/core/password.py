"""Wrapper pycryptodome pour le hachage Argon2id conforme OWASP avec poivre 32 octets."""

from Crypto.Protocol.KDF import Argon2Profile, argon2_check, argon2_hash
from Crypto.Random import get_random_bytes

from app.core.config import get_settings


def hash_password(plain_password: str, pepper: bytes | None = None) -> str:
	"""Hache un mot de passe via Argon2id (OWASP 19 MiB, t=2, p=1), sel aléatoire et poivre."""
	secret = pepper if pepper is not None else get_settings().password_pepper_bytes
	salt = get_random_bytes(16)
	phc_bytes = argon2_hash(
		plain_password,
		profile=Argon2Profile.OWASP_2023_19MIB,
		salt=salt,
		secret=secret,
	)
	return phc_bytes.decode("ascii")


def verify_password(
	plain_password: str,
	password_hash: str,
	pepper: bytes | None = None,
) -> bool:
	"""Vérifie un mot de passe contre son empreinte PHC Argon2id avec le poivre configuré."""
	if not password_hash or not password_hash.startswith("$argon2id$"):
		return False
	secret = pepper if pepper is not None else get_settings().password_pepper_bytes
	try:
		argon2_check(plain_password, password_hash, secret=secret)
		return True
	except ValueError:
		return False
