from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.models.enums import UserRole
from app.models.user import User

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
	credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> User:
	"""Dépendance d'authentification Bearer (TODO binôme : décodage JWT + chargement User)."""
	if credentials is None:
		raise HTTPException(
			status_code=status.HTTP_401_UNAUTHORIZED,
			detail="Authentication required",
		)
	raise HTTPException(
		status_code=status.HTTP_501_NOT_IMPLEMENTED,
		detail="TODO binôme : valider le JWT via security.decode_access_token et charger User.",
	)


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_roles(*allowed_roles: UserRole) -> Callable[..., User]:
	"""Fabrique une dépendance FastAPI vérifiant le rôle RBAC de l'utilisateur."""

	async def _role_guard(current_user: CurrentUser) -> User:
		if current_user.role not in allowed_roles:
			raise HTTPException(
				status_code=status.HTTP_403_FORBIDDEN,
				detail="Insufficient permissions",
			)
		return current_user

	return _role_guard
