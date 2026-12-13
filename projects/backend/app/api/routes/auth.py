from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUser
from app.schemas.auth import (
	LoginRequest,
	LoginResponse,
	LogoutResponse,
	TotpEnableRequest,
	TotpSetupResponse,
	TotpVerifyRequest,
)
from app.schemas.user import UserRead

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=LoginResponse)
async def login(payload: LoginRequest) -> LoginResponse:
	"""Point de branchement binôme : vérification email/mot de passe et étape TOTP."""
	raise HTTPException(
		status_code=status.HTTP_501_NOT_IMPLEMENTED,
		detail="TODO binôme : implémenter POST /api/auth/login",
	)


@router.post("/totp/verify", response_model=LoginResponse)
async def verify_totp(payload: TotpVerifyRequest) -> LoginResponse:
	"""Point de branchement binôme : validation du code TOTP 6 chiffres côté serveur."""
	raise HTTPException(
		status_code=status.HTTP_501_NOT_IMPLEMENTED,
		detail="TODO binôme : implémenter POST /api/auth/totp/verify",
	)


@router.post("/totp/setup", response_model=TotpSetupResponse)
async def setup_totp(current_user: CurrentUser) -> TotpSetupResponse:
	"""Point de branchement binôme : génération du secret TOTP et de l'URI otpauth."""
	raise HTTPException(
		status_code=status.HTTP_501_NOT_IMPLEMENTED,
		detail="TODO binôme : implémenter POST /api/auth/totp/setup",
	)


@router.post("/totp/enable", response_model=UserRead)
async def enable_totp(
	payload: TotpEnableRequest,
	current_user: CurrentUser,
) -> UserRead:
	"""Point de branchement binôme : activation de la 2FA après vérification d'un premier code."""
	raise HTTPException(
		status_code=status.HTTP_501_NOT_IMPLEMENTED,
		detail="TODO binôme : implémenter POST /api/auth/totp/enable",
	)


@router.get("/me", response_model=UserRead)
async def read_current_user(current_user: CurrentUser) -> UserRead:
	"""Retourne le profil de l'utilisateur authentifié."""
	return UserRead.model_validate(current_user)


@router.post("/logout", response_model=LogoutResponse)
async def logout() -> LogoutResponse:
	"""Point de branchement binôme : révocation de session ou suppression cookie."""
	return LogoutResponse(success=True)
