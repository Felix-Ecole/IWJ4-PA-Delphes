"""Wrapper CWT (CBOR Web Token, RFC 8392) signé par COSE_Mac0 HS256."""

import base64
import time
from typing import Any

import cwt
from cwt import Claims, COSEKey
from cwt.cose_key_interface import COSEKeyInterface

from app.core.config import get_settings

_KEY_ID = "delphes-v1"
# Clés numériques CWT autorisées (RFC 8392 / RFC 9200) : 2=sub, 4=exp, 5=nbf, 6=iat, 9=scope
_ALLOWED_CLAIM_KEYS = frozenset({2, 4, 5, 6, 9})


def _b64url_encode(data: bytes) -> str:
	return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(segment: str) -> bytes:
	padding = "=" * (-len(segment) % 4)
	return base64.urlsafe_b64decode(segment + padding)


def _signing_key(key: bytes | None = None) -> COSEKeyInterface:
	resolved = key if key is not None else get_settings().cwt_signing_bytes
	return COSEKey.from_symmetric_key(resolved, alg="HS256", kid=_KEY_ID)


def create_access_token(
	subject: str,
	scope: str = "access",
	expires_minutes: int | None = None,
	key: bytes | None = None,
) -> str:
	"""Génère un CBOR Web Token (CWT) signé HS256 et encodé en base64url."""
	settings = get_settings()
	ttl_minutes = expires_minutes if expires_minutes is not None else settings.token_expire_minutes
	now = int(time.time())
	# Clés numériques CWT standards (RFC 8392 / RFC 9200) : 2=sub, 4=exp, 6=iat, 9=scope
	claims: dict[int, object] = {
		2: subject,
		4: now + ttl_minutes * 60,
		6: now,
		9: scope,
	}
	raw_cwt = cwt.encode(claims, _signing_key(key))
	return _b64url_encode(raw_cwt)


def decode_access_token(token: str, key: bytes | None = None) -> dict[str, object]:
	"""Décode, vérifie la signature HS256 et l'expiration d'un CWT."""
	if not token:
		raise ValueError("Empty token")
	try:
		raw_cwt = _b64url_decode(token)
		decoded = cwt.decode(raw_cwt, _signing_key(key))
	except Exception as exc:
		raise ValueError("Invalid or expired CWT token") from exc

	if not isinstance(decoded, dict):
		raise ValueError("Invalid CWT claims structure")

	int_claims: dict[int, Any] = {}
	for claim_key, claim_val in decoded.items():
		if not isinstance(claim_key, int) or claim_key not in _ALLOWED_CLAIM_KEYS:
			raise ValueError("Unexpected CWT claim key")
		int_claims[claim_key] = claim_val

	claims_obj = Claims.new(int_claims)
	exp = claims_obj.exp
	if not isinstance(exp, int) or exp <= int(time.time()):
		raise ValueError("Token expired")

	scope_val = int_claims.get(9)
	return {
		"sub": claims_obj.sub,
		"scope": scope_val,
		"iat": claims_obj.iat,
		"exp": exp,
	}
