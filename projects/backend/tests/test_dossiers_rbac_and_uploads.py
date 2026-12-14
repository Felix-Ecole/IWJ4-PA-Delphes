from collections.abc import Callable

from httpx import AsyncClient

from app.models.user import User


async def test_dossiers_rbac_including_manager_team_scope(
	client: AsyncClient,
	as_user: Callable[[User | None], None],
	role_users: dict[str, User],
) -> None:
	"""Vérifie le périmètre de lecture des 4 rôles dont le Manager via manager_id."""
	as_user(role_users["admin"])
	campaign_id = (
		await client.post(
			"/api/campaigns",
			json={"name": "RBAC Campaign", "closes_at": "2025-05-01", "total_budget": 200000},
		)
	).json()["id"]

	# Team Employee soumet un dossier
	as_user(role_users["employee_team"])
	team_dossier = (
		await client.post(
			"/api/dossiers",
			json={
				"campaign_id": campaign_id,
				"title": "Team Initiative",
				"description": "Owned by subordinate",
				"budget": 15000,
			},
		)
	).json()

	# Other Employee soumet un dossier hors équipe du Manager
	as_user(role_users["employee_other"])
	other_dossier = (
		await client.post(
			"/api/dossiers",
			json={
				"campaign_id": campaign_id,
				"title": "Marketing Initiative",
				"description": "Outside manager team",
				"budget": 12000,
			},
		)
	).json()

	# Manager soumet aussi son propre dossier
	as_user(role_users["manager"])
	manager_dossier = (
		await client.post(
			"/api/dossiers",
			json={
				"campaign_id": campaign_id,
				"title": "Manager Initiative",
				"description": "Owned by manager",
				"budget": 20000,
			},
		)
	).json()

	# Employee ne voit que ses propres dossiers
	as_user(role_users["employee_team"])
	emp_list = (await client.get("/api/dossiers")).json()
	assert [d["id"] for d in emp_list] == [team_dossier["id"]]
	assert (await client.get(f"/api/dossiers/{other_dossier['id']}")).status_code == 403

	# Manager voit ses dossiers + ceux de ses subordonnés (pas other_dossier)
	as_user(role_users["manager"])
	mgr_list = (await client.get("/api/dossiers")).json()
	assert {d["id"] for d in mgr_list} == {manager_dossier["id"], team_dossier["id"]}
	mgr_mine = (await client.get("/api/dossiers?mine=true")).json()
	assert [d["id"] for d in mgr_mine] == [manager_dossier["id"]]
	assert (await client.get(f"/api/dossiers/{team_dossier['id']}")).status_code == 200
	assert (await client.get(f"/api/dossiers/{other_dossier['id']}")).status_code == 403

	# Commission et Super Admin voient les 3 dossiers
	for role_key in ("commission", "admin"):
		as_user(role_users[role_key])
		all_items = (await client.get("/api/dossiers")).json()
		assert len(all_items) == 3


async def test_attachments_upload_validation_download_and_delete(
	client: AsyncClient,
	as_user: Callable[[User | None], None],
	role_users: dict[str, User],
) -> None:
	"""Vérifie l'upload multipart (.pdf/.xlsx/.docx <= 10 Mo), le download et la suppression."""
	as_user(role_users["admin"])
	campaign_id = (
		await client.post(
			"/api/campaigns",
			json={"name": "Upload Campaign", "closes_at": "2025-05-01", "total_budget": 100000},
		)
	).json()["id"]

	as_user(role_users["employee_team"])
	dossier_id = (
		await client.post(
			"/api/dossiers",
			json={
				"campaign_id": campaign_id,
				"title": "Dossier With Files",
				"description": "Attach test",
				"budget": 10000,
			},
		)
	).json()["id"]

	# Extension refusée (.exe)
	bad_ext = await client.post(
		f"/api/dossiers/{dossier_id}/attachments",
		files=[("files", ("malware.exe", b"MZ", "application/octet-stream"))],
	)
	assert bad_ext.status_code == 400

	# Fichier > 10 Mo refusé (413)
	too_big = await client.post(
		f"/api/dossiers/{dossier_id}/attachments",
		files=[("files", ("huge.pdf", b"x" * (10 * 1024 * 1024 + 1), "application/pdf"))],
	)
	assert too_big.status_code == 413

	# Upload PDF valide
	pdf_bytes = b"%PDF-1.4\nDelphes spec\n"
	ok_upload = await client.post(
		f"/api/dossiers/{dossier_id}/attachments",
		files=[("files", ("brief.pdf", pdf_bytes, "application/pdf"))],
	)
	assert ok_upload.status_code == 201
	attachment_id = ok_upload.json()[0]["id"]

	# Téléchargement autorisé pour le Manager de l'équipe, interdit pour un autre employé
	as_user(role_users["employee_other"])
	assert (await client.get(f"/api/attachments/{attachment_id}/download")).status_code == 403

	as_user(role_users["manager"])
	dl = await client.get(f"/api/attachments/{attachment_id}/download")
	assert dl.status_code == 200
	assert dl.content == pdf_bytes

	# Suppression par l'auteur
	as_user(role_users["employee_team"])
	del_res = await client.delete(f"/api/attachments/{attachment_id}")
	assert del_res.status_code == 204
	assert (await client.get(f"/api/attachments/{attachment_id}/download")).status_code == 404
