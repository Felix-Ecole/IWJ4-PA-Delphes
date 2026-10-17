from collections.abc import AsyncIterator, Callable
from pathlib import Path

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from tortoise import Tortoise

from app.api.deps import get_current_user
from app.core.config import Settings, get_settings
from app.core.security import hash_password
from app.main import create_app
from app.models.enums import UserRole
from app.models.user import User
from app.services.dossiers import compute_initials


@pytest.fixture
async def app_instance(tmp_path: Path) -> AsyncIterator[FastAPI]:
	"""Fournit une instance FastAPI avec SQLite mémoire et dossier d'upload temporaire."""
	application = create_app(database_url="sqlite://:memory:", generate_schemas=True)
	test_settings = Settings(
		database_url="sqlite://:memory:",
		generate_schemas=True,
		upload_dir=str(tmp_path / "uploads"),
		max_upload_bytes=10 * 1024 * 1024,
	)
	application.dependency_overrides[get_settings] = lambda: test_settings

	async with application.router.lifespan_context(application):
		yield application

	application.dependency_overrides.clear()
	await Tortoise.close_connections()


@pytest.fixture
async def client(app_instance: FastAPI) -> AsyncIterator[AsyncClient]:
	"""Client HTTPX asynchrone sans utilisateur authentifié."""
	async with AsyncClient(
		transport=ASGITransport(app=app_instance),
		base_url="http://test",
	) as ac:
		yield ac


@pytest.fixture
def as_user(app_instance: FastAPI) -> Callable[[User | None], None]:
	"""Permet de basculer l'utilisateur courant via dependency_overrides pour tester le RBAC."""

	def _set_user(user: User | None) -> None:
		if user is None:
			app_instance.dependency_overrides.pop(get_current_user, None)
		else:
			app_instance.dependency_overrides[get_current_user] = lambda: user

	return _set_user


@pytest.fixture
async def role_users(app_instance: FastAPI) -> dict[str, User]:
	"""Crée un jeu minimal des 4 rôles (dont un Manager lié à un Employee)."""
	admin = await User.create(
		email="admin@delphes.fr",
		name="Admin User",
		initials=compute_initials("Admin User"),
		password_hash=hash_password("secret123"),
		role=UserRole.SUPER_ADMIN,
		department="Administration",
	)
	commission = await User.create(
		email="commission@delphes.fr",
		name="Commission User",
		initials=compute_initials("Commission User"),
		password_hash=hash_password("secret123"),
		role=UserRole.COMMISSION_MEMBER,
		department="Commission",
	)
	manager = await User.create(
		email="manager@delphes.fr",
		name="Manager User",
		initials=compute_initials("Manager User"),
		password_hash=hash_password("secret123"),
		role=UserRole.MANAGER,
		department="Technology",
	)
	employee_team = await User.create(
		email="team.emp@delphes.fr",
		name="Team Employee",
		initials=compute_initials("Team Employee"),
		password_hash=hash_password("secret123"),
		role=UserRole.EMPLOYEE,
		department="Technology",
		manager=manager,
	)
	employee_other = await User.create(
		email="other.emp@delphes.fr",
		name="Other Employee",
		initials=compute_initials("Other Employee"),
		password_hash=hash_password("secret123"),
		role=UserRole.EMPLOYEE,
		department="Marketing",
	)
	return {
		"admin": admin,
		"commission": commission,
		"manager": manager,
		"employee_team": employee_team,
		"employee_other": employee_other,
	}
