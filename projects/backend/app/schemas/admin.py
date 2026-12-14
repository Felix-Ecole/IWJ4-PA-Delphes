from pydantic import BaseModel

from app.schemas.campaign import CampaignRead
from app.schemas.dossier import DossierListItem


class AdminStatsResponse(BaseModel):
	"""Statistiques consolidées pour AdminDashboardView.vue."""

	total_submissions: int
	approved_count: int
	rejected_count: int
	pending_count: int
	acceptance_rate: float
	total_budget: int
	campaigns: list[CampaignRead]
	pending_dossiers: list[DossierListItem]
