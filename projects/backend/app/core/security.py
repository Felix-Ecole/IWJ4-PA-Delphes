"""Façade de sécurité réexportant les wrappers Argon2id, AEGIS-256, CWT et TOTP."""

from app.core.cipher import (
	decrypt_secret,
	decrypt_totp_secret,
	encrypt_secret,
	encrypt_totp_secret,
)
from app.core.password import hash_password, verify_password
from app.core.token import create_access_token, decode_access_token
from app.core.totp import _totp_at, build_otpauth_uri, generate_totp_secret, verify_totp_code

__all__ = [
	"_totp_at",
	"build_otpauth_uri",
	"create_access_token",
	"decode_access_token",
	"decrypt_secret",
	"decrypt_totp_secret",
	"encrypt_secret",
	"encrypt_totp_secret",
	"generate_totp_secret",
	"hash_password",
	"verify_password",
	"verify_totp_code",
]
