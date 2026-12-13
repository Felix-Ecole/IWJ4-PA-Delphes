from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import CampaignStatus, PhaseStatus, PhaseType


class CampaignPhaseRead(BaseModel):
	"""Représentation d'une phase de campagne avec dates ISO 8601."""

	model_config = ConfigDict(from_attributes=True)

	id: int
	campaign_id: int
	type: PhaseType
	name: str
	status: PhaseStatus
	start_date: date | None = None
	end_date: date | None = None


class CampaignPhaseUpdate(BaseModel):
	"""Mise à jour d'une phase dans PhaseManagementView.vue."""

	type: PhaseType
	start_date: date | None = None
	end_date: date | None = None
	status: PhaseStatus | None = None


class CampaignPhasesUpdateRequest(BaseModel):
	"""Lot des 3 phases envoyées lors de la sauvegarde admin."""

	phases: list[CampaignPhaseUpdate]


class CampaignSummary(BaseModel):
	"""Résumé de campagne imbriqué dans un dossier."""

	model_config = ConfigDict(from_attributes=True)

	id: int
	name: str
	total_budget: int
	remaining_budget: int


class CampaignRead(BaseModel):
	"""Campagne complète avec enveloppe budgétaire numérique et phases."""

	model_config = ConfigDict(from_attributes=True)

	id: int
	name: str
	closes_at: date
	status: CampaignStatus
	total_budget: int
	allocated_budget: int = 0
	remaining_budget: int = 0
	submissions_count: int = 0
	phases: list[CampaignPhaseRead] = Field(default_factory=list)


class CampaignCreate(BaseModel):
	"""Création d'une campagne par le Super Admin."""

	name: str = Field(min_length=2, max_length=200)
	closes_at: date
	total_budget: int = Field(gt=0)
	status: CampaignStatus = CampaignStatus.OPEN


class CampaignUpdate(BaseModel):
	"""Mise à jour partielle d'une campagne."""

	name: str | None = Field(default=None, min_length=2, max_length=200)
	closes_at: date | None = None
	total_budget: int | None = Field(default=None, gt=0)
	status: CampaignStatus | None = None
