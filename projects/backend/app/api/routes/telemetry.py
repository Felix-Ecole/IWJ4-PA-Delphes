"""Tunnel Sentry/GlitchTip interne protégé contre les SSRF (/api/r)."""

import json
import re
from typing import Annotated
from urllib.parse import urlparse

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from starlette.requests import ClientDisconnect

from app.core.config import Settings, get_settings

router = APIRouter(tags=["Telemetry"])

MAX_ENVELOPE_BYTES = 262_144
_HEX_KEY_RE = re.compile(r"^[0-9a-fA-F]{16,64}$")
_PROJECT_ID_RE = re.compile(r"^\d{1,12}$")

AppSettings = Annotated[Settings, Depends(get_settings)]


def _extract_hostname(raw: str) -> str | None:
	"""Extrait le nom d'hôte en minuscules depuis une URL ou un nom de domaine."""
	cleaned = raw.strip()
	if not cleaned:
		return None
	candidate = cleaned if "://" in cleaned else f"https://{cleaned}"
	parsed = urlparse(candidate)
	return parsed.hostname.lower() if parsed.hostname else None


def _allowed_dsn_hosts(settings: Settings) -> set[str]:
	"""Construit la liste blanche des hôtes DSN autorisés (protection anti-SSRF)."""
	hosts: set[str] = {"localhost", "127.0.0.1"}
	for origin in settings.cors_origins:
		host = _extract_hostname(origin)
		if host:
			hosts.add(host)
	for extra in (settings.app_public_url, settings.glitchtip_dsn, settings.glitchtip_domain):
		host = _extract_hostname(extra)
		if host:
			hosts.add(host)
	return hosts


def _parse_and_validate_dsn(dsn: str, allowed_hosts: set[str]) -> tuple[str, str]:
	"""Valide strictement le DSN et retourne (project_id, public_key)."""
	parsed = urlparse(dsn.strip())
	if parsed.scheme not in {"http", "https"}:
		raise ValueError("Unsupported DSN scheme")

	host = parsed.hostname.lower() if parsed.hostname else ""
	if not host or host not in allowed_hosts:
		raise ValueError("Disallowed DSN host")

	public_key = parsed.username or ""
	if not _HEX_KEY_RE.fullmatch(public_key):
		raise ValueError("Invalid DSN public key")

	segments = [seg for seg in parsed.path.split("/") if seg]
	if len(segments) == 1:
		project_id = segments[0]
	elif len(segments) == 2 and segments[0] == "_e":
		project_id = segments[1]
	else:
		raise ValueError("Invalid DSN path")

	if not _PROJECT_ID_RE.fullmatch(project_id):
		raise ValueError("Invalid DSN project_id")

	return project_id, public_key


def _resolve_upstream_host_header(settings: Settings) -> str | None:
	"""Détermine l'en-tête Host attendu par Django ALLOWED_HOSTS sur GlitchTip."""
	for candidate in (settings.glitchtip_domain, settings.glitchtip_dsn):
		host = _extract_hostname(candidate)
		if host:
			return host
	return None


@router.post("/r")
async def relay_telemetry_envelope(
	request: Request,
	settings: AppSettings,
) -> Response:
	"""Relaye une enveloppe Sentry/GlitchTip vers l'instance interne sans auth."""
	content_length_raw = request.headers.get("content-length")
	if content_length_raw is not None:
		try:
			if int(content_length_raw) > MAX_ENVELOPE_BYTES:
				raise HTTPException(
					status_code=status.HTTP_413_CONTENT_TOO_LARGE,
					detail="Telemetry payload exceeds maximum allowed size",
				)
		except ValueError as exc:
			raise HTTPException(
				status_code=status.HTTP_400_BAD_REQUEST,
				detail="Invalid Content-Length header",
			) from exc

	try:
		body = await request.body()
	except ClientDisconnect:
		# Le client a fermé l'onglet ou annulé l'envoi : normal sur un tunnel de télémétrie
		return Response(status_code=status.HTTP_204_NO_CONTENT)
	if not body:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Empty telemetry envelope",
		)
	if len(body) > MAX_ENVELOPE_BYTES:
		raise HTTPException(
			status_code=status.HTTP_413_CONTENT_TOO_LARGE,
			detail="Telemetry payload exceeds maximum allowed size",
		)

	first_line = body.split(b"\n", 1)[0]
	try:
		header = json.loads(first_line.decode("utf-8"))
	except (UnicodeDecodeError, json.JSONDecodeError) as exc:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Malformed telemetry envelope header",
		) from exc

	if not isinstance(header, dict):
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Telemetry envelope header must be a JSON object",
		)

	dsn = header.get("dsn")
	if not isinstance(dsn, str) or not dsn.strip():
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Missing DSN in telemetry envelope header",
		)

	try:
		project_id, public_key = _parse_and_validate_dsn(dsn, _allowed_dsn_hosts(settings))
	except ValueError as exc:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail=str(exc),
		) from exc

	upstream_base = settings.glitchtip_internal_url.rstrip("/")
	upstream_url = (
		f"{upstream_base}/api/{project_id}/envelope/?sentry_key={public_key}&sentry_version=7"
	)

	relay_headers: dict[str, str] = {
		"Content-Type": request.headers.get("content-type", "application/x-sentry-envelope"),
	}
	upstream_host = _resolve_upstream_host_header(settings)
	if upstream_host:
		relay_headers["Host"] = upstream_host

	try:
		async with httpx.AsyncClient(timeout=5.0) as client:
			upstream_res = await client.post(
				upstream_url,
				content=body,
				headers=relay_headers,
			)
	except httpx.HTTPError as exc:
		raise HTTPException(
			status_code=status.HTTP_502_BAD_GATEWAY,
			detail="Telemetry upstream unreachable",
		) from exc

	return Response(
		content=upstream_res.content,
		status_code=upstream_res.status_code,
		media_type=upstream_res.headers.get("content-type"),
	)
