import asyncio

from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUser
from app.core.security import (
	build_otpauth_uri,
	create_access_token,
	decode_access_token,
	decrypt_totp_secret,
	encrypt_totp_secret,
	generate_totp_secret,
	hash_password,
	verify_password,
	verify_totp_code,
)
from app.models.user import User
from app.schemas.auth import (
	ForgotPasswordRequest,
	LoginRequest,
	LoginResponse,
	LogoutResponse,
	MessageResponse,
	ResetPasswordRequest,
	TotpDisableRequest,
	TotpDisableResponse,
	TotpEnableRequest,
	TotpSetupResponse,
	TotpVerifyRequest,
)
from app.schemas.user import UserRead
from app.services.mailer import send_password_reset_email

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=LoginResponse)
async def login(payload: LoginRequest) -> LoginResponse:
	"""Authentifie par email/mot de passe et émet un jeton d'accès ou un challenge TOTP."""
	user = await User.get_or_none(email=payload.email)
	if (
		user is None
		or not user.is_active
		or not verify_password(payload.password, user.password_hash)
	):
		raise HTTPException(
			status_code=status.HTTP_401_UNAUTHORIZED,
			detail="Invalid credentials",
		)

	if user.totp_enabled and user.totp_secret:
		challenge = create_access_token(
			subject=str(user.id),
			scope="totp_challenge",
			expires_minutes=5,
		)
		return LoginResponse(requires_totp=True, challenge_token=challenge)

	access_token = create_access_token(subject=str(user.id), scope="access")
	return LoginResponse(
		requires_totp=False,
		access_token=access_token,
		token_type="bearer",
		user=UserRead.model_validate(user),
	)


@router.post("/totp/verify", response_model=LoginResponse)
async def verify_totp(payload: TotpVerifyRequest) -> LoginResponse:
	"""Valide le code TOTP 6 chiffres à partir du challenge_token temporaire."""
	try:
		claims = decode_access_token(payload.challenge_token)
	except ValueError as exc:
		raise HTTPException(
			status_code=status.HTTP_401_UNAUTHORIZED,
			detail="Invalid or expired challenge token",
		) from exc

	if claims.get("scope") != "totp_challenge":
		raise HTTPException(
			status_code=status.HTTP_401_UNAUTHORIZED,
			detail="Invalid challenge scope",
		)

	try:
		user_id = int(str(claims.get("sub")))
	except (TypeError, ValueError) as exc:
		raise HTTPException(
			status_code=status.HTTP_401_UNAUTHORIZED,
			detail="Invalid challenge subject",
		) from exc

	user = await User.get_or_none(id=user_id)
	if user is None or not user.is_active or not user.totp_enabled or not user.totp_secret:
		raise HTTPException(
			status_code=status.HTTP_401_UNAUTHORIZED,
			detail="2FA not configured for this user",
		)

	try:
		plain_totp_secret = decrypt_totp_secret(user.totp_secret, user.id)
	except ValueError as exc:
		raise HTTPException(
			status_code=status.HTTP_401_UNAUTHORIZED,
			detail="Invalid 2FA configuration",
		) from exc

	if not verify_totp_code(plain_totp_secret, payload.code):
		raise HTTPException(
			status_code=status.HTTP_401_UNAUTHORIZED,
			detail="Invalid TOTP code",
		)

	access_token = create_access_token(subject=str(user.id), scope="access")
	return LoginResponse(
		requires_totp=False,
		access_token=access_token,
		token_type="bearer",
		user=UserRead.model_validate(user),
	)


@router.post("/totp/setup", response_model=TotpSetupResponse)
async def setup_totp(current_user: CurrentUser) -> TotpSetupResponse:
	"""Génère un secret TOTP Base32 et son URI otpauth pour l'enrôlement 2FA."""
	secret = generate_totp_secret()
	current_user.totp_secret = encrypt_totp_secret(secret, current_user.id)
	await current_user.save()
	return TotpSetupResponse(
		secret=secret,
		otpauth_uri=build_otpauth_uri(current_user.email, secret),
	)


@router.post("/totp/enable", response_model=UserRead)
async def enable_totp(
	payload: TotpEnableRequest,
	current_user: CurrentUser,
) -> UserRead:
	"""Active définitivement la 2FA après vérification d'un premier code valide."""
	if not current_user.totp_secret:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="TOTP setup must be initialized first",
		)

	try:
		plain_totp_secret = decrypt_totp_secret(current_user.totp_secret, current_user.id)
	except ValueError as exc:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Corrupted TOTP setup secret",
		) from exc

	if not verify_totp_code(plain_totp_secret, payload.code):
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Invalid TOTP confirmation code",
		)

	current_user.totp_enabled = True
	await current_user.save()
	return UserRead.model_validate(current_user)


@router.post("/totp/disable", response_model=TotpDisableResponse)
async def disable_totp(
	payload: TotpDisableRequest,
	current_user: CurrentUser,
) -> TotpDisableResponse:
	"""Désactive la 2FA TOTP après vérification du mot de passe courant."""
	if not verify_password(payload.password, current_user.password_hash):
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Invalid password",
		)

	current_user.totp_secret = None
	current_user.totp_enabled = False
	await current_user.save()
	return TotpDisableResponse(totp_enabled=False)


@router.get("/me", response_model=UserRead)
async def read_current_user(current_user: CurrentUser) -> UserRead:
	"""Retourne le profil de l'utilisateur authentifié."""
	return UserRead.model_validate(current_user)


@router.post("/logout", response_model=LogoutResponse)
async def logout() -> LogoutResponse:
	"""Confirme la déconnexion côté client (CWT stateless)."""
	return LogoutResponse(success=True)


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(payload: ForgotPasswordRequest) -> MessageResponse:
	"""Génère un jeton de réinitialisation (15 min) et l'envoie via SMTP/Mailpit."""
	user = await User.get_or_none(email=payload.email)
	if user is not None and user.is_active:
		reset_token = create_access_token(
			subject=str(user.id),
			scope="password_reset",
			expires_minutes=15,
		)
		await asyncio.to_thread(send_password_reset_email, user.email, user.name, reset_token)
	return MessageResponse(
		message=(
			"Si un compte actif correspond à cet email, un lien de réinitialisation a été envoyé."
		)
	)


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(payload: ResetPasswordRequest) -> MessageResponse:
	"""Réinitialise le mot de passe après validation du jeton temporaire."""
	try:
		claims = decode_access_token(payload.token)
	except ValueError as exc:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Invalid or expired reset token",
		) from exc

	if claims.get("scope") != "password_reset":
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Invalid reset token scope",
		)

	try:
		user_id = int(str(claims.get("sub")))
	except (TypeError, ValueError) as exc:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Invalid reset token subject",
		) from exc

	user = await User.get_or_none(id=user_id)
	if user is None or not user.is_active:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="User inactive or not found",
		)

	user.password_hash = hash_password(payload.new_password)
	await user.save()
	return MessageResponse(message="Mot de passe réinitialisé avec succès.")
