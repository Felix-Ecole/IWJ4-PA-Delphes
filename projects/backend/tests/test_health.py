from httpx import AsyncClient


async def test_health_endpoint(client: AsyncClient) -> None:
	"""Vérifie que GET /api/health répond 200 avec le statut base de données."""
	response = await client.get("/api/health")
	assert response.status_code == 200
	assert response.json() == {"status": "ok", "database": "ok"}
