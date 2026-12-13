from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.enums import UserRole


class AuthorSummary(BaseModel):
	"""Résumé normalisé de l'auteur d'un dossier (remplace l'ancien champ hétérogène employee)."""

	model_config = ConfigDict(from_attributes=True)

	id: int
	name: str
	initials: str
	department: str


class UserRead(BaseModel):
	"""Représentation publique d'un utilisateur (sans password_hash ni totp_secret)."""

	model_config = ConfigDict(from_attributes=True)

	id: int
	email: EmailStr
	name: str
	initials: str
	role: UserRole
	department: str
	manager_id: int | None = None
	totp_enabled: bool
	is_active: bool
	created_at: datetime


class UserCreate(BaseModel):
	"""Charge utile de création d'un utilisateur par le Super Admin."""

	email: EmailStr
	name: str = Field(min_length=2, max_length=150)
	password: str = Field(min_length=6, max_length=128)
	role: UserRole = UserRole.EMPLOYEE
	department: str = Field(default="General", max_length=120)
	manager_id: int | None = None


class UserUpdate(BaseModel):
	"""Charge utile de mise à jour partielle d'un compte utilisateur."""

	name: str | None = Field(default=None, min_length=2, max_length=150)
	role: UserRole | None = None
	department: str | None = Field(default=None, max_length=120)
	manager_id: int | None = None
	is_active: bool | None = None
