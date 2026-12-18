import base64
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Clés de 32 octets (64 chars hex) par défaut pour le développement et les tests locaux uniquement
_DEV_PASSWORD_PEPPER_HEX = "11" * 32
_DEV_TOTP_ENCRYPTION_HEX = "22" * 32
_DEV_CWT_SIGNING_HEX = "33" * 32


def _read_secret_file(path_str: str | None) -> str | None:
	"""Lit un secret monté sur disque (ex. /run/secrets/*) en ignorant les sauts de ligne."""
	if not path_str:
		return None
	path = Path(path_str)
	if not path.is_file():
		return None
	return path.read_text(encoding="utf-8").strip()


def parse_key_32_bytes(raw: str, name: str) -> bytes:
	"""Décode et valide une clé cryptographique de 32 octets exacts (hex 64 chars ou base64url)."""
	cleaned = raw.strip()
	if len(cleaned) == 64:
		try:
			decoded = bytes.fromhex(cleaned)
			if len(decoded) == 32:
				return decoded
		except ValueError:
			pass

	try:
		padding = "=" * (-len(cleaned) % 4)
		decoded = base64.urlsafe_b64decode(cleaned + padding)
		if len(decoded) == 32:
			return decoded
	except Exception:
		pass

	raise ValueError(f"{name} must decode to exactly 32 bytes (64 hex chars or base64url)")


class Settings(BaseSettings):
	"""Configuration applicative chargée depuis les variables et fichiers secrets (*_FILE)."""

	app_name: str = "Delphes API"
	app_env: str = "development"
	database_url: str = Field(
		default="postgres://delphes:delphes@localhost:5432/delphes",
		repr=False,
	)
	database_url_file: str | None = None
	db_password_file: str | None = None
	db_user: str = "delphes"
	db_host: str = "postgres"
	db_port: int = 5432
	db_name: str = "delphes"
	generate_schemas: bool = True

	# 3 clés cryptographiques distinctes de 32 octets (env ou *_FILE Docker Secrets)
	password_pepper_key: str = Field(default=_DEV_PASSWORD_PEPPER_HEX, repr=False)
	password_pepper_key_file: str | None = None
	totp_encryption_key: str = Field(default=_DEV_TOTP_ENCRYPTION_HEX, repr=False)
	totp_encryption_key_file: str | None = None
	cwt_signing_key: str = Field(default=_DEV_CWT_SIGNING_HEX, repr=False)
	cwt_signing_key_file: str | None = None
	token_expire_minutes: int = 60

	cors_origins: list[str] = ["http://localhost:5173"]
	upload_dir: str = "/app/uploads"
	max_upload_bytes: int = 10 * 1024 * 1024
	glitchtip_dsn: str = Field(default="", repr=False)
	glitchtip_internal_url: str = "http://glitchtip:8000"
	glitchtip_domain: str = ""
	glitchtip_traces_sample_rate: float = 0.0
	smtp_host: str = ""
	smtp_port: int = 1025
	smtp_from: str = "noreply@delphes.home.svdv.fr"
	app_public_url: str = "https://delphes.home.svdv.fr"

	model_config = SettingsConfigDict(
		env_file=".env",
		env_file_encoding="utf-8",
		extra="ignore",
	)

	@model_validator(mode="after")
	def load_docker_secrets(self) -> "Settings":
		"""Charge les secrets Docker Swarm depuis *_FILE et valide les 3 clés de 32 octets."""
		for field_name, file_field in (
			("password_pepper_key", "password_pepper_key_file"),
			("totp_encryption_key", "totp_encryption_key_file"),
			("cwt_signing_key", "cwt_signing_key_file"),
		):
			secret_val = _read_secret_file(getattr(self, file_field))
			if secret_val:
				setattr(self, field_name, secret_val)
			parse_key_32_bytes(getattr(self, field_name), field_name.upper())

		db_url_from_file = _read_secret_file(self.database_url_file)
		if db_url_from_file:
			self.database_url = db_url_from_file
		else:
			db_pass = _read_secret_file(self.db_password_file)
			if db_pass:
				encoded_pass = quote(db_pass, safe="")
				self.database_url = (
					f"postgres://{self.db_user}:{encoded_pass}"
					f"@{self.db_host}:{self.db_port}/{self.db_name}"
				)
		return self

	@property
	def password_pepper_bytes(self) -> bytes:
		"""Retourne la clé poivre Argon2id (32 octets)."""
		return parse_key_32_bytes(self.password_pepper_key, "PASSWORD_PEPPER_KEY")

	@property
	def totp_encryption_bytes(self) -> bytes:
		"""Retourne la clé AEGIS-256 pour le chiffrement des secrets TOTP (32 octets)."""
		return parse_key_32_bytes(self.totp_encryption_key, "TOTP_ENCRYPTION_KEY")

	@property
	def cwt_signing_bytes(self) -> bytes:
		"""Retourne la clé symétrique HS256 pour signer les CWT (32 octets)."""
		return parse_key_32_bytes(self.cwt_signing_key, "CWT_SIGNING_KEY")


@lru_cache
def get_settings() -> Settings:
	"""Retourne l'instance unique de configuration mise en cache."""
	return Settings()
