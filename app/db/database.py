from typing import Any

from app.core.config import get_settings

MODEL_MODULES: list[str] = [
	"app.models.user",
	"app.models.campaign",
	"app.models.dossier",
	"app.models.attachment",
	"app.models.decision",
]


def get_tortoise_config(db_url: str) -> dict[str, Any]:
	"""Construit le dictionnaire de configuration Tortoise ORM avec migrations natives."""
	return {
		"connections": {"default": db_url},
		"apps": {
			"models": {
				"models": MODEL_MODULES,
				"default_connection": "default",
				"migrations": "app.db.migrations",
			}
		},
		"use_tz": True,
		"timezone": "UTC",
	}


TORTOISE_ORM: dict[str, Any] = get_tortoise_config(get_settings().database_url)
