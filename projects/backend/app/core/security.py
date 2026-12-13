"""Points de branchement sécurité pour le binôme (hachage, JWT et TOTP RFC 6238)."""

import hashlib
import secrets


def hash_password(plain_password: str) -> str:
	"""Hache un mot de passe via PBKDF2-HMAC-SHA256 (compatible stdlib, remplaçable par Argon2)."""
	salt = secrets.token_hex(16)
	digest = hashlib.pbkdf2_hmac(
		"sha256", plain_password.encode("utf-8"), salt.encode("utf-8"), 100_000
	)
	return f"pbkdf2_sha256${salt}${digest.hex()}"


def verify_password(plain_password: str, password_hash: str) -> bool:
	"""Vérifie un mot de passe en clair contre son empreinte stockée (TODO binôme pour login)."""
	raise NotImplementedError("TODO binôme : implémenter la vérification de mot de passe.")


def create_access_token(subject: str, scope: str = "access") -> str:
	"""Génère un JWT signé (access token ou challenge_token temporaire TOTP)."""
	raise NotImplementedError("TODO binôme : implémenter la génération JWT.")


def decode_access_token(token: str) -> dict[str, object]:
	"""Décode et valide la signature ainsi que l'expiration d'un JWT."""
	raise NotImplementedError("TODO binôme : implémenter le décodage JWT.")


def generate_totp_secret() -> str:
	"""Génère un secret Base32 aléatoire pour l'enrôlement 2FA."""
	raise NotImplementedError("TODO binôme : générer un secret TOTP Base32.")


def verify_totp_code(secret: str, code: str) -> bool:
	"""Valide un code TOTP à 6 chiffres selon la RFC 6238 (fenêtre +/- 1 pas)."""
	raise NotImplementedError("TODO binôme : implémenter la vérification TOTP côté serveur.")
