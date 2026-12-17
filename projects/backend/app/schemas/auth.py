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


class TotpDisableRequest(BaseModel):
	"""Confirmation par mot de passe courant pour désactiver la 2FA TOTP."""

	password: str = Field(min_length=1)


class TotpDisableResponse(BaseModel):
	"""Confirmation de désactivation de la 2FA TOTP."""

	totp_enabled: bool = False


class LogoutResponse(BaseModel):
	"""Confirmation de déconnexion."""

	success: bool = True


class ForgotPasswordRequest(BaseModel):
	"""Demande de lien de réinitialisation de mot de passe par email."""

	email: EmailStr


class ResetPasswordRequest(BaseModel):
	"""Application d'un nouveau mot de passe via un jeton temporaire."""

	token: str = Field(min_length=10)
	new_password: str = Field(min_length=6)


class MessageResponse(BaseModel):
	"""Réponse textuelle générique."""

	message: str
