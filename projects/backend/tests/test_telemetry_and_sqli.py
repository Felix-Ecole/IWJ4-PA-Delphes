import json
from collections.abc import Callable
from datetime import date, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
from fastapi import FastAPI
from httpx import AsyncClient

from app.api.routes.telemetry import MAX_ENVELOPE_BYTES
from app.core.config import Settings, get_settings
from app.models.campaign import Campaign, CampaignPhase
from app.models.dossier import Dossier
from app.models.enums import CampaignStatus, DossierStatus, PhaseStatus, PhaseType
from app.models.user import User


def _build_envelope(dsn: str, extra_payload: str = '{"type":"event"}\n{"message":"boom"}') -> bytes:
	header = json.dumps({"event_id": "1234567890abcdef1234567890abcdef", "dsn": dsn})
	return f"{header}\n{extra_payload}\n".encode()


async def test_telemetry_tunnel_relays_valid_same_origin_envelope(
	app_instance: FastAPI,
	client: AsyncClient,
) -> None:
	"""Vérifie le relais d'une enveloppe valide vers GlitchTip interne sans authentification."""
	custom_settings = Settings(
		database_url="sqlite://:memory:",
		cors_origins=["https://delphes.home.svdv.fr", "https://figma.home.svdv.fr"],
		glitchtip_internal_url="http://glitchtip:8000",
		glitchtip_domain="glitchtip.home.svdv.fr",
	)
	app_instance.dependency_overrides[get_settings] = lambda: custom_settings

	public_key = "50f7ce4b7c9946a7b5014f48c5b92b62"
	envelope = _build_envelope(f"https://{public_key}@delphes.home.svdv.fr/_e/2")
	mocked_upstream = httpx.Response(
		status_code=200,
		content=b'{"id":"evt-1"}',
		headers={"content-type": "application/json"},
	)

	mock_post = AsyncMock(return_value=mocked_upstream)
	mock_client_cm = MagicMock()
	mock_client_cm.__aenter__ = AsyncMock(return_value=MagicMock(post=mock_post))
	mock_client_cm.__aexit__ = AsyncMock(return_value=None)

	with patch("app.api.routes.telemetry.httpx.AsyncClient", return_value=mock_client_cm):
		res = await client.post(
			"/api/r",
			content=envelope,
			headers={"Content-Type": "application/x-sentry-envelope"},
		)

	assert res.status_code == 200
	assert res.json() == {"id": "evt-1"}
	mock_post.assert_awaited_once()
	called_url = mock_post.call_args.args[0]
	called_kwargs = mock_post.call_args.kwargs
	assert (
		called_url
		== f"http://glitchtip:8000/api/2/envelope/?sentry_key={public_key}&sentry_version=7"
	)
	assert called_kwargs["content"] == envelope
	assert called_kwargs["headers"]["Host"] == "glitchtip.home.svdv.fr"


async def test_telemetry_tunnel_rejects_ssrf_and_invalid_envelopes(
	client: AsyncClient,
) -> None:
	"""Vérifie le blocage anti-SSRF, clés non hex, enveloppes malformées et limite de taille."""
	public_key = "50f7ce4b7c9946a7b5014f48c5b92b62"

	# Hôte externe non autorisé -> 400 (anti-SSRF)
	ssrf_res = await client.post(
		"/api/r",
		content=_build_envelope(f"https://{public_key}@evil.attacker.invalid/2"),
	)
	assert ssrf_res.status_code == 400

	# Hôte metadata interne cloud non autorisé -> 400
	meta_res = await client.post(
		"/api/r",
		content=_build_envelope(f"http://{public_key}@169.254.169.254/2"),
	)
	assert meta_res.status_code == 400

	# Clé publique non hexadécimale -> 400
	bad_key_res = await client.post(
		"/api/r",
		content=_build_envelope("https://not-a-hex-key!!@localhost/2"),
	)
	assert bad_key_res.status_code == 400

	# Project ID non numérique / chemin traversant -> 400
	bad_proj_res = await client.post(
		"/api/r",
		content=_build_envelope(f"https://{public_key}@localhost/admin/2"),
	)
	assert bad_proj_res.status_code == 400

	# Enveloppe malformée (non JSON) -> 400
	malformed_res = await client.post("/api/r", content=b"not-json\n{}")
	assert malformed_res.status_code == 400

	# Enveloppe sans champ DSN -> 400
	missing_dsn_res = await client.post("/api/r", content=b'{"event_id":"1"}\n{}')
	assert missing_dsn_res.status_code == 400

	# Corps trop volumineux (> 262144 octets) -> 413
	oversized = b"x" * (MAX_ENVELOPE_BYTES + 1)
	too_big_res = await client.post("/api/r", content=oversized)
	assert too_big_res.status_code == 413


async def test_telemetry_tunnel_returns_502_when_upstream_unreachable(
	client: AsyncClient,
) -> None:
	"""Vérifie le renvoi HTTP 502 propre lorsque GlitchTip interne est injoignable."""
	public_key = "50f7ce4b7c9946a7b5014f48c5b92b62"
	envelope = _build_envelope(f"https://{public_key}@localhost/2")

	mock_post = AsyncMock(side_effect=httpx.ConnectError("Connection refused"))
	mock_client_cm = MagicMock()
	mock_client_cm.__aenter__ = AsyncMock(return_value=MagicMock(post=mock_post))
	mock_client_cm.__aexit__ = AsyncMock(return_value=None)

	with patch("app.api.routes.telemetry.httpx.AsyncClient", return_value=mock_client_cm):
		res = await client.post("/api/r", content=envelope)

	assert res.status_code == 502


async def test_sqli_non_regression_on_auth_and_dossier_filters(
	client: AsyncClient,
	as_user: Callable[[User | None], None],
	role_users: dict[str, User],
) -> None:
	"""Vérifie la résistance aux injections SQL (Pydantic + requêtes paramétrées Tortoise)."""
	# 1. Payloads SQLi sur /api/auth/login : rejetés par EmailStr (422) ou Argon2id (401)
	sqli_logins = [
		"' OR '1'='1' --",
		"admin@delphes.fr' OR 1=1--",
		"admin@delphes.fr'; DROP TABLE users; --",
		"' UNION SELECT 1,2,3 --@delphes.fr",
	]
	for payload_email in sqli_logins:
		res = await client.post(
			"/api/auth/login",
			json={"email": payload_email, "password": "' OR '1'='1"},
		)
		assert res.status_code in (401, 422)
		assert "access_token" not in res.json() or res.json().get("access_token") is None

	# 2. Payloads SQLi sur /api/dossiers?search=... : échappement paramétré ORM, zéro fuite RBAC
	campaign = await Campaign.create(
		name="SQLi Guard Campaign",
		closes_at=date.today() + timedelta(days=30),
		status=CampaignStatus.OPEN,
		total_budget=100000,
	)
	await CampaignPhase.create(
		campaign=campaign,
		type=PhaseType.OPENING,
		name="Opening phase",
		status=PhaseStatus.ACTIVE,
	)
	await Dossier.create(
		campaign=campaign,
		author=role_users["employee_other"],
		title="Confidential Board Initiative",
		description="Dossier hors périmètre employé.",
		objectives=["Protect data"],
		budget=10000,
		status=DossierStatus.PENDING,
	)

	as_user(role_users["employee_team"])
	sqli_searches = [
		"' OR 1=1 --",
		"%' OR '1'='1",
		"test'; DROP TABLE dossiers; --",
		"' UNION SELECT id FROM users --",
	]
	for q in sqli_searches:
		search_res = await client.get("/api/dossiers", params={"search": q})
		assert search_res.status_code == 200
		assert search_res.json() == []

	# Vérifie que la table dossiers n'a pas été altérée
	assert await Dossier.all().count() == 1
	assert await User.all().count() >= 5


async def test_telemetry_tunnel_handles_client_disconnect(client: AsyncClient) -> None:
	"""Vérifie qu'une déconnexion client en plein envoi renvoie 204 sans erreur."""
	from starlette.requests import ClientDisconnect

	with patch("starlette.requests.Request.body", side_effect=ClientDisconnect()):
		res = await client.post("/api/r", content=b"{}")

	assert res.status_code == 204


def test_settings_repr_masks_secrets() -> None:
	"""Vérifie que repr(Settings) n'expose jamais les secrets cryptographiques ou DB."""
	from app.core.config import Settings

	settings = Settings(
		database_url="postgres://delphes:SuperSecretDbPass@db:5432/delphes",
		password_pepper_key="aa" * 32,
		totp_encryption_key="bb" * 32,
		cwt_signing_key="cc" * 32,
		glitchtip_dsn="https://deadbeef@glitchtip.example.com/1",
	)
	rendered = repr(settings)
	assert "SuperSecretDbPass" not in rendered
	assert "aa" * 32 not in rendered
	assert "bb" * 32 not in rendered
	assert "cc" * 32 not in rendered
	assert "deadbeef" not in rendered
