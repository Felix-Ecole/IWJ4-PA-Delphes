import time
from pathlib import Path

import pytest
from httpx import AsyncClient

from app.core.config import Settings
from app.core.security import (
	_totp_at,
	create_access_token,
	decode_access_token,
	decrypt_totp_secret,
	encrypt_totp_secret,
	hash_password,
	verify_password,
)
from app.models.enums import UserRole
from app.models.user import User


async def test_login_cwt_and_me_without_overrides(
	client: AsyncClient, role_users: dict[str, User]
) -> None:
	bad_res = await client.post(
		"/api/auth/login",
		json={"email": "admin@delphes.fr", "password": "wrong-password"},
	)
	assert bad_res.status_code == 401

	ok_res = await client.post(
		"/api/auth/login",
		json={"email": "admin@delphes.fr", "password": "secret123"},
	)
	assert ok_res.status_code == 200
	data = ok_res.json()
	assert data["requires_totp"] is False
	token = data["access_token"]
	assert token
	# Un CWT encodé en base64url ne contient pas de points contrairement à un JWT
	assert "." not in token

	me_res = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
	assert me_res.status_code == 200
	assert me_res.json()["email"] == "admin@delphes.fr"
	assert me_res.json()["role"] == UserRole.SUPER_ADMIN.value

	unauth_res = await client.get("/api/auth/me")
	assert unauth_res.status_code == 401


async def test_totp_enrollment_encrypted_at_rest_and_2fa_login_flow(
	client: AsyncClient, role_users: dict[str, User]
) -> None:
	login_res = await client.post(
		"/api/auth/login",
		json={"email": "manager@delphes.fr", "password": "secret123"},
	)
	assert login_res.status_code == 200
	token = login_res.json()["access_token"]
	headers = {"Authorization": f"Bearer {token}"}

	setup_res = await client.post("/api/auth/totp/setup", headers=headers)
	assert setup_res.status_code == 200
	secret = setup_res.json()["secret"]
	assert "otpauth://totp/Delphes" in setup_res.json()["otpauth_uri"]

	# Vérifie que le secret TOTP est chiffré en AEGIS-256 en BDD (jamais stocké en clair)
	refreshed_manager = await User.get(email="manager@delphes.fr")
	assert refreshed_manager.totp_secret is not None
	assert refreshed_manager.totp_secret.startswith("aegis256$")
	assert secret not in refreshed_manager.totp_secret
	assert decrypt_totp_secret(refreshed_manager.totp_secret, refreshed_manager.id) == secret

	bad_enable = await client.post(
		"/api/auth/totp/enable",
		json={"code": "000000"},
		headers=headers,
	)
	assert bad_enable.status_code == 400

	valid_code = _totp_at(secret, int(time.time()) // 30)
	enable_res = await client.post(
		"/api/auth/totp/enable",
		json={"code": valid_code},
		headers=headers,
	)
	assert enable_res.status_code == 200
	assert enable_res.json()["totp_enabled"] is True

	step1 = await client.post(
		"/api/auth/login",
		json={"email": "manager@delphes.fr", "password": "secret123"},
	)
	assert step1.status_code == 200
	assert step1.json()["requires_totp"] is True
	challenge = step1.json()["challenge_token"]
	assert challenge

	# Un challenge_token ne doit jamais accéder aux routes protégées
	rejected_scope = await client.get(
		"/api/auth/me",
		headers={"Authorization": f"Bearer {challenge}"},
	)
	assert rejected_scope.status_code == 401

	bad_verify = await client.post(
		"/api/auth/totp/verify",
		json={"challenge_token": challenge, "code": "000000"},
	)
	assert bad_verify.status_code == 401

	step2 = await client.post(
		"/api/auth/totp/verify",
		json={"challenge_token": challenge, "code": valid_code},
	)
	assert step2.status_code == 200
	assert step2.json()["access_token"]
	assert step2.json()["user"]["role"] == UserRole.MANAGER.value

	# Désactivation 2FA : mot de passe invalide refusé, mot de passe valide réinitialise la 2FA
	unauth_disable = await client.post("/api/auth/totp/disable", json={"password": "secret123"})
	assert unauth_disable.status_code == 401

	bad_disable = await client.post(
		"/api/auth/totp/disable",
		json={"password": "wrong-password"},
		headers=headers,
	)
	assert bad_disable.status_code == 400

	ok_disable = await client.post(
		"/api/auth/totp/disable",
		json={"password": "secret123"},
		headers=headers,
	)
	assert ok_disable.status_code == 200
	assert ok_disable.json() == {"totp_enabled": False}

	after_disable = await User.get(email="manager@delphes.fr")
	assert after_disable.totp_enabled is False
	assert after_disable.totp_secret is None

	login_after = await client.post(
		"/api/auth/login",
		json={"email": "manager@delphes.fr", "password": "secret123"},
	)
	assert login_after.status_code == 200
	assert login_after.json()["requires_totp"] is False


async def test_inactive_user_and_expired_cwt_rejected(
	client: AsyncClient, role_users: dict[str, User]
) -> None:
	inactive = await User.create(
		email="disabled@delphes.fr",
		name="Disabled User",
		initials="DU",
		password_hash=hash_password("secret123"),
		role=UserRole.EMPLOYEE,
		is_active=False,
	)
	res = await client.post(
		"/api/auth/login",
		json={"email": inactive.email, "password": "secret123"},
	)
	assert res.status_code == 401

	expired = create_access_token(subject=str(role_users["admin"].id), expires_minutes=-1)
	me_res = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {expired}"})
	assert me_res.status_code == 401


def test_argon2id_pepper_and_aegis256_aad_integrity() -> None:
	digest = hash_password("MyStrongP@ssword!")
	assert digest.startswith("$argon2id$v=19$m=19456,t=2,p=1$")
	assert verify_password("MyStrongP@ssword!", digest) is True
	assert verify_password("MyStrongP@ssword!", digest, pepper=b"\x99" * 32) is False

	encrypted = encrypt_totp_secret("JBSWY3DPEHPK3PXP", user_id=42)
	assert encrypted.startswith("aegis256$")
	assert decrypt_totp_secret(encrypted, user_id=42) == "JBSWY3DPEHPK3PXP"
	# L'AAD lie le secret chiffré à son user_id : un autre user_id doit échouer
	with pytest.raises(ValueError):
		decrypt_totp_secret(encrypted, user_id=43)

	token = create_access_token(subject="42", scope="access", expires_minutes=10)
	decoded = decode_access_token(token)
	assert decoded["sub"] == "42"
	assert decoded["scope"] == "access"
	with pytest.raises(ValueError):
		decode_access_token(token, key=b"\x88" * 32)


def test_decode_access_token_rejects_unexpected_or_string_claim_keys() -> None:
	from unittest.mock import patch

	import cwt as cwt_lib

	from app.core.token import _b64url_encode, _signing_key

	now = int(time.time())
	raw_extra_key = cwt_lib.encode(
		{2: "42", 4: now + 600, 6: now, 9: "access", 99: "injected"},
		_signing_key(),
	)
	with pytest.raises(ValueError, match="Unexpected CWT claim key"):
		decode_access_token(_b64url_encode(raw_extra_key))

	with (
		patch(
			"app.core.token.cwt.decode",
			return_value={2: "42", 4: now + 600, 6: now, "scope": "access"},
		),
		pytest.raises(ValueError, match="Unexpected CWT claim key"),
	):
		decode_access_token("ZmFrZQ")


def test_settings_loads_32_byte_docker_secrets_and_rejects_short_keys(tmp_path: Path) -> None:
	db_secret = tmp_path / "db_password"
	pepper_secret = tmp_path / "password_pepper_key"
	totp_secret = tmp_path / "totp_encryption_key"
	cwt_secret = tmp_path / "cwt_signing_key"

	db_secret.write_text("super-db-pass\n", encoding="utf-8")
	pepper_secret.write_text("aa" * 32 + "\n", encoding="utf-8")
	totp_secret.write_text("bb" * 32 + "\n", encoding="utf-8")
	cwt_secret.write_text("cc" * 32 + "\n", encoding="utf-8")

	settings = Settings(
		db_password_file=str(db_secret),
		password_pepper_key_file=str(pepper_secret),
		totp_encryption_key_file=str(totp_secret),
		cwt_signing_key_file=str(cwt_secret),
	)
	assert settings.password_pepper_bytes == bytes.fromhex("aa" * 32)
	assert settings.totp_encryption_bytes == bytes.fromhex("bb" * 32)
	assert settings.cwt_signing_bytes == bytes.fromhex("cc" * 32)
	assert "super-db-pass@postgres:5432/delphes" in settings.database_url

	with pytest.raises(ValueError, match="32 bytes"):
		Settings(cwt_signing_key="too-short")
