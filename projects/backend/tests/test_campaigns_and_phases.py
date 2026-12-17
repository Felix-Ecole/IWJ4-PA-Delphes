from collections.abc import Callable

from httpx import AsyncClient

from app.models.user import User


async def test_campaign_creation_auto_creates_three_phases_and_rbac(
	client: AsyncClient,
	as_user: Callable[[User | None], None],
	role_users: dict[str, User],
) -> None:
	"""Vérifie le RBAC sur la création de campagne et l'initialisation des 3 phases."""
	payload = {
		"name": "Q1 Innovation",
		"closes_at": "2025-03-31",
		"total_budget": 100000,
	}

	# Sans authentification -> 401
	res_unauth = await client.post("/api/campaigns", json=payload)
	assert res_unauth.status_code == 401

	# Employee / Commission -> 403
	as_user(role_users["employee_team"])
	assert (await client.post("/api/campaigns", json=payload)).status_code == 403
	as_user(role_users["commission"])
	assert (await client.post("/api/campaigns", json=payload)).status_code == 403

	# Super Admin -> 201 avec 3 phases ordonnées
	as_user(role_users["admin"])
	res = await client.post("/api/campaigns", json=payload)
	assert res.status_code == 201
	data = res.json()
	assert data["total_budget"] == 100000
	assert data["remaining_budget"] == 100000
	assert [p["type"] for p in data["phases"]] == ["opening", "review", "closure"]
	assert [p["status"] for p in data["phases"]] == ["Active", "Upcoming", "Upcoming"]


async def test_three_phase_lifecycle_and_negative_budget_closure_lock(
	client: AsyncClient,
	as_user: Callable[[User | None], None],
	role_users: dict[str, User],
) -> None:
	"""Teste les 3 phases, le budget négatif en review et le verrou de clôture."""
	as_user(role_users["admin"])
	camp_res = await client.post(
		"/api/campaigns",
		json={"name": "Budget Lock Test", "closes_at": "2025-06-30", "total_budget": 50000},
	)
	campaign_id = camp_res.json()["id"]

	# Phase opening : soumission et édition autorisées, décision commission bloquée
	as_user(role_users["employee_team"])
	d1 = (
		await client.post(
			"/api/dossiers",
			json={
				"campaign_id": campaign_id,
				"title": "Project Alpha",
				"description": "Alpha description",
				"objectives": "Cost reduction\nReliability",
				"budget": 40000,
			},
		)
	).json()
	d2 = (
		await client.post(
			"/api/dossiers",
			json={
				"campaign_id": campaign_id,
				"title": "Project Beta",
				"description": "Beta description",
				"objectives": ["Speed"],
				"budget": 30000,
			},
		)
	).json()

	patch_ok = await client.patch(f"/api/dossiers/{d1['id']}", json={"title": "Project Alpha v2"})
	assert patch_ok.status_code == 200

	as_user(role_users["commission"])
	decision_in_opening = await client.post(
		f"/api/dossiers/{d1['id']}/decision",
		json={"decision": "Approved", "comment": "Too early"},
	)
	assert decision_in_opening.status_code == 400

	# Passage en phase review
	as_user(role_users["admin"])
	to_review = await client.put(
		f"/api/campaigns/{campaign_id}/phases",
		json={
			"phases": [
				{"type": "opening", "status": "Completed"},
				{"type": "review", "status": "Active"},
				{"type": "closure", "status": "Upcoming"},
			]
		},
	)
	assert to_review.status_code == 200

	# En review : soumissions et éditions bloquées
	as_user(role_users["employee_team"])
	blocked_create = await client.post(
		"/api/dossiers",
		json={
			"campaign_id": campaign_id,
			"title": "Late Project",
			"description": "Too late",
			"budget": 5000,
		},
	)
	assert blocked_create.status_code == 400
	assert (
		await client.patch(f"/api/dossiers/{d1['id']}", json={"title": "Nope"})
	).status_code == 400

	# En review : commission commente et approuve au-delà du budget (remaining = -20000)
	as_user(role_users["commission"])
	comment_res = await client.post(
		f"/api/dossiers/{d1['id']}/comments",
		json={"comment": "Needs budget review"},
	)
	assert comment_res.status_code == 201

	app1 = await client.post(
		f"/api/dossiers/{d1['id']}/decision",
		json={"decision": "Approved", "comment": "OK 1"},
	)
	assert app1.status_code == 200
	assert app1.json()["campaign"]["remaining_budget"] == 10000

	app2 = await client.post(
		f"/api/dossiers/{d2['id']}/decision",
		json={"decision": "Approved", "comment": "OK 2 (preview overdraft)"},
	)
	assert app2.status_code == 200
	assert app2.json()["campaign"]["remaining_budget"] == -20000

	# Verrou de clôture : passage en closure ou statut Closed/Done refusé tant que budget < 0
	as_user(role_users["admin"])
	blocked_closure_phase = await client.put(
		f"/api/campaigns/{campaign_id}/phases",
		json={
			"phases": [
				{"type": "review", "status": "Completed"},
				{"type": "closure", "status": "Active"},
			]
		},
	)
	assert blocked_closure_phase.status_code == 400

	blocked_closed_status = await client.patch(
		f"/api/campaigns/{campaign_id}",
		json={"status": "Closed"},
	)
	assert blocked_closed_status.status_code == 400

	blocked_done_status = await client.patch(
		f"/api/campaigns/{campaign_id}",
		json={"status": "Done"},
	)
	assert blocked_done_status.status_code == 400

	# Rééquilibrage du budget campagne -> clôture autorisée puis lecture seule
	rebalance = await client.patch(
		f"/api/campaigns/{campaign_id}",
		json={"total_budget": 80000, "status": "Closed"},
	)
	assert rebalance.status_code == 200
	assert rebalance.json()["remaining_budget"] == 10000

	to_closure = await client.put(
		f"/api/campaigns/{campaign_id}/phases",
		json={
			"phases": [
				{"type": "review", "status": "Completed"},
				{"type": "closure", "status": "Active"},
			]
		},
	)
	assert to_closure.status_code == 200

	# En closure : commentaires et suppressions bloqués
	as_user(role_users["commission"])
	assert (
		await client.post(f"/api/dossiers/{d1['id']}/comments", json={"comment": "Closed"})
	).status_code == 400
	detail_closure = await client.get(f"/api/dossiers/{d1['id']}")
	assert detail_closure.status_code == 200
	assert detail_closure.json()["campaign_status"] == "Done"
	assert detail_closure.json()["campaign_active_phase"] == "closure"


async def test_phases_update_syncs_campaign_status_and_dossier_fields(
	client: AsyncClient,
	as_user: Callable[[User | None], None],
	role_users: dict[str, User],
) -> None:
	"""Vérifie la synchro campaign.status <-> phases et les champs dossier associés."""
	as_user(role_users["admin"])
	camp = (
		await client.post(
			"/api/campaigns",
			json={"name": "Sync Phase Campaign", "closes_at": "2027-02-28", "total_budget": 120000},
		)
	).json()
	campaign_id = camp["id"]
	assert camp["status"] == "Open"

	as_user(role_users["employee_team"])
	dossier = (
		await client.post(
			"/api/dossiers",
			json={
				"campaign_id": campaign_id,
				"title": "Sync Test Dossier",
				"description": "Vérification synchro phase active.",
				"budget": 20000,
			},
		)
	).json()
	assert dossier["campaign_status"] == "Open"
	assert dossier["campaign_active_phase"] == "opening"

	list_items = (await client.get("/api/dossiers")).json()
	assert list_items[0]["campaign_status"] == "Open"
	assert list_items[0]["campaign_active_phase"] == "opening"

	# Passage en review -> campaign.status devient Closed
	as_user(role_users["admin"])
	review_res = await client.put(
		f"/api/campaigns/{campaign_id}/phases",
		json={
			"phases": [
				{"type": "opening", "status": "Completed"},
				{"type": "review", "status": "Active"},
				{"type": "closure", "status": "Upcoming"},
			]
		},
	)
	assert review_res.status_code == 200
	assert (await client.get(f"/api/campaigns/{campaign_id}")).json()["status"] == "Closed"

	detail_review = (await client.get(f"/api/dossiers/{dossier['id']}")).json()
	assert detail_review["campaign_status"] == "Closed"
	assert detail_review["campaign_active_phase"] == "review"

	# Passage en closure -> campaign.status devient Done
	closure_res = await client.put(
		f"/api/campaigns/{campaign_id}/phases",
		json={
			"phases": [
				{"type": "review", "status": "Completed"},
				{"type": "closure", "status": "Active"},
			]
		},
	)
	assert closure_res.status_code == 200
	assert (await client.get(f"/api/campaigns/{campaign_id}")).json()["status"] == "Done"

	# Retour en opening -> campaign.status redevient Open
	reopen_res = await client.put(
		f"/api/campaigns/{campaign_id}/phases",
		json={
			"phases": [
				{"type": "opening", "status": "Active"},
				{"type": "review", "status": "Upcoming"},
				{"type": "closure", "status": "Upcoming"},
			]
		},
	)
	assert reopen_res.status_code == 200
	assert (await client.get(f"/api/campaigns/{campaign_id}")).json()["status"] == "Open"
