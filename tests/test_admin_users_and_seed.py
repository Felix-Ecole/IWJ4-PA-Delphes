from collections.abc import Callable

from fastapi import FastAPI
from httpx import AsyncClient

from app.db.seed import seed_database
from app.models.campaign import Campaign, CampaignPhase
from app.models.dossier import Dossier
from app.models.user import User


async def test_users_crud_and_admin_stats_aggregates(
	client: AsyncClient,
	as_user: Callable[[User | None], None],
	role_users: dict[str, User],
) -> None:
	"""Vérifie le CRUD /api/users, les agrégats /api/admin/stats et les stubs auth binôme."""
	# Vérifie que les stubs binôme restent à 501
	assert (
		await client.post(
			"/api/auth/login",
			json={"email": "admin@delphes.fr", "password": "secret123"},
		)
	).status_code == 501
	assert (
		await client.post(
			"/api/auth/totp/verify",
			json={"challenge_token": "tok", "code": "123456"},
		)
	).status_code == 501

	# Accès /api/users et /api/admin/stats réservé Super Admin
	as_user(role_users["employee_team"])
	assert (await client.get("/api/users")).status_code == 403
	assert (await client.get("/api/admin/stats")).status_code == 403

	as_user(role_users["admin"])
	created = await client.post(
		"/api/users",
		json={
			"email": "new.dev@company.com",
			"name": "Alice Martin",
			"password": "password123",
			"role": "Employee",
			"department": "Engineering",
			"manager_id": role_users["manager"].id,
		},
	)
	assert created.status_code == 201
	created_user = created.json()
	assert created_user["initials"] == "AM"
	assert created_user["manager_id"] == role_users["manager"].id

	# Doublon email -> 409
	dup = await client.post(
		"/api/users",
		json={
			"email": "new.dev@company.com",
			"name": "Alice Clone",
			"password": "password123",
		},
	)
	assert dup.status_code == 409

	# Auto-référence manager_id -> 400
	self_mgr = await client.patch(
		f"/api/users/{created_user['id']}",
		json={"manager_id": created_user["id"]},
	)
	assert self_mgr.status_code == 400

	# Seed idempotent + vérification des stats SQL réelles
	await seed_database()
	stats_res = await client.get("/api/admin/stats")
	assert stats_res.status_code == 200
	stats = stats_res.json()
	assert stats["total_submissions"] == 6
	assert stats["approved_count"] == 2
	assert stats["rejected_count"] == 1
	assert stats["pending_count"] == 3
	assert stats["acceptance_rate"] == 33.3
	assert stats["total_budget"] == 365000
	assert len(stats["pending_dossiers"]) == 3


async def test_seed_is_idempotent(app_instance: FastAPI) -> None:
	"""Vérifie qu'exécuter seed_database() deux fois ne duplique aucune donnée."""
	await seed_database()
	await seed_database()

	assert await User.all().count() == 9
	assert await Campaign.all().count() == 4
	assert await CampaignPhase.all().count() == 12
	assert await Dossier.all().count() == 6
