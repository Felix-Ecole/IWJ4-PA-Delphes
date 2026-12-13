from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
	"""Configuration applicative chargée depuis les variables d'environnement."""

	app_name: str = "Delphes API"
	app_env: str = "development"
	database_url: str = "postgres://delphes:delphes@localhost:5432/delphes"
	generate_schemas: bool = False
	jwt_secret: str = "change-me-in-production"
	jwt_expire_minutes: int = 60
	cors_origins: list[str] = ["http://localhost:5173"]
	upload_dir: str = "/app/uploads"
	max_upload_bytes: int = 10 * 1024 * 1024

	model_config = SettingsConfigDict(
		env_file=".env",
		env_file_encoding="utf-8",
		extra="ignore",
	)


@lru_cache
def get_settings() -> Settings:
	"""Retourne l'instance unique de configuration mise en cache."""
	return Settings()
