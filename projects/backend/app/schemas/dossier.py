from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import DossierStatus
from app.schemas.campaign import CampaignSummary
from app.schemas.user import AuthorSummary


def _normalize_objectives(value: object) -> list[str]:
	"""Normalise objectives depuis un texte multi-lignes ou une liste vers list[str]."""
	if value is None:
		return []
	if isinstance(value, str):
		return [line.strip() for line in value.splitlines() if line.strip()]
	if isinstance(value, list):
		return [str(item).strip() for item in value if str(item).strip()]
	raise ValueError("objectives must be a list of strings or a newline-separated string")


class AttachmentRead(BaseModel):
	"""Métadonnées d'une pièce jointe associée à un dossier."""

	model_config = ConfigDict(from_attributes=True)

	id: int
	filename: str
	content_type: str
	size_bytes: int
	download_url: str


class DecisionRead(BaseModel):
	"""Décision ou commentaire commission sur un dossier."""

	model_config = ConfigDict(from_attributes=True)

	id: int
	reviewer_id: int
	reviewer_name: str
	decision: DossierStatus | None = None
	comment: str
	created_at: datetime


class DecisionCreate(BaseModel):
	"""Vote/décision finale d'un membre commission."""

	decision: Literal[DossierStatus.APPROVED, DossierStatus.REJECTED]
	comment: str = Field(default="", max_length=2000)


class CommentCreate(BaseModel):
	"""Commentaire simple sans statuer immédiatement."""

	comment: str = Field(min_length=1, max_length=2000)


class DossierCreate(BaseModel):
	"""Soumission d'un dossier (référence campaign_id, budget entier, objectives normalisés)."""

	campaign_id: int
	title: str = Field(min_length=2, max_length=200)
	description: str = Field(min_length=2)
	objectives: list[str] = Field(default_factory=list)
	budget: int = Field(gt=0)
	timeline: str | None = Field(default=None, max_length=80)

	@field_validator("objectives", mode="before")
	@classmethod
	def validate_objectives(cls, value: object) -> list[str]:
		return _normalize_objectives(value)


class DossierUpdate(BaseModel):
	"""Modification partielle d'un dossier tant qu'il est en attente."""

	title: str | None = Field(default=None, min_length=2, max_length=200)
	description: str | None = Field(default=None, min_length=2)
	objectives: list[str] | None = None
	budget: int | None = Field(default=None, gt=0)
	timeline: str | None = Field(default=None, max_length=80)

	@field_validator("objectives", mode="before")
	@classmethod
	def validate_objectives(cls, value: object) -> list[str] | None:
		if value is None:
			return None
		return _normalize_objectives(value)


class DossierListItem(BaseModel):
	"""Élément de liste normalisé (author unifié, budget entier, date ISO 8601)."""

	model_config = ConfigDict(from_attributes=True)

	id: int
	title: str
	budget: int
	timeline: str | None = None
	status: DossierStatus
	submitted_at: datetime
	campaign_id: int
	campaign_name: str
	campaign_status: str | None = None
	campaign_active_phase: str | None = None
	author: AuthorSummary


class DossierDetail(BaseModel):
	"""Fiche complète d'un dossier pour l'examen commission et l'administration."""

	model_config = ConfigDict(from_attributes=True)

	id: int
	title: str
	description: str
	objectives: list[str]
	budget: int
	timeline: str | None = None
	status: DossierStatus
	submitted_at: datetime
	campaign: CampaignSummary
	campaign_status: str | None = None
	campaign_active_phase: str | None = None
	author: AuthorSummary
	attachments: list[AttachmentRead] = Field(default_factory=list)
	decisions: list[DecisionRead] = Field(default_factory=list)
