from pydantic import BaseModel, EmailStr, Field

from app.schemas.user import UserRead


class LoginRequest(BaseModel):
	"""Identifiants envoyés par LoginView.vue."""

	email: EmailStr
	password: str = Field(min_length=6)


class LoginResponse(BaseModel):
	"""Réponse de /api/auth/login : jeton direct ou étape TOTP requise."""

	requires_totp: bool
	challenge_token: str | None = None
	access_token: str | None = None
	token_type: str | None = None
	user: UserRead | None = None


class TotpVerifyRequest(BaseModel):
	"""Validation du code TOTP à 6 chiffres suite au challenge_token."""

	challenge_token: str
	code: str = Field(pattern=r"^\d{6}$")


class TotpSetupResponse(BaseModel):
	"""Secret et URI otpauth générés côté serveur pour l'enrôlement 2FA."""

	secret: str
	otpauth_uri: str


class TotpEnableRequest(BaseModel):
	"""Code de confirmation à 6 chiffres pour activer définitivement la 2FA."""

	code: str = Field(pattern=r"^\d{6}$")


class LogoutResponse(BaseModel):
	"""Confirmation de déconnexion."""

	success: bool = True
