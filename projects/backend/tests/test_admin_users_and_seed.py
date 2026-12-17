from collections.abc import Callable
from datetime import date
from pathlib import Path

from fastapi import FastAPI
from httpx import AsyncClient

from app.db.seed import seed_database
from app.models.attachment import Attachment
from app.models.campaign import Campaign, CampaignPhase
from app.models.decision import CommissionDecision
from app.models.dossier import Dossier
from app.models.enums import CampaignStatus, DossierStatus, PhaseStatus, PhaseType
from app.models.user import User


async def test_users_crud_and_admin_stats_aggregates(
	client: AsyncClient,
	as_user: Callable[[User | None], None],
	role_users: dict[str, User],
	tmp_path: Path,
) -> None:
	"""Vérifie le CRUD /api/users et les agrégats /api/admin/stats."""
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

	# Auto-désactivation Super Admin -> 400
	self_disable = await client.patch(
		f"/api/users/{role_users['admin'].id}",
		json={"is_active": False},
	)
	assert self_disable.status_code == 400

	# Seed idempotent + vérification des stats SQL réelles
	await seed_database(upload_dir=tmp_path / "uploads")
	stats_res = await client.get("/api/admin/stats")
	assert stats_res.status_code == 200
	stats = stats_res.json()
	assert stats["total_submissions"] == 8
	assert stats["approved_count"] == 2
	assert stats["rejected_count"] == 1
	assert stats["pending_count"] == 5
	assert stats["acceptance_rate"] == 25.0
	assert stats["total_budget"] == 548000
	assert len(stats["pending_dossiers"]) == 5


async def test_seed_is_idempotent_coherent_and_resettable(
	client: AsyncClient,
	as_user: Callable[[User | None], None],
	app_instance: FastAPI,
	tmp_path: Path,
) -> None:
	"""Vérifie idempotence, cohérence métier 2026-2027, PDF téléchargeable et --reset."""
	uploads = tmp_path / "uploads"
	await seed_database(reset=True, upload_dir=uploads)
	await seed_database(reset=False, upload_dir=uploads)

	users = await User.all()
	assert len(users) == 9
	# Aucun doublon de nom (ex. "Marie Leclerc")
	assert len({u.name for u in users}) == len(users)

	assert await Campaign.all().count() == 4
	assert await CampaignPhase.all().count() == 12
	assert await Dossier.all().count() == 8
	assert await CommissionDecision.all().count() == 4
	assert await Attachment.all().count() == 1

	# Vérifie que les dates sont ancrées autour de date.today() (et pas 2025)
	open_campaigns = await Campaign.filter(status=CampaignStatus.OPEN).all()
	assert len(open_campaigns) == 2
	for camp in open_campaigns:
		assert camp.closes_at >= date.today()

	# Aucun dossier Approved ou Rejected dans une campagne en phase Opening
	dossiers = (
		await Dossier.all().select_related("campaign", "author").prefetch_related("decisions")
	)
	for dossier in dossiers:
		opening = await CampaignPhase.get(campaign=dossier.campaign, type=PhaseType.OPENING)
		if opening.status == PhaseStatus.ACTIVE:
			assert dossier.status == DossierStatus.PENDING
		if opening.start_date and opening.end_date:
			assert opening.start_date <= dossier.submitted_at.date() <= opening.end_date
		if dossier.status in (DossierStatus.APPROVED, DossierStatus.REJECTED):
			assert any(dec.decision == dossier.status for dec in dossier.decisions)

	# Au moins un dossier personnel pour manager@delphes.fr
	manager = await User.get(email="manager@delphes.fr")
	assert await Dossier.filter(author=manager).count() >= 1

	# Pièce jointe PDF réelle présente sur disque et téléchargeable en HTTP 200
	att = await Attachment.first()
	assert att is not None
	admin = await User.get(email="admin@delphes.fr")
	as_user(admin)
	dl = await client.get(f"/api/attachments/{att.id}/download")
	assert dl.status_code == 200
	assert dl.content.startswith(b"%PDF-1.4")

	# --reset purge une donnée parasite puis re-seede proprement
	await User.create(
		email="ephemeral@company.com",
		name="Temp User",
		initials="TU",
		password_hash="x",
	)
	assert await User.all().count() == 10
	await seed_database(reset=True, upload_dir=uploads)
	assert await User.all().count() == 9
	assert await Dossier.all().count() == 8
