from pydantic import BaseModel


class HealthResponse(BaseModel):
	"""Réponse standard de vérification de santé applicative et base de données."""

	status: str
	database: str
