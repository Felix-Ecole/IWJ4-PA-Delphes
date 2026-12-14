from fastapi import APIRouter, Response, status
from tortoise import connections

from app.schemas.common import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def health_check(response: Response) -> HealthResponse:
	"""Vérifie la disponibilité de l'API et la connexion à PostgreSQL."""
	try:
		conn = connections.get("default")
		await conn.execute_query("SELECT 1")
		return HealthResponse(status="ok", database="ok")
	except Exception:
		response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
		return HealthResponse(status="error", database="unreachable")
